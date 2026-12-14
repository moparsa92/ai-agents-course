"""Figure for Course C1: one call to a language model, and the same call in three APIs."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
W, H = 1600, 870
s = S(W, H)
s.t(60, 66, "One call to a language model: your program sends everything, every time", 32, 800, "#0f172a")
s.t(60, 100, "The model keeps nothing between calls. History, rules and tools all travel inside the request.", 17, 400, "#475569")
def box(x, y, w, h, title, lines, col, light, mono=False):
    s.rect(x, y, w, h, light, col, 2, 14)
    s.t(x + 20, y + 34, title, 19, 800, col)
    for i, l in enumerate(lines):
        s.t(x + 20, y + 64 + i * 24, l, 15, 400, "#1e293b")
box(60, 140, 470, 270, "Request (JSON over HTTPS)", ["model: which model", "system: the standing rules", "messages: the WHOLE conversation so far",
    "   user, assistant, user, ...", "tools: what it may call (Course C2)", "max_tokens: the most it may write",
    "temperature / effort: how it samples or thinks", "+ your API key in a header"], BLUE, BLUE_L)
box(600, 170, 360, 210, "The provider's servers", ["1  chat template → one long text", "2  text → tokens (B2)", "3  the Transformer predicts token", "    after token (B3, B4)",
    "4  stop at end-of-turn or max_tokens"], VIO, VIO_L)
box(1030, 140, 510, 270, "Response (JSON)", ["content: text blocks (and tool calls)", "stop_reason: why it stopped", "   end_turn · max_tokens · tool_use · refusal",
    "usage: input_tokens, output_tokens", "   → this is what you pay for", "id, model: for your logs"], GRN, GRN_L)
s.arrow("M530 275 H590"); s.arrow("M960 275 H1020")
s.arrow("M1285 410 V490 H295 V420", dash=True)
s.t(560, 520, "next turn: append the reply and the new question to messages, send it all again", 16, 700, "#475569")
# mapping table
y0 = 570
s.rect(60, y0, 1480, 270, "#ffffff", "#cbd5e1", 1.5, 14)
cols = [80, 360, 720, 1100]
heads = ["", "Anthropic (Claude)", "OpenAI (GPT), Responses API", "Google (Gemini)"]
rows = [("call", "client.messages.create", "client.responses.create", "client.models.generate_content"),
        ("system prompt", "system=", "instructions=", "config.system_instruction"),
        ("conversation", "messages=[...]", "input= (text or list)", "contents="),
        ("answer text", "content[i].text (blocks)", "output_text", "text"),
        ("why it stopped", "stop_reason", "status, incomplete_details", "candidates[0].finish_reason"),
        ("tokens used", "usage.input_tokens / output_tokens", "usage.input_tokens / output_tokens", "usage_metadata.prompt_token_count / candidates_…")]
for c, h in zip(cols, heads):
    s.t(c, y0 + 36, h, 16, 800, "#0f172a")
for i, r in enumerate(rows):
    for j, (c, v) in enumerate(zip(cols, r)):
        s.t(c, y0 + 72 + i * 32, v, 15, 700 if j == 0 else 400, "#334155" if j == 0 else "#1e293b")
s.save(f"{out}/one-call")
