"""Lesson B4.2: the same network before and after post-training.
Qwen2.5-0.5B (a base model) against Qwen2.5-0.5B-Instruct (the same model after
supervised fine-tuning and reinforcement learning from feedback).

Run:  python b4_02_base_vs_assistant.py
Needs: pip install torch transformers
Downloads two 0.5 B-parameter models (about 1 GB each) and one 1.5 B model (about 3 GB)
the first time.
"""
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

torch.manual_seed(0)
question = "In one or two sentences, what is the speech envelope?"

def load(name):
    tok = AutoTokenizer.from_pretrained(name)
    return tok, AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32).eval()

def complete(tok, model, text, n=70):
    ids = tok(text, return_tensors="pt").input_ids
    with torch.no_grad():
        out = model.generate(ids, max_new_tokens=n, do_sample=False, pad_token_id=tok.eos_token_id)
    return tok.decode(out[0, ids.shape[1]:], skip_special_tokens=False)

# ---------------------------------------------------------------- 1. the base model just continues text
btok, base = load("Qwen/Qwen2.5-0.5B")
print("1. BASE MODEL, given the question as plain text:")
print("   " + repr(complete(btok, base, question)))

# a base model CAN answer if the text makes an answer the likely continuation
few_shot = ("Q: In one sentence, what is an evoked potential?\n"
            "A: An evoked potential is the brain's electrical response time-locked to a stimulus, "
            "found by averaging many trials.\n\n"
            f"Q: {question}\nA:")
print("\n2. BASE MODEL, with a question-and-answer example in front (few-shot prompting):")
print("   " + repr(complete(btok, base, few_shot, 60)))

# ---------------------------------------------------------------- 2. the assistant model and its chat template
itok, inst = load("Qwen/Qwen2.5-0.5B-Instruct")
messages = [{"role": "system", "content": "You are a helpful assistant for neuroscientists."},
            {"role": "user", "content": question}]
chat_text = itok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
print("\n3. WHAT THE ASSISTANT MODEL ACTUALLY RECEIVES (the chat template):")
print(chat_text)
special = [t for t in itok.tokenize(chat_text) if t.startswith("<|")]
print("   special tokens used:", sorted(set(special)))
print("\n4. ASSISTANT MODEL's answer:")
print("   " + repr(complete(itok, inst, chat_text)))

print("\n5. BASE MODEL given the same chat template (it has seen such text, but was not trained to answer):")
print("   " + repr(complete(btok, base, chat_text)))

# ---------------------------------------------------------------- 3. how much did post-training change the weights?
bs, is_ = base.state_dict(), inst.state_dict()
rel = []
for k in bs:
    if bs[k].dtype.is_floating_point and bs[k].shape == is_[k].shape:
        rel.append(((is_[k] - bs[k]).norm() / bs[k].norm()).item())
print(f"\n6. average relative change of a weight matrix between base and instruct: {sum(rel)/len(rel):.2%}"
      f" (largest {max(rel):.2%}) over {len(rel)} tensors")

# ---------------------------------------------------------------- 4. three times larger, same recipe
ltok, large = load("Qwen/Qwen2.5-1.5B-Instruct")         # about 3 GB
print("\n7. Qwen2.5-1.5B-Instruct, same chat template:")
print("   " + repr(complete(ltok, large, ltok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True), 90)))
