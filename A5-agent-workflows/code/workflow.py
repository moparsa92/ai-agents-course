"""workflow.py: the building blocks for connecting several agents into one workflow (Course A5).

An "agent" here is the smallest useful thing: a model with a written brief (its system prompt)
and a fixed output format. A "workflow" is ordinary code that decides who works when, passes
each agent's output to the next, checks it, and records everything.

Seven patterns, each a short function you can read in one go:

    chain             A -> B -> C, each output is the next input
    route             a classifier picks which path an item takes
    parallel_map      the same agent on many items at once, results merged in code
    orchestrate       a planner agent writes the subtasks, workers do them, code merges
    evaluate_optimize a generator writes, an evaluator checks, feedback goes back, repeat
    handoff           one agent passes the whole job (not a sub-task) to a specialist
    human_gate        the workflow stops until a person approves

The model is reached through any OpenAI-compatible endpoint (D0's llm_server.py by default,
or a cloud provider), so swapping models changes nothing else.
"""
from __future__ import annotations
import json, os, re, time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import httpx

BASE_URL = os.environ.get("LLM_BASE_URL", "http://127.0.0.1:8001/v1")
API_KEY = os.environ.get("LLM_API_KEY", "local")
MODEL = os.environ.get("LLM_MODEL", "local")


# ---------------------------------------------------------------------------- the trace
class Trace:
    """Every step of every agent, one JSON line each: who, what went in, what came out, how long."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("")
        self.n = 0

    def log(self, agent: str, kind: str, **data):
        self.n += 1
        with self.path.open("a") as f:
            f.write(json.dumps({"step": self.n, "agent": agent, "kind": kind, **data}, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------------------- one model call
def llm(system: str, user: str, max_tokens: int = 300) -> tuple[str, dict]:
    """One chat completion, temperature 0. Returns (text, usage)."""
    r = httpx.post(f"{BASE_URL}/chat/completions", timeout=900,
                   headers={"Authorization": f"Bearer {API_KEY}"},
                   json={"model": MODEL, "temperature": 0, "max_tokens": max_tokens,
                         "messages": [{"role": "system", "content": system},
                                      {"role": "user", "content": user}]})
    r.raise_for_status()
    d = r.json()
    return d["choices"][0]["message"]["content"] or "", d.get("usage", {})


def parse_json(text: str):
    """Models often wrap JSON in prose or ``` fences. Take the first {...} or [...] that parses."""
    text = re.sub(r"```(?:json)?", "", text)
    for open_, close in (("{", "}"), ("[", "]")):
        start = text.find(open_)
        while start != -1:
            end = text.rfind(close)
            while end > start:
                try:
                    return json.loads(text[start:end + 1])
                except json.JSONDecodeError:
                    end = text.rfind(close, start, end)
            start = text.find(open_, start + 1)
    raise ValueError(f"no JSON found in: {text[:200]!r}")


@dataclass
class Agent:
    """A model with a brief. `brief` is the system prompt; `fmt` says what to return."""
    name: str
    brief: str
    fmt: str = "text"           # "text" or "json"
    max_tokens: int = 300

    def __call__(self, message: str, trace: Trace | None = None):
        t0 = time.time()
        text, usage = llm(self.brief, message, self.max_tokens)
        out = parse_json(text) if self.fmt == "json" else text.strip()
        if trace:
            trace.log(self.name, "llm", input=message[:2000], output=out, raw=text[:2000],
                      seconds=round(time.time() - t0, 1), usage=usage)
        return out


# ---------------------------------------------------------------------------- the patterns
def chain(steps, x, trace=None):
    """Run steps in order; each step's output is the next step's input."""
    for step in steps:
        x = step(x, trace) if trace is not None else step(x)
    return x


def route(classify, routes: dict, item, default=None):
    """`classify(item)` returns a label; the item goes to routes[label] (or `default`)."""
    label = classify(item)
    handler = routes.get(label, default)
    return label, (handler(item) if handler else None)


def parallel_map(fn, items, workers: int = 4):
    """The same work on many items at once. Order of results = order of items.
    Failures come back as {"error": ...} instead of stopping the whole run."""
    def safe(it):
        try:
            return fn(it)
        except Exception as e:                     # one bad item must not sink the batch
            return {"error": f"{type(e).__name__}: {e}"}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(safe, items))


def orchestrate(planner, worker, merge, goal, trace=None, workers: int = 4):
    """A planner agent turns the goal into subtasks; workers run them; code merges the results.
    The planner never sees the workers' raw output, only what `merge` keeps."""
    subtasks = planner(goal, trace)
    if trace:
        trace.log("orchestrator", "plan", subtasks=subtasks)
    results = parallel_map(worker, subtasks, workers)
    return subtasks, merge(results)


def evaluate_optimize(generate, evaluate, max_rounds: int = 3, trace=None):
    """generate(feedback) -> draft; evaluate(draft) -> (ok, feedback). Stop when ok or out of rounds.
    Returns (draft, ok, rounds). Always bounded: an evaluator that is never satisfied cannot loop forever."""
    feedback = None
    for rnd in range(1, max_rounds + 1):
        draft = generate(feedback)
        ok, feedback = evaluate(draft)
        if trace:
            trace.log("evaluator", "verdict", round=rnd, ok=ok, feedback=feedback)
        if ok:
            return draft, True, rnd
    return draft, False, max_rounds


def handoff(triage, specialists: dict, request, trace=None):
    """Triage reads the request and hands the WHOLE request to one specialist, who owns it from then on.
    (Compare orchestrate: there the planner keeps control and only farms out pieces.)"""
    name = triage(request)
    if trace:
        trace.log("triage", "handoff", to=name)
    if name not in specialists:
        return name, f"No specialist called {name!r}; a person should take this request."
    return name, specialists[name](request)


def human_gate(summary: str, auto_yes: bool = False, trace=None) -> bool:
    """Stop and ask a person. With auto_yes (for tests and scheduled runs) the approval is logged as automatic."""
    print("\n" + "=" * 70 + "\nAPPROVAL NEEDED\n" + summary + "\n" + "=" * 70)
    ok = True if auto_yes else input("Continue? [y/N] ").strip().lower() == "y"
    if trace:
        trace.log("human", "gate", approved=ok, automatic=auto_yes)
    return ok
