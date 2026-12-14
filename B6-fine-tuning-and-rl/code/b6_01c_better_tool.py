"""Lesson B6.1, part 3: the same experiment with a better-designed tool.

The tool now takes the recording length as two numbers, minutes and seconds, exactly as
people write it. The model only has to copy numbers from the question; the tool does
the 60*m + s arithmetic. Everything else (tasks, seed, LoRA settings, steps) is the same
as b6_01_lora_tool_use.py, so the two runs can be compared directly.

Original description of the experiment:
Lesson B6.1: teach a small model to use a tool correctly with LoRA fine-tuning.

Qwen2.5-0.5B-Instruct often answers EEG epoch questions by guessing, or calls the tool
with wrongly converted numbers. We generate correct example conversations (synthetic
"agent traces"), train small LoRA matrices (1.75% of the parameters), and measure the effect on
questions the model never saw.

Run:  python b6_01_lora_tool_use.py [figure_folder]
Needs: pip install torch transformers peft matplotlib
Runs on a CPU in about 15-25 minutes.
"""
import json, random, re, sys, time
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import LoraConfig, get_peft_model

random.seed(0); torch.manual_seed(0)
name = "Qwen/Qwen2.5-0.5B-Instruct"
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32)

TOOL = {"type": "function", "function": {
    "name": "epoch_calculator",
    "description": "Number of non-overlapping epochs that fit in a recording, how many remain after rejection, and the samples they hold.",
    "parameters": {"type": "object", "properties": {
        "duration_min": {"type": "number", "description": "minutes part of the recording length (0 if given only in seconds)"},
        "duration_sec": {"type": "number", "description": "seconds part of the recording length"},
        "sfreq": {"type": "number", "description": "sampling frequency in Hz"},
        "epoch_s": {"type": "number", "description": "epoch length in SECONDS"},
        "rejected": {"type": "integer", "description": "number of epochs rejected"}},
        "required": ["duration_min", "duration_sec", "sfreq", "epoch_s", "rejected"]}}}
SYSTEM = "You are an EEG analysis assistant. Always use the tool for calculations."

# ---------------------------------------------------------------- 1. synthetic tasks with known answers
def make_task():
    m, s = random.randint(1, 59), random.randint(0, 59)
    sf = random.choice([128, 250, 256, 500, 512, 1000, 1024, 2048])
    ep = random.choice([0.5, 1, 1.5, 2, 2.5, 4, 5, 10])
    ep_text = random.choice([f"{ep}-second", f"{int(ep*1000)} ms"])
    rej = random.randint(0, 40)
    dur_text = random.choice([f"{m} minutes and {s} seconds", f"{m} min {s} s", f"{m*60+s} seconds", f"{m}:{s:02d} (min:s)"])
    q = random.choice([
        f"A recording of {dur_text} at {sf} Hz is cut into {ep_text} epochs and {rej} are rejected. How many samples per channel remain?",
        f"We recorded EEG for {dur_text}, sampled at {sf} Hz. With {ep_text} epochs and {rej} rejected for artefacts, how many epochs are left?",
        f"Sampling rate {sf} Hz, duration {dur_text}, epoch length {ep_text}, {rej} bad epochs removed. Compute the remaining epochs and samples.",
    ])
    # the correct split depends on how the question wrote the length
    args = {"duration_min": 0 if dur_text.endswith(" seconds") and "minutes" not in dur_text else m,
            "duration_sec": m * 60 + s if dur_text.endswith(" seconds") and "minutes" not in dur_text else s,
            "sfreq": sf, "epoch_s": ep, "rejected": rej}
    return q, args

train_tasks = [make_task() for _ in range(320)]
test_tasks = [make_task() for _ in range(60)]
train_q = {q for q, _ in train_tasks}
test_tasks = [t for t in test_tasks if t[0] not in train_q][:50]

def prompt_for(q):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}]
    return tok.apply_chat_template(msgs, tools=[TOOL], tokenize=False, add_generation_prompt=True)

def target_for(args):
    a = {k: (int(v) if float(v).is_integer() else v) for k, v in args.items()}
    return '<tool_call>\n' + json.dumps({"name": "epoch_calculator", "arguments": a}) + '\n</tool_call><|im_end|>'

