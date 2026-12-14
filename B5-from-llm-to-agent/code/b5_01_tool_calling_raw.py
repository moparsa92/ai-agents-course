"""Lesson B5.1: tool calling with nothing hidden.
A small open model (Qwen2.5-1.5B-Instruct) runs on your computer. We show the exact text
it receives, the exact text it writes when it calls a tool, and we run the agent loop by hand.

Run:  python b5_01_tool_calling_raw.py                      (1.5 B model, about 3 GB)
      python b5_01_tool_calling_raw.py Qwen/Qwen2.5-3B-Instruct   (3 B model, about 6 GB)
Needs: pip install torch transformers
"""
import json, math, re, sys
from pathlib import Path
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

HERE = Path(__file__).parent
name = sys.argv[1] if len(sys.argv) > 1 else "Qwen/Qwen2.5-1.5B-Instruct"   # try also Qwen/Qwen2.5-3B-Instruct
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.bfloat16 if "3B" in name or "7B" in name else torch.float32).eval()
print("MODEL:", name)

# ---------------------------------------------------------------- 1. the tools: ordinary Python functions
def read_eeg_sidecar(path: str) -> dict:
    """Read a BIDS *_eeg.json sidecar and return its fields."""
    return json.loads((HERE / path).read_text())

def count_channels(path: str) -> dict:
    """Count channels by type in a BIDS *_channels.tsv file."""
    rows = (HERE / path).read_text().strip().split("\n")[1:]
    counts = {}
    for r in rows:
        t = r.split("\t")[1]
        counts[t] = counts.get(t, 0) + 1
    return counts

def epoch_calculator(duration_s: float, sfreq: float, epoch_s: float, rejected: int) -> dict:
    """Number of non-overlapping epochs that fit, how many remain after rejection, and the samples they hold."""
    n = math.floor(duration_s / epoch_s)
    kept = n - rejected
    return {"epochs_total": n, "epochs_kept": kept, "samples_per_epoch": int(epoch_s * sfreq),
            "samples_kept_per_channel": int(kept * epoch_s * sfreq)}

TOOLS = {f.__name__: f for f in (read_eeg_sidecar, count_channels, epoch_calculator)}

# ---------------------------------------------------------------- 2. the tool descriptions the model sees (JSON Schema)
schemas = [
    {"type": "function", "function": {"name": "read_eeg_sidecar", "description": read_eeg_sidecar.__doc__,
        "parameters": {"type": "object", "properties": {"path": {"type": "string", "description": "path to the _eeg.json file"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "count_channels", "description": count_channels.__doc__,
        "parameters": {"type": "object", "properties": {"path": {"type": "string", "description": "path to the _channels.tsv file"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "epoch_calculator", "description": epoch_calculator.__doc__,
        "parameters": {"type": "object", "properties": {
            "duration_s": {"type": "number", "description": "recording length in seconds"},
            "sfreq": {"type": "number", "description": "sampling frequency in Hz"},
            "epoch_s": {"type": "number", "description": "epoch length in seconds"},
            "rejected": {"type": "integer", "description": "number of epochs rejected"}},
            "required": ["duration_s", "sfreq", "epoch_s", "rejected"]}}},
]

question = ("The recording data/sub-001_task-listening_run-01_eeg.json has its channel list in "
            "data/sub-001_task-listening_run-01_channels.tsv. How many EEG channels are there? "
            "If we cut the recording into 2-second epochs and reject 5, how many samples per channel remain?")
messages = [{"role": "system", "content": "You are a careful EEG analysis assistant. Use the tools to get facts; never guess numbers."},
            {"role": "user", "content": question}]

def run_model(messages, stop_after_call=True):
    text = tok.apply_chat_template(messages, tools=schemas, tokenize=False, add_generation_prompt=True)
    ids = tok(text, return_tensors="pt").input_ids
    extra = dict(stop_strings=["</tool_call>"], tokenizer=tok) if stop_after_call else {}
    with torch.no_grad():
        out = model.generate(ids, max_new_tokens=400, do_sample=False, **extra)
    return text, tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True), ids.shape[1]

# ---------------------------------------------------------------- 3a. what the model writes if we let it run on
prompt_text, reply, n_in = run_model(messages, stop_after_call=False)
print("=" * 100 + "\nWHAT THE MODEL RECEIVES (tool definitions are injected into the system turn):\n")
print(prompt_text)
print("=" * 100 + f"\nIF WE DO NOT STOP IT AFTER THE FIRST CALL, THE MODEL WRITES:\n{reply}\n")

# ---------------------------------------------------------------- 3b. the agent loop, by hand, done properly
print("=" * 100 + "\nTHE AGENT LOOP: stop after each call, validate it, run it, return the result\n")
for turn in range(1, 8):
    prompt_text, reply, n_in = run_model(messages)
    print("-" * 100 + f"\nTURN {turn}: model input {n_in} tokens. RAW MODEL OUTPUT:\n{reply}\n")
    calls = re.findall(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", reply, re.S)
    if not calls:
        print("No tool call: this is the final answer. Loop ends.")
        break
    messages.append({"role": "assistant", "content": "", "tool_calls": [{"type": "function", "function": json.loads(c)} for c in calls]})
    for c in calls:
        call = json.loads(c)
        fn, args = call.get("name"), call.get("arguments", {})
        if fn not in TOOLS:                              # validate before running anything
            result = {"error": f"unknown tool {fn!r}; available: {list(TOOLS)}"}
            print(f"   -> rejected an invalid call: {call}")
            messages.append({"role": "tool", "name": str(fn), "content": json.dumps(result)})
            continue
        try:
            result = TOOLS[fn](**args)                   # OUR code runs the tool, not the model
        except Exception as e:                           # errors go back to the model as text
            result = {"error": f"{type(e).__name__}: {e}"}
        print(f"   -> we ran {fn}({args})\n   <- result: {result}")
        messages.append({"role": "tool", "name": fn, "content": json.dumps(result)})

print("\nGround truth, computed directly:", count_channels("data/sub-001_task-listening_run-01_channels.tsv"),
      epoch_calculator(read_eeg_sidecar("data/sub-001_task-listening_run-01_eeg.json")["RecordingDuration"], 512, 2, 5))
