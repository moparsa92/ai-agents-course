"""Tests for agent_service.py that need no model and no network: a scripted model plays the LLM.
Run: pytest -q tests        Every one of these failure modes has happened to real agent services."""
import json, os, sys, time
from pathlib import Path
os.environ["AGENT_NO_APP"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest
from fastapi.testclient import TestClient
import agent_service as svc
from mini_agent import ModelReply


class Scripted:
    """Returns pre-written replies in order. Optionally fails the first few calls with a transient error."""
    name = "scripted"

    def __init__(self, replies, fail_first=0, error=None):
        self.replies, self.fail_left, self.error, self.calls = list(replies), fail_first, error, 0

    def __call__(self, system, messages, tools):
        self.calls += 1
        if self.fail_left:
            self.fail_left -= 1
            raise self.error or svc.TransientError("429 rate limited")
        r = self.replies.pop(0)
        return ModelReply(r.get("text", ""), r.get("calls", []), {"input_tokens": 1000, "output_tokens": 50},
                          "tool_use" if r.get("calls") else "end_turn", raw={"role": "assistant", "content": r.get("text", "")})

    def tool_result_messages(self, results):
        return [{"role": "tool", "content": x["content"]} for x in results]


def call(name, **args):
    return {"calls": [{"id": "c1", "name": name, "arguments": args}]}


def client(tmp_path, model, **kw):
    app = svc.create_app(model_factory=lambda: model, db_path=tmp_path / "jobs.db", sleep=lambda s: None, **kw)
    return TestClient(app), app


def wait(c, jid, timeout=10):
    for _ in range(int(timeout / 0.05)):
        j = c.get(f"/jobs/{jid}").json()
        if j["status"] in ("done", "failed"):
            return j
        time.sleep(0.05)
    raise TimeoutError(jid)


def test_happy_path_uses_tool_and_answers(tmp_path):
    m = Scripted([call("word_stats", stimulus="audio01.TextGrid"), {"text": "581 words."}])
    c, _ = client(tmp_path, m)
    j = wait(c, c.post("/jobs", json={"task": "How many words in audio01?"}).json()["id"])
    assert j["status"] == "done" and j["answer"] == "581 words." and j["model_calls"] == 2


def test_word_stats_tool_matches_ground_truth():
    s = json.loads(svc.word_stats.fn("audio01.TextGrid"))
    assert s["words"] == 581 and s["distinct_words"] == 257 and s["mean_word_ms"] == 236.0
    assert s["pause_seconds"] == 40.43 and s["words_per_minute"] == 196.35


def test_path_escape_is_refused():
    with pytest.raises(FileNotFoundError):
        svc.word_stats.fn("../participants.tsv")


def test_idempotency_key_runs_job_once(tmp_path):
    m = Scripted([{"text": "ok"}])
    c, _ = client(tmp_path, m)
    h = {"Idempotency-Key": "abc-123"}
    a = c.post("/jobs", json={"task": "same request"}, headers=h).json()
    b = c.post("/jobs", json={"task": "same request"}, headers=h).json()
    assert a["id"] == b["id"] and a["new"] and not b["new"]
    wait(c, a["id"])
    assert m.calls == 1


def test_transient_errors_are_retried(tmp_path):
    m = Scripted([{"text": "fine"}], fail_first=3)
    c, _ = client(tmp_path, m)
    j = wait(c, c.post("/jobs", json={"task": "anything"}).json()["id"])
    assert j["status"] == "done" and j["retries"] == 3


def test_permanent_errors_are_not_retried(tmp_path):
    class BadRequest(Exception):
        status_code = 400
    m = Scripted([{"text": "never"}], fail_first=1, error=BadRequest("400 invalid request"))
    c, _ = client(tmp_path, m)
    j = wait(c, c.post("/jobs", json={"task": "anything"}).json()["id"])
    assert j["status"] == "failed" and "invalid request" in j["error"] and m.calls == 1


def test_destructive_tool_is_refused_without_a_human(tmp_path):
    m = Scripted([call("delete_derivatives", folder="eeg"), {"text": "I could not delete it."}])
    c, _ = client(tmp_path, m)
    j = wait(c, c.post("/jobs", json={"task": "clean up"}).json()["id"])
    assert j["status"] == "done" and j["answer"] == "I could not delete it."


def test_runaway_loop_hits_step_limit(tmp_path):
    m = Scripted([call("list_stimuli")] * 20)
    c, _ = client(tmp_path, m)
    j = wait(c, c.post("/jobs", json={"task": "loop forever"}).json()["id"])
    assert j["status"] == "failed" and j["error"] == "step limit reached" and j["model_calls"] == 8


def test_token_budget_stops_job(tmp_path):
    m = Scripted([call("list_stimuli")] * 20)          # each call uses 1,050 tokens
    c, _ = client(tmp_path, m, token_budget=2000)
    j = wait(c, c.post("/jobs", json={"task": "expensive"}).json()["id"])
    assert j["status"] == "failed" and "budget" in j["error"]


def test_unfinished_jobs_survive_a_restart(tmp_path):
    store = svc.Store(tmp_path / "jobs.db")
    jid, _ = store.create("left over from a crash", None)
    store.update(jid, status="running")
    c, _ = client(tmp_path, Scripted([{"text": "recovered"}]))
    assert wait(c, jid)["answer"] == "recovered"


def test_bad_input_is_rejected(tmp_path):
    c, _ = client(tmp_path, Scripted([]))
    assert c.post("/jobs", json={"task": ""}).status_code == 422
    assert c.get("/jobs/nope").status_code == 404
