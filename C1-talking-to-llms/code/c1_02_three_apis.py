"""Lesson C1.2: the same question to Claude, GPT and Gemini through their official Python SDKs.

Each function sends ONE request and returns the same five things, so you can compare them:
text, stop reason, input tokens, output tokens, seconds.

Keys are read from environment variables (or from a .env file next to this script):
    ANTHROPIC_API_KEY   OPENAI_API_KEY   GEMINI_API_KEY
A provider without a key is skipped. Never paste a key into the code.

Run:  python c1_02_three_apis.py
Needs: pip install anthropic openai google-genai python-dotenv

Model names change often. Check each provider's model list and edit the three lines below.
"""
import os, time
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().with_name(".env"))       # also looks for .env next to this file
    load_dotenv()                                        # ... and in the current folder
except ImportError:
    pass

CLAUDE_MODEL = "claude-opus-5-5"
OPENAI_MODEL = "gpt-5.5"
GEMINI_MODEL = "gemini-3.8-flash"

SYSTEM = "You are a careful assistant for an EEG lab. Answer in at most three sentences."
QUESTION = "What is a temporal response function (TRF) in speech EEG research?"


def ask_claude():
    import anthropic
    client = anthropic.Anthropic()                       # reads ANTHROPIC_API_KEY
    t0 = time.time()
    r = client.beta.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=16000,
        system=SYSTEM,                                   # the system prompt is its own field
        messages=[{"role": "user", "content": QUESTION}],
        output_config={"effort": "low"},                 # a short factual answer needs little thinking
        betas=["server-side-fallback-2026-07-01"],       # if the request is declined, retry on a fallback model
        fallbacks="default",
    )
    text = "".join(b.text for b in r.content if b.type == "text")   # content is a LIST of blocks
    return text, r.stop_reason, r.usage.input_tokens, r.usage.output_tokens, time.time() - t0


def ask_gpt():
    from openai import OpenAI
    client = OpenAI()                                    # reads OPENAI_API_KEY
    t0 = time.time()
    r = client.responses.create(
        model=OPENAI_MODEL,
        instructions=SYSTEM,                             # OpenAI's name for the system prompt
        input=QUESTION,
    )
    stop = r.status if r.incomplete_details is None else f"incomplete: {r.incomplete_details.reason}"
    return r.output_text, stop, r.usage.input_tokens, r.usage.output_tokens, time.time() - t0


def ask_gemini():
    from google import genai
    from google.genai import types
    client = genai.Client()                              # reads GEMINI_API_KEY (or GOOGLE_API_KEY)
    t0 = time.time()
    r = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=QUESTION,
        config=types.GenerateContentConfig(system_instruction=SYSTEM),
    )
    u = r.usage_metadata
    return (r.text, r.candidates[0].finish_reason, u.prompt_token_count,
            u.candidates_token_count, time.time() - t0)


PROVIDERS = [("Claude", "ANTHROPIC_API_KEY", ask_claude),
             ("GPT", "OPENAI_API_KEY", ask_gpt),
             ("Gemini", "GEMINI_API_KEY", ask_gemini)]

if __name__ == "__main__":
    for name, key, fn in PROVIDERS:
        if not (os.environ.get(key) or (name == "Gemini" and os.environ.get("GOOGLE_API_KEY"))):
            print(f"\n--- {name}: skipped (no {key})")
            continue
        try:
            text, stop, n_in, n_out, sec = fn()
        except Exception as e:                           # show the error class: it tells you what went wrong
            print(f"\n--- {name}: {type(e).__name__}: {e}")
            continue
        print(f"\n--- {name}  stop={stop}  input={n_in} tokens  output={n_out} tokens  {sec:.1f} s")
        print(text.strip())
