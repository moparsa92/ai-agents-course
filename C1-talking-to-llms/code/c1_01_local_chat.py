"""Lesson C1.1: what one call to a language model really is, measured on a local model.

Runs Qwen2.5-1.5B-Instruct on your own CPU (no API key, nothing leaves your computer) and
answers five questions with real numbers:
  1. What does the model actually receive? (the chat template, token by token)
  2. What comes back? (text, a stop reason, token counts, time)
  3. Does the model remember? (no: the conversation lives in YOUR program)
  4. What do temperature and the random seed do?
  5. What happens when max_tokens is too small?

Run:  python c1_01_local_chat.py
Needs: pip install torch transformers
"""
import time, torch
from transformers import AutoTokenizer, AutoModelForCausalLM

NAME = "Qwen/Qwen2.5-1.5B-Instruct"
tok = AutoTokenizer.from_pretrained(NAME)
model = AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float32).eval()


def chat(messages, max_tokens=200, temperature=0.0, seed=0):
    """One 'API call': messages in, a response dictionary out (the same fields a cloud API returns)."""
    prompt = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    ids = tok(prompt, return_tensors="pt").input_ids
    torch.manual_seed(seed)
    t0 = time.time()
    with torch.no_grad():
        out = model.generate(ids, max_new_tokens=max_tokens,
                             do_sample=temperature > 0, temperature=temperature if temperature > 0 else None,
                             top_p=None, top_k=None)
    dt = time.time() - t0
    new = out[0, ids.shape[1]:]
    stops = {tok.eos_token_id, tok.convert_tokens_to_ids("<|im_end|>")}
    finished = len(new) > 0 and new[-1].item() in stops      # the model chose to stop
    return {"text": tok.decode(new, skip_special_tokens=True).strip(),
            "stop_reason": "end_turn" if finished else "max_tokens",
            "usage": {"input_tokens": ids.shape[1], "output_tokens": len(new)},
            "seconds": round(dt, 1), "prompt": prompt}


SYSTEM = "You are a careful assistant for an EEG lab. Answer in at most three sentences."

# ---------------------------------------------------------------- 1 + 2. one call, everything visible
msgs = [{"role": "system", "content": SYSTEM},
        {"role": "user", "content": "What is a temporal response function (TRF) in speech EEG research?"}]
r = chat(msgs)
print("=" * 70, "\n1. WHAT THE MODEL RECEIVES (the whole prompt, after the chat template):\n")
print(r["prompt"])
print("2. WHAT COMES BACK:")
print({k: v for k, v in r.items() if k != "prompt"})
print(f"   speed: {r['usage']['output_tokens'] / r['seconds']:.1f} output tokens per second on this CPU")

# ---------------------------------------------------------------- 3. memory lives in your program
print("\n" + "=" * 70, "\n3. DOES THE MODEL REMEMBER?\n")
turn1 = [{"role": "system", "content": SYSTEM},
         {"role": "user", "content": "My participant code is P-0417 and the recording is 128 channels at 512 Hz."}]
a1 = chat(turn1, max_tokens=60)
print("turn 1 reply:", a1["text"])
forgot = chat([{"role": "system", "content": SYSTEM},
               {"role": "user", "content": "What was the participant code and the sampling rate I gave you?"}], max_tokens=60)
print("\nturn 2 WITHOUT resending history:", forgot["text"])
remembered = chat(turn1 + [{"role": "assistant", "content": a1["text"]},
                           {"role": "user", "content": "What was the participant code and the sampling rate I gave you?"}], max_tokens=60)
print("\nturn 2 WITH the history resent:", remembered["text"])
print(f"\ninput tokens: turn 1 = {a1['usage']['input_tokens']}, turn 2 with history = {remembered['usage']['input_tokens']}"
      " (you pay for the whole history again on every call)")

# ---------------------------------------------------------------- 4. temperature and seed
print("\n" + "=" * 70, "\n4. TEMPERATURE AND SEED\n")
q = [{"role": "system", "content": "Reply with one short title only."},
     {"role": "user", "content": "Suggest a title for a paper on cortical tracking of speech in noise."}]
for temp in [0.0, 0.7, 1.5]:
    outs = [chat(q, max_tokens=30, temperature=temp, seed=s)["text"] for s in range(5)]
    print(f"temperature {temp}: {len(set(outs))} different titles in 5 calls")
    for o in outs:
        print("    ", o)
same = [chat(q, max_tokens=30, temperature=0.7, seed=42)["text"] for _ in range(2)]
print("temperature 0.7, same seed twice -> identical:", same[0] == same[1])

# ---------------------------------------------------------------- 5. max_tokens too small
print("\n" + "=" * 70, "\n5. MAX_TOKENS TOO SMALL\n")
long_q = [{"role": "system", "content": SYSTEM},
          {"role": "user", "content": "List the main preprocessing steps for EEG before a TRF analysis."}]
for mt in [25, 300]:
    r = chat(long_q, max_tokens=mt)
    print(f"max_tokens={mt}: stop_reason={r['stop_reason']}, output_tokens={r['usage']['output_tokens']}")
    print("    ", r["text"][:400].replace("\n", " "))
