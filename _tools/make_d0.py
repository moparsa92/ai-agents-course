"""Figure for Track D0: the seven parts every agent framework has, and the twelve frameworks of Track D."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
s = S(1600, 900)
s.t(60, 64, "Every agent framework is the same seven parts with different names", 30, 800, "#0f172a")
s.t(60, 98, "Track D runs one task, two tools and one local model through twelve frameworks, so only the framework changes.", 17, 400, "#475569")
parts = [("Model backend", "who answers", BLUE, BLUE_L), ("System prompt", "who the agent is", SLT, SLT_L),
         ("Tools", "functions + schemas", TEAL, TEAL_L), ("The loop", "call, run tools, repeat", VIO, VIO_L),
         ("Step limit", "when to stop", RED, RED_L), ("State / memory", "what it remembers", AMB, AMB_L),
         ("Trace", "what happened", GRN, GRN_L)]
for i, (h, a, c, cl) in enumerate(parts):
    x = 60 + i * 212
    s.rect(x, 140, 196, 120, cl, c, 2, 12)
    s.t(x + 16, 182, h, 17, 800, c)
    s.t(x + 16, 214, a, 14.5, 400, "#1e293b")
fws = [("D1", "LangChain + LangGraph", "graph of nodes"), ("D2", "CrewAI", "role-playing crews"),
       ("D3", "Microsoft Agent Framework", "agents + workflows"), ("D4", "OpenAI Agents SDK", "agents, handoffs"),
       ("D5", "Claude Agent SDK", "Claude Code as a library"), ("D6", "Google ADK", "agents, sessions, events"),
       ("D7", "n8n", "visual workflows"), ("D8", "LlamaIndex", "retrieval + agent workflows"),
       ("D9", "PydanticAI", "typed outputs"), ("D10", "smolagents", "agents that write code"),
       ("D11", "DSPy", "compiled prompts"), ("D12", "AWS Strands", "model-driven loop, Bedrock")]
for i, (n, name, idea) in enumerate(fws):
    x, y = 60 + (i % 4) * 372, 320 + (i // 4) * 120
    s.rect(x, y, 352, 100, "#ffffff", "#cbd5e1", 1.5, 12)
    s.t(x + 18, y + 38, n, 17, 800, VIO)
    s.t(x + 74, y + 38, name, 17, 700, "#0f172a")
    s.t(x + 74, y + 70, idea, 14.5, 400, "#475569")
s.rect(60, 690, 1480, 180, SLT_L, SLT, 1.5, 14)
s.t(84, 730, "The shared setup (D0)", 19, 800, "#0f172a")
s.t(84, 768, "llm_server.py: Qwen3-4B-Instruct behind an OpenAI-compatible endpoint, http://127.0.0.1:8001/v1, no key needed", 16, 400, "#1e293b")
s.t(84, 800, "common.py: list_stimuli(), word_stats(stimulus), the task, and check(): correct = 581 words and 196.35 words per minute", 16, 400, "#1e293b")
s.t(84, 832, "LLM_BASE_URL / LLM_API_KEY / LLM_MODEL switch every lesson to any provider. The Claude Agent SDK uses Claude models only.", 16, 400, "#1e293b")
s.save(out + "/framework-map")