# ---------------------------------------------------------------- 2. evaluation: exact tool call on unseen questions
def evaluate(label):
    model.eval(); ok = called = 0; examples = []
    for q, args in test_tasks:
        ids = tok(prompt_for(q), return_tensors="pt").input_ids
        with torch.no_grad():
            out = model.generate(ids, max_new_tokens=80, do_sample=False, stop_strings=["</tool_call>"], tokenizer=tok)
        reply = tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True)
        m = re.search(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", reply, re.S)
        good = False
        if m:
            called += 1
            try:
                a = json.loads(m.group(1)).get("arguments", {})
                total = float(a.get("duration_min", 0)) * 60 + float(a.get("duration_sec", -1))
                good = abs(total - (args["duration_min"] * 60 + args["duration_sec"])) < 1e-6 and \
                       all(abs(float(a.get(k, -1)) - float(v)) < 1e-6 for k, v in args.items() if not k.startswith("duration"))
            except Exception:
                pass
        ok += good
        if len(examples) < 3: examples.append((q, args, reply.strip()[:220], good))
    print(f"\n{label}: tool called in {called}/{len(test_tasks)}, all four arguments correct in {ok}/{len(test_tasks)}")
    for q, a, r, g in examples:
        print(f"   Q: {q}\n   expected {a}\n   model:   {r!r}  -> {'correct' if g else 'WRONG'}")
    return ok / len(test_tasks), called / len(test_tasks)

before = evaluate("BEFORE fine-tuning")

# ---------------------------------------------------------------- 3. LoRA: small trainable matrices beside the frozen weights
cfg = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM",
                 target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
model = get_peft_model(model, cfg)
trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
total = sum(p.numel() for p in model.parameters())
print(f"\nLoRA: training {trainable:,} of {total:,} parameters ({trainable/total:.2%})")

def encode(q, args):
    p_ids = tok(prompt_for(q)).input_ids
    t_ids = tok(target_for(args)).input_ids
    ids = p_ids + t_ids
    labels = [-100] * len(p_ids) + t_ids        # loss only on the answer, not on the prompt
    return torch.tensor(ids), torch.tensor(labels)

data = [encode(q, a) for q, a in train_tasks]
opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=2e-4)
model.train(); losses = []; t0 = time.time()
batch = 4
for step in range(len(data) // batch):
    opt.zero_grad()
    tot = 0.0
    for ids, labels in data[step * batch:(step + 1) * batch]:
        loss = model(input_ids=ids[None], labels=labels[None]).loss / batch
        loss.backward(); tot += loss.item()
    opt.step(); losses.append(tot)
    if step % 10 == 0:
        print(f"   step {step:>3}  loss {tot:.4f}  ({time.time() - t0:.0f} s)")

after = evaluate("AFTER fine-tuning")
model.save_pretrained("lora-epoch-tool-split")       # the adapter is about 35 MB; the base model is not copied
print("\nadapter saved to lora-epoch-tool-split/")

if len(sys.argv) > 1:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    ax[0].plot(losses, color="#2563eb"); ax[0].set_yscale("log")
    ax[0].set_xlabel("training step (4 examples each)"); ax[0].set_ylabel("loss on the answer tokens")
    ax[0].set_title("LoRA training on 320 synthetic agent traces", fontsize=11)
    ax[0].spines[["top", "right"]].set_visible(False)
    xs = [0, 1]
    ax[1].bar([x - 0.18 for x in xs], [before[1] * 100, after[1] * 100], 0.36, color="#94a3b8", label="calls the tool")
    ax[1].bar([x + 0.18 for x in xs], [before[0] * 100, after[0] * 100], 0.36, color="#059669", label="all arguments correct")
    for x, v in zip([x - 0.18 for x in xs] + [x + 0.18 for x in xs], [before[1], after[1], before[0], after[0]]):
        ax[1].text(x, v * 100 + 1.5, f"{v*100:.0f}%", ha="center", fontsize=10)
    ax[1].set_xticks(xs); ax[1].set_xticklabels(["before", "after LoRA"]); ax[1].set_ylim(0, 110)
    ax[1].set_ylabel("% of 50 unseen questions"); ax[1].legend(frameon=False, loc="upper left")
    ax[1].set_title("Qwen2.5-0.5B-Instruct on new questions", fontsize=11)
    ax[1].spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(f"{sys.argv[1]}/lora-results-split.png", dpi=150)
