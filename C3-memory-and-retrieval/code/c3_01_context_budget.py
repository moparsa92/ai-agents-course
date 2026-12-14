"""Lesson C3.1: how much context an agent run really sends, and what four memory policies would save.

We replay run 1 of Course C2 from its trace (the 3B model on ds004408, 10 model calls) and count,
with the model's own tokenizer, the prompt that each step would have sent under each policy:

  full          everything, every time (what run 1 actually did)
  window-4      keep the task and only the last 4 messages
  clear-old     keep every message, but replace tool results older than the last 2 steps by a stub
  cap-1000      keep everything, but cut every tool result to its first 1,000 characters

This counts tokens only. It cannot tell you whether the model would still have answered as well:
that needs a real run (exercise 2).
"""
import json
from pathlib import Path
from transformers import AutoTokenizer

TRACE = Path(__file__).resolve().parents[2] / "C2-agent-loop" / "code" / "trace_Qwen2.5-3B-Instruct.jsonl"
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-3B-Instruct")

events = [json.loads(l) for l in open(TRACE)]
task = next(e["task"] for e in events if e["event"] == "task")
steps = {}                                     # step -> (assistant text with its calls, [tool results])
for e in events:
    if e["event"] == "model":
        calls = "".join(f"\n<tool_call>{json.dumps({'name': c['name'], 'arguments': c['arguments']})}</tool_call>"
                        for c in e["tool_calls"])
        steps[e["step"]] = [e["text"] + calls, []]
    elif e["event"] == "tool":
        steps[e["step"]][1].append(e["result"])


def history_before(step, policy):
    """The messages the model would see at the start of `step` (1-based)."""
    msgs = [("user", task)]
    for s in range(1, step):
        assistant, results = steps[s]
        msgs.append(("assistant", assistant))
        for r in results:
            if policy == "clear-old" and s < step - 2:
                r = f"[old result removed: {len(r)} characters]"
            elif policy == "cap-1000" and len(r) > 1000:
                r = r[:1000] + f"\n... [cut, {len(r)} characters in total]"
            msgs.append(("tool", r))
    if policy == "window-4":
        msgs = msgs[:1] + msgs[1:][-4:]
    return msgs


def n_tokens(msgs):
    text = "".join(f"<|im_start|>{r}\n{c}<|im_end|>\n" for r, c in msgs)
    return len(tok(text).input_ids)


policies = ["full", "window-4", "clear-old", "cap-1000"]
print("step " + "".join(f"{p:>11s}" for p in policies))
totals = {p: 0 for p in policies}
for step in sorted(steps):
    row = []
    for p in policies:
        n = n_tokens(history_before(step, p))
        totals[p] += n
        row.append(f"{n:>11,}")
    print(f"{step:>4} " + "".join(row))
print("sum  " + "".join(f"{totals[p]:>11,}" for p in policies))
print("vs full " + "".join(f"{totals[p] / totals['full']:>11.0%}" for p in policies))
print("\n(the system prompt and tool schemas, about 500 tokens per step, are left out of these counts;\n with them, the full column matches the 5,166 tokens run 1 reported at step 10 within about 2%)")
