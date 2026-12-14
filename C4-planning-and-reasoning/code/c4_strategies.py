"""Lesson C4.2: four ways to make the same model plan and reason, scored on the same twelve tasks.

    react     the C2 loop: think, act, observe, repeat
    plan      plan-and-execute: one call writes a numbered plan (no tools), then the loop runs with
              the plan in its system prompt
    verify    react, then a second agent with a fresh context checks the answer by recomputing it
    thinking  react with a reasoning ("thinking") model that writes hidden reasoning before each step

Run:  python c4_strategies.py react            (or plan, verify, thinking; add --tasks 1,4,7 to pick tasks)
Each run appends one line per task to results.jsonl; c4_report.py turns that into the table.
"""
import json, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "C2-agent-loop" / "code"))
from mini_agent import Agent, LocalQwen, ModelReply, tool
from c4_tasks import TASKS

HERE = Path(__file__).resolve().parent
DATA = Path(__file__).resolve().parents[2] / "C2-agent-loop" / "code" / "data" / "ds004408"
INSTRUCT, THINKING = "Qwen/Qwen3-4B-Instruct-2507", "Qwen/Qwen3-4B-Thinking-2507"


@tool()
def list_dir(path: str = ".") -> str:
    """List the files inside the dataset folder (recursively), with sizes in bytes.

    Args:
        path: folder relative to the dataset root
    """
    root = (DATA / path).resolve()
    if DATA.resolve() not in [root, *root.parents] or not root.is_dir():
        raise FileNotFoundError(f"{path!r} is not a folder in the dataset")
    return "\n".join(f"{p.relative_to(DATA)}  ({p.stat().st_size} bytes)" for p in sorted(root.rglob("*")) if p.is_file())


@tool()
def run_python(code: str) -> str:
    """Run a Python script with the dataset root as working folder and return what it prints.
    The module tg is available for TextGrid files:
        from tg import read_tier, tiers
        tiers("stimuli/audio01.TextGrid")                  -> ['phones', 'words']
        read_tier("stimuli/audio01.TextGrid", "words")     -> [(start_s, end_s, label), ...]
    Pause intervals are labelled "sp", "sil" or "" and are returned like other labels.
    Standard library only, plus tg.

    Args:
        code: the complete script; print() what you need
    """
    prelude = f"import sys; sys.path.insert(0, {str(HERE)!r})\n"
    r = subprocess.run([sys.executable, "-I", "-c", prelude + code], cwd=DATA, capture_output=True, text=True, timeout=60)
    err = r.stderr.replace(str(HERE) + "/", "")             # don't show this machine's folders to the model
    out = (r.stdout + (f"\n[stderr]\n{err[-1500:]}" if err else "")).strip()
    return out or "[no output: did you print()?]"


SYSTEM = ("You are a careful research assistant for a speech and EEG lab. Answer the question about the "
          "dataset by computing with run_python; never guess numbers. When you are done, end your reply with "
          "one line of the form  ANSWER: <value>")


class ThinkingQwen(LocalQwen):
    """A Qwen reasoning model: it writes '... </think>' before its visible reply. We keep the thinking in
    the trace but drop it from the history, as the model's own chat template does."""

    def __init__(self, name=THINKING, max_new_tokens=2500):
        super().__init__(name, max_new_tokens)

    def __call__(self, system, messages, tools):
        torch = self.torch
        schemas = [{"type": "function", "function": {"name": t.name, "description": t.description,
                                                       "parameters": t.schema}} for t in tools]
        text = self.tok.apply_chat_template([{"role": "system", "content": system}] + messages, tools=schemas,
                                            tokenize=False, add_generation_prompt=True)
        ids = self.tok(text, return_tensors="pt").input_ids
        torch.manual_seed(0)
        with torch.no_grad():                     # Qwen advises sampling, not greedy decoding, for thinking models
            out = self.model.generate(ids, max_new_tokens=self.max_new, do_sample=True, temperature=0.6, top_p=0.95,
                                      top_k=20, stop_strings=["<tool_response>", "<|im_start|>"], tokenizer=self.tok)
        new = out[0, ids.shape[1]:]
        full = self.tok.decode(new, skip_special_tokens=True)
        thinking, sep, visible = full.partition("</think>")
        if not sep:                               # ran out of tokens while still thinking
            thinking, visible = full, ""
        reply = self._parse(visible, len(new))
        reply.usage["thinking_chars"] = len(thinking)
        return reply

    def _parse(self, reply, n_new):
        import json as _json
        if "</tool_call>" in reply:
            reply = reply[:reply.rfind("</tool_call>") + len("</tool_call>")]
        calls = []
        for i, block in enumerate(re.findall(r"<tool_call>\s*(.*?)\s*</tool_call>", reply, re.S)):
            try:
                c = _json.loads(block)
                calls.append({"id": f"call_{i}", "name": c.get("name"), "arguments": c.get("arguments", {})})
            except _json.JSONDecodeError:
                calls.append({"id": f"call_{i}", "name": None, "arguments": block})
        text = re.sub(r"<tool_call>.*?</tool_call>", "", reply, flags=re.S).strip()
        stop = "tool_use" if calls else ("max_tokens" if n_new >= self.max_new else "end_turn")
        return ModelReply(text, calls, {"input_tokens": 0, "output_tokens": n_new}, stop,
                          raw={"role": "assistant", "content": text,
                               "tool_calls": [{"type": "function", "function": {"name": c["name"], "arguments": c["arguments"]}}
                                              for c in calls if isinstance(c["arguments"], dict)]})


