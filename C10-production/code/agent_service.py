"""Course C10: the C2 agent as a small production web service.

What changes when an agent leaves your notebook and other people (or programs) call it:

    an HTTP API         POST /jobs starts a job, GET /jobs/{id} returns its state      (FastAPI)
    a queue             jobs run in a bounded worker pool; callers never wait on the model
    durable state       jobs live in SQLite, so a restart does not lose them
    idempotency         the same Idempotency-Key returns the same job instead of running it twice
    retries             transient model errors (rate limits, overload) retried with backoff + jitter
    budgets             a per-job token budget and step limit stop runaway loops
    no approvals        nobody is there to say yes, so tools that need approval are refused
    observability       one JSON log line per model call and tool call, with job id and timings;
                        GET /metrics for counts, latency percentiles, tokens and cost

    uvicorn agent_service:app --port 8000                     (local Qwen3-4B by default)
    AGENT_MODEL=claude uvicorn agent_service:app --port 8000   (Claude; needs ANTHROPIC_API_KEY)
"""
from __future__ import annotations
import json, logging, os, random, sqlite3, statistics, sys, threading, time, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "C2-agent-loop" / "code"))
sys.path.insert(0, str(HERE.parents[1] / "C4-planning-and-reasoning" / "code"))
from mini_agent import Agent, tool
from tg import read_tier

DATA = Path(os.environ.get("SPEECH_DATA", HERE.parents[1] / "C2-agent-loop" / "code" / "data" / "ds004408")).resolve()
DB = Path(os.environ.get("AGENT_DB", HERE / "jobs.db"))
WORKERS = int(os.environ.get("AGENT_WORKERS", "2"))
TOKEN_BUDGET = int(os.environ.get("AGENT_TOKEN_BUDGET", "60000"))
PRICE_IN, PRICE_OUT = (float(x) for x in os.environ.get("AGENT_PRICE_PER_MTOK", "0,0").split(","))  # $ per million

log = logging.getLogger("agent")
logging.basicConfig(level=logging.INFO, format="%(message)s")


def emit(**fields):
    """One structured log line. Field names follow the OpenTelemetry GenAI conventions where one exists."""
    log.info(json.dumps(fields, default=str))


# ============================================================================ tools (read-only, scoped)
PAUSES = {"sp", "sil", ""}


@tool()
def list_stimuli() -> str:
    """List the stimulus TextGrid files (word and phone alignments of the audiobook chapters)."""
    return "\n".join(sorted(p.name for p in (DATA / "stimuli").glob("*.TextGrid")))


@tool()
def word_stats(stimulus: str) -> str:
    """Word statistics for one stimulus: word count, distinct words, mean word duration, pause time,
    total duration and speech rate. Pause labels (sp, sil) are not counted as words.

    Args:
        stimulus: TextGrid file name from list_stimuli, for example "audio01.TextGrid"
    """
    path = (DATA / "stimuli" / stimulus).resolve()
    if path.parent != (DATA / "stimuli") or not path.is_file():
        raise FileNotFoundError(f"{stimulus!r} is not a stimulus; use list_stimuli")
    tier = read_tier(path, "words")
    words = [(a, b, t) for a, b, t in tier if t.strip().lower() not in PAUSES]
    total = tier[-1][1] - tier[0][0]
    return json.dumps({"words": len(words), "distinct_words": len({t.lower() for *_, t in words}),
                       "mean_word_ms": round(1000 * statistics.mean(b - a for a, b, _ in words), 1),
                       "pause_seconds": round(sum(b - a for a, b, t in tier if t.strip().lower() in PAUSES), 2),
                       "total_seconds": round(total, 2), "words_per_minute": round(len(words) / total * 60, 2)})


@tool(needs_approval=True)
def delete_derivatives(folder: str) -> str:
    """Delete a derivatives folder. Destructive; needs approval.

    Args:
        folder: folder name under derivatives/
    """
    raise RuntimeError("not reached in the service: approval is always refused")


TOOLS = [list_stimuli, word_stats, delete_derivatives]
SYSTEM = ("You answer questions about the speech stimuli of an EEG dataset. Use the tools; never guess numbers. "
          "Reply with a short answer that states the numbers you used.")


