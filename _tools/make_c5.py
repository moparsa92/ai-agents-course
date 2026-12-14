"""Figure for Course C5: how MCP connects hosts, clients and servers."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
s = S(1600, 940)
s.t(60, 64, "MCP: one plug between agents and tools", 32, 800, "#0f172a")
s.t(60, 98, "Write a tool server once; every MCP host (Claude, ChatGPT, Cursor, VS Code, Gemini CLI, your own harness) can use it.", 17, 400, "#475569")

def box(x, y, w, h, title, lines, col, light, ts=19):
    s.rect(x, y, w, h, light, col, 2, 14)
    s.t(x + 20, y + 34, title, ts, 800, col)
    for i, l in enumerate(lines):
        s.t(x + 20, y + 62 + i * 23, l, 15, 400, "#1e293b")

box(60, 140, 470, 420, "Host application", ["the app the person uses:", "Claude Desktop, Claude Code, Cursor,", "VS Code, ChatGPT, or mini_agent.py", "", "owns the model and the agent loop", "decides which tools the model sees", "asks the person before risky calls"], BLUE, BLUE_L)
for i, n in enumerate(["MCP client 1", "MCP client 2"]):
    box(90, 380 + i * 85, 410, 66, n, [], BLUE, "#ffffff", 16)
    s.t(260, 420 + i * 85, "one connection per server", 14, 400, "#475569")
box(1070, 140, 470, 250, "Server: speech-eeg (this course)", ["tools: list_files, textgrid_summary,", "   word_stats, channels_summary", "resource: bids://{dataset}/README", "prompt: describe_stimulus", "runs locally, reads only SPEECH_EEG_ROOT"], TEAL, TEAL_L)
box(1070, 420, 470, 140, "Server: any other", ["GitHub, Slack, a database, a lab LIMS,", "a remote service over HTTPS with OAuth"], SLT, SLT_L)
s.arrow("M500 405 H780 V290 H1060"); s.arrow("M1060 310 H800 V425 H500", dash=True)
s.arrow("M500 498 H1060"); s.arrow("M1060 518 H500", dash=True)
s.t(560, 270, "JSON-RPC 2.0 over stdio (local) or Streamable HTTP (remote)", 15, 700, "#334155")
s.t(640, 545, "requests →     ← results, notifications", 15, 400, "#475569")
# primitives
s.rect(60, 600, 1480, 300, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(84, 638, "What each side offers", 19, 800, "#0f172a")
rows = [("Server → Tools", "functions the MODEL decides to call (word_stats). Name, description, JSON Schema, result.", TEAL),
        ("Server → Resources", "data the APPLICATION attaches by URI (bids://ds004408/README); read, not executed.", TEAL),
        ("Server → Prompts", "templates the PERSON picks from a menu (describe_stimulus).", TEAL),
        ("Client → Sampling", "the server asks the host's model to write something, with the person's approval.", BLUE),
        ("Client → Roots, Elicitation", "which folders the server may use; the server asks the person a question.", BLUE),
        ("Lifecycle", "initialize (versions, capabilities) → list → call → notifications → shutdown.", SLT)]
for i, (a, b, c) in enumerate(rows):
    s.t(84, 676 + i * 36, a, 16, 800, c)
    s.t(380, 676 + i * 36, b, 16, 400, "#1e293b")
s.save(f"{out}/mcp")
