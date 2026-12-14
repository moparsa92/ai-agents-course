"""Lesson B6.1, part 2: which questions does the fine-tuned model still get wrong?
Loads the LoRA adapter saved by b6_01_lora_tool_use.py and groups the errors by how the
recording length was written. Run it from the folder that contains lora-epoch-tool/.

Run:  python b6_01b_error_analysis.py
"""
import json, re, random, sys, torch
sys.argv = ["x"]
from pathlib import Path
src = (Path(__file__).parent / "b6_01_lora_tool_use.py").read_text()
pre = src.split("before = evaluate(")[0]          # tasks, prompts, model (no training)
exec(pre)                                          # rebuild the same tasks and prompts (same random seed)
from peft import PeftModel
model = PeftModel.from_pretrained(model, "lora-epoch-tool").eval()
cats = {}
for q, args in test_tasks:
    kind = "seconds only" if re.search(r"\b\d+ seconds\b", q) and "minutes" not in q else ("m:ss" if "(min:s)" in q else "minutes + seconds")
    ids = tok(prompt_for(q), return_tensors="pt").input_ids
    with torch.no_grad():
        out = model.generate(ids, max_new_tokens=80, do_sample=False, stop_strings=["</tool_call>"], tokenizer=tok)
    r = tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True)
    m = re.search(r"\{.*\}", r, re.S); a = json.loads(m.group(0))["arguments"]
    wrong = [k for k, v in args.items() if abs(float(a.get(k, -1)) - float(v)) > 1e-6]
    c = cats.setdefault(kind, [0, 0, {}]); c[0] += 1; c[1] += not wrong
    for k in wrong: c[2][k] = c[2].get(k, 0) + 1
    if wrong and len(c[2]) < 3 and c[0] < 6: print(kind, "|", q, "| expected", args, "| got", a)
for k, (n, ok, w) in cats.items(): print(f"{k:<20} correct {ok}/{n}   wrong arguments: {w}")