# ============================================================================ reliability wrappers
class TransientError(Exception):
    """A model error worth retrying: rate limit (429), overload (529), server error (5xx), timeout."""
    def __init__(self, msg, retry_after: float | None = None):
        super().__init__(msg)
        self.retry_after = retry_after


class BudgetExceeded(Exception):
    pass


def is_transient(e: Exception) -> bool:
    if isinstance(e, TransientError):
        return True
    status = getattr(e, "status_code", None)                 # anthropic / openai / httpx errors carry this
    return status in (408, 409, 429, 500, 502, 503, 504, 529) or type(e).__name__ in ("APIConnectionError", "APITimeoutError")


class ReliableModel:
    """Wraps any backend: retries transient errors with exponential backoff and full jitter, counts tokens
    against a budget, and logs every call. It does not retry errors that will not go away (bad request,
    authentication): retrying those only wastes time."""

    def __init__(self, model, job_id, budget=TOKEN_BUDGET, max_tries=5, base_delay=1.0, max_delay=30.0, sleep=time.sleep):
        self.model, self.job_id, self.budget = model, job_id, budget
        self.max_tries, self.base, self.cap, self.sleep = max_tries, base_delay, max_delay, sleep
        self.name = getattr(model, "name", "?")
        self.used = {"input_tokens": 0, "output_tokens": 0}
        self.retries = 0

    def __call__(self, system, messages, tools):
        if self.used["input_tokens"] + self.used["output_tokens"] >= self.budget:
            raise BudgetExceeded(f"token budget of {self.budget} used up")
        for attempt in range(1, self.max_tries + 1):
            t0 = time.time()
            try:
                r = self.model(system, messages, tools)
            except Exception as e:
                if not is_transient(e) or attempt == self.max_tries:
                    emit(event="model_error", job_id=self.job_id, attempt=attempt, error=f"{type(e).__name__}: {e}")
                    raise
                delay = getattr(e, "retry_after", None) or random.uniform(0, min(self.cap, self.base * 2 ** (attempt - 1)))
                self.retries += 1
                emit(event="model_retry", job_id=self.job_id, attempt=attempt, error=str(e), wait_s=round(delay, 2))
                self.sleep(delay)
                continue
            for k in self.used:
                self.used[k] += r.usage[k]
            emit(event="model_call", job_id=self.job_id, **{"gen_ai.request.model": self.name,
                 "gen_ai.usage.input_tokens": r.usage["input_tokens"], "gen_ai.usage.output_tokens": r.usage["output_tokens"],
                 "gen_ai.response.finish_reasons": [r.stop_reason]}, latency_ms=round(1000 * (time.time() - t0)))
            return r

    def tool_result_messages(self, results):
        return self.model.tool_result_messages(results)


# ============================================================================ durable job store
class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.lock = threading.Lock()
        self.db.execute("""CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, idem_key TEXT UNIQUE, task TEXT,
            status TEXT, answer TEXT, error TEXT, input_tokens INT, output_tokens INT, model_calls INT, retries INT,
            cost_usd REAL, created REAL, started REAL, finished REAL)""")
        self.db.commit()

    def create(self, task, idem_key):
        with self.lock:
            if idem_key:
                row = self.db.execute("SELECT id FROM jobs WHERE idem_key=?", (idem_key,)).fetchone()
                if row:
                    return row[0], False
            jid = uuid.uuid4().hex[:12]
            self.db.execute("INSERT INTO jobs (id, idem_key, task, status, created) VALUES (?,?,?,?,?)",
                            (jid, idem_key, task, "queued", time.time()))
            self.db.commit()
            return jid, True

    def update(self, jid, **fields):
        with self.lock:
            self.db.execute(f"UPDATE jobs SET {', '.join(f'{k}=?' for k in fields)} WHERE id=?", (*fields.values(), jid))
            self.db.commit()

    def get(self, jid):
        with self.lock:
            cur = self.db.execute("SELECT * FROM jobs WHERE id=?", (jid,))
            row = cur.fetchone()
            return dict(zip([c[0] for c in cur.description], row)) if row else None

    def all(self):
        with self.lock:
            cur = self.db.execute("SELECT * FROM jobs")
            return [dict(zip([c[0] for c in cur.description], r)) for r in cur.fetchall()]

    def requeue_unfinished(self):
        """After a crash or restart, jobs that were queued or running are run again from the start."""
        with self.lock:
            rows = self.db.execute("SELECT id, task FROM jobs WHERE status IN ('queued','running')").fetchall()
        return rows