def answer_line(text):
    m = re.findall(r"ANSWER:\s*(.+)", text)
    return m[-1].strip() if m else text.strip()[-200:]


def make_plan(model, question):
    msg = [{"role": "user", "content": f"Question about a dataset: {question}\nThe tools you will have: list_dir, "
            "run_python (with a TextGrid reader, tg). Write a short numbered plan, at most 5 steps, of how to "
            "answer it reliably. Mention what could go wrong. Do not answer the question yet."}]
    return model("You plan data analyses.", msg, []).text


def run_task(strategy, model, i, question):
    tools = [list_dir, run_python]
    trace = HERE / "traces" / f"{strategy}_task{i:02d}.jsonl"
    trace.parent.mkdir(exist_ok=True)
    trace.unlink(missing_ok=True)
    system, extra = SYSTEM, {}
    if strategy == "plan":
        plan = make_plan(model, question)
        system += "\n\nFollow this plan:\n" + plan
        extra["plan"] = plan
    agent = Agent(model, tools, system, max_steps=8, approve=lambda n, a: True, trace_file=str(trace), warn_repeats=True)
    answer = agent.run(question, verbose=False)
    calls = sum(e["event"] == "model" for e in agent.log)
    if strategy == "verify":
        checker = Agent(model, tools, SYSTEM, max_steps=6, approve=lambda n, a: True,
                        trace_file=str(trace).replace(".jsonl", "_check.jsonl"), warn_repeats=True)
        Path(checker.trace_file).unlink(missing_ok=True)
        extra["first_answer"] = answer_line(answer)
        answer = checker.run(f"Question: {question}\nA colleague answered: {answer_line(answer)}\n"
                             "Check this answer by computing it yourself with run_python, in your own way. "
                             "Pay attention to exactly what the question asks. Then give the correct final answer.",
                             verbose=False)
        calls += sum(e["event"] == "model" for e in checker.log)
    return answer, calls, extra


if __name__ == "__main__":
    strategy = sys.argv[1]
    pick = [int(x) for x in sys.argv[sys.argv.index("--tasks") + 1].split(",")] if "--tasks" in sys.argv else range(1, 13)
    model = ThinkingQwen() if strategy == "thinking" else LocalQwen(INSTRUCT)
    done = set()
    if (HERE / "results.jsonl").exists():                  # resume: skip tasks already scored
        done = {(r["strategy"], r["task"]) for r in map(json.loads, open(HERE / "results.jsonl"))}
    for i in pick:
        if (strategy, i) in done:
            continue
        q, exp, check = TASKS[i - 1]
        t0 = time.time()
        answer, calls, extra = run_task(strategy, model, i, q)
        ans = answer_line(answer)
        ok = bool(check(ans, exp))
        rec = {"strategy": strategy, "task": i, "ok": ok, "answer": ans[:200], "expected": str(exp),
               "model_calls": calls, "seconds": round(time.time() - t0), **extra}
        print(json.dumps(rec), flush=True)
        with open(HERE / "results.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n")
