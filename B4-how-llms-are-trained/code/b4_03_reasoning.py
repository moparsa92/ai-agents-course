"""Lesson B4.3: a small reasoning model, with thinking switched off and on.
Qwen3-0.6B can either answer directly or first write a hidden chain of thought.

Run:  python b4_03_reasoning.py
Needs: pip install torch transformers   (Qwen3 needs transformers 4.51 or newer)
Downloads Qwen3-0.6B (about 1.5 GB) the first time. Thinking takes a minute or two on a CPU.
"""
import time
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

name = "Qwen/Qwen3-0.6B"
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32).eval()

problem = ("An EEG recording lasts 7 minutes and 24 seconds and is sampled at 512 Hz. "
           "We cut it into non-overlapping 2-second epochs and reject 13 of them for artefacts. "
           "How many epochs are left, and how many samples per channel do they contain in total? "
           "Give the two numbers at the end.")
truth_epochs = (7 * 60 + 24) // 2 - 13
truth_samples = truth_epochs * 2 * 512
print(f"correct answer: {truth_epochs} epochs, {truth_samples:,} samples\n")

for thinking in (False, True):
    msgs = [{"role": "user", "content": problem}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=thinking)
    ids = tok(text, return_tensors="pt").input_ids
    t = time.time()
    torch.manual_seed(0)
    with torch.no_grad():   # sampling settings recommended by the Qwen3 model card for each mode
        out = model.generate(ids, max_new_tokens=3000, do_sample=True, top_k=20,
                             temperature=0.6 if thinking else 0.7, top_p=0.95 if thinking else 0.8)
    gen = out[0, ids.shape[1]:]
    reply = tok.decode(gen, skip_special_tokens=True)
    think, answer = (reply.split("</think>", 1) if "</think>" in reply else ("", reply))
    print(f"===== thinking {'ON' if thinking else 'OFF'}: {len(gen)} tokens generated in {time.time() - t:.0f} s")
    if thinking:
        n_think = len(tok(think).input_ids)
        print(f"----- hidden reasoning ({n_think} tokens), first 600 characters:\n{think.strip()[:600]}\n...")
    print(f"----- final answer:\n{answer.strip()[-500:]}\n")