# ============================================================================ the service
def make_model():
    which = os.environ.get("AGENT_MODEL", "qwen")
    if which == "claude":
        from mini_agent import Claude
        return Claude()
    from mini_agent import LocalQwen
    return LocalQwen(os.environ.get("AGENT_HF_MODEL", "Qwen/Qwen3-4B-Instruct-2507"), max_new_tokens=400)


class JobIn(BaseModel):
    task: str = Field(min_length=3, max_length=2000)


def create_app(model_factory=make_model, db_path=DB, workers=WORKERS, token_budget=TOKEN_BUDGET, sleep=time.sleep):
    app = FastAPI(title="Speech-stimulus agent")
    store = Store(db_path)
    pool = ThreadPoolExecutor(max_workers=workers)
    state = {"model": None}
    model_lock = threading.Lock()           # one local model in memory, shared; generation is not thread-safe

    def get_model():
        with model_lock:
            if state["model"] is None:
                state["model"] = model_factory()
            return state["model"]

    def run_job(jid, task):
        store.update(jid, status="running", started=time.time())
        emit(event="job_start", job_id=jid)
        model = ReliableModel(get_model(), jid, budget=token_budget, sleep=sleep)
        agent = Agent(model, TOOLS, SYSTEM, max_steps=8, approve=lambda name, args: False)
        try:
            if getattr(model.model, "name", "").startswith("Qwen"):
                with model_lock:            # a local model runs one generation at a time
                    answer = agent.run(task, verbose=False)
            else:
                answer = agent.run(task, verbose=False)
            status, error = ("failed", "step limit reached") if answer.startswith("[stopped") else ("done", None)
        except BudgetExceeded as e:
            answer, status, error = None, "failed", str(e)
        except Exception as e:
            answer, status, error = None, "failed", f"{type(e).__name__}: {e}"
        for e in agent.log:
            if e["event"] == "tool":
                emit(event="tool_call", job_id=jid, tool=e["name"], is_error=e["is_error"])
        u = model.used
        cost = (u["input_tokens"] * PRICE_IN + u["output_tokens"] * PRICE_OUT) / 1e6
        store.update(jid, status=status, answer=answer, error=error, input_tokens=u["input_tokens"],
                     output_tokens=u["output_tokens"], model_calls=sum(e["event"] == "model" for e in agent.log),
                     retries=model.retries, cost_usd=round(cost, 6), finished=time.time())
        emit(event="job_end", job_id=jid, status=status, error=error)

    for jid, task in store.requeue_unfinished():
        pool.submit(run_job, jid, task)

    @app.post("/jobs", status_code=202)
    def create_job(job: JobIn, idempotency_key: str | None = Header(default=None)):
        jid, new = store.create(job.task, idempotency_key)
        if new:
            pool.submit(run_job, jid, job.task)
        return {"id": jid, "status": store.get(jid)["status"], "new": new}

    @app.get("/jobs/{jid}")
    def get_job(jid: str):
        job = store.get(jid)
        if job is None:
            raise HTTPException(404, "no such job")
        return job

    @app.get("/healthz")
    def health():
        return {"ok": True, "data_found": (DATA / "stimuli").is_dir()}

    @app.get("/metrics")
    def metrics():
        jobs = store.all()
        done = [j for j in jobs if j["finished"] and j["started"]]
        lat = sorted(j["finished"] - j["started"] for j in done)
        pct = lambda q: round(lat[min(len(lat) - 1, int(q * len(lat)))], 2) if lat else None
        return {"jobs": len(jobs), "by_status": {s: sum(j["status"] == s for j in jobs) for s in {j["status"] for j in jobs}},
                "latency_s_p50": pct(0.5), "latency_s_p95": pct(0.95),
                "input_tokens": sum(j["input_tokens"] or 0 for j in jobs), "output_tokens": sum(j["output_tokens"] or 0 for j in jobs),
                "retries": sum(j["retries"] or 0 for j in jobs), "cost_usd": round(sum(j["cost_usd"] or 0 for j in jobs), 4)}

    app.state.pool, app.state.store = pool, store
    return app


if __name__ != "__main__" and os.environ.get("AGENT_NO_APP") != "1":
    app = create_app()
