import sys
sys.path.insert(0, sys.path[0])
from figlib import *

TRACKS = [
 ("A", "Use AI agents", "Which agent tool should I use for this job, and how?", BLUE, BLUE_L, [
   ("A1", "Chat assistants with agent mode", "ChatGPT, Claude, Gemini, Copilot"),
   ("A2", "Research agents", "Deep Research, Perplexity, NotebookLM, Elicit"),
   ("A3", "Coding agents", "Claude Code, Codex, Copilot, Gemini CLI and more"),
   ("A4", "Browser and computer agents", "ChatGPT agent, Claude in Chrome, Manus, Comet"),
   ("A5", "Agent workflows", "connecting agents: Zapier, Make, n8n, frameworks, MCP, A2A"),
   ("A6", "Which tool for which job", "comparison tables and a decision guide"),
   ("A7", "AI agents for scientists", "literature, data analysis, writing, review"),
   ("A8", "Business agents at work", "Microsoft 365 Copilot, Agentforce, Glean")]),
 ("B", "How agents work inside", "What happens inside the model, layer by layer?", VIO, VIO_L, [
   ("B1", "Neural networks from zero", "neurons, layers, hidden layers, backprop"),
   ("B2", "Text as numbers", "tokens and embeddings"),
   ("B3", "The Transformer, layer by layer", "attention, feed-forward, residuals, norms"),
   ("B4", "How an LLM is trained", "pretraining, fine-tuning, RLHF, reasoning"),
   ("B5", "From LLM to agent", "tool use and the main agent architectures"),
   ("B6", "Fine-tuning and RL for agents", "PyTorch, LoRA, training on agent traces")]),
 ("C", "Build agents from scratch", "How do I build a reliable agent with only the raw API?", TEAL, TEAL_L, [
   ("C1", "Talking to an LLM in code", "API, sampling settings, structured output"),
   ("C2", "Tool calling and the agent loop", "a full agent in about 150 lines"),
   ("C3", "Context, memory and RAG", "what the model sees, and how to fill it"),
   ("C4", "Planning and reflection", "ReAct, plan-and-execute, Reflexion"),
   ("C5", "MCP and A2A protocols", "connect agents to tools and to each other"),
   ("C6", "Multi-agent systems", "orchestrator, workers, handoffs"),
   ("C7", "Coding and computer-use agents", "sandboxes, code edits, screen control"),
   ("C8", "Evaluation", "tests, benchmarks, LLM judges, statistics"),
   ("C9", "Safety and security", "prompt injection, permissions, sandboxing"),
   ("C10", "Production engineering", "FastAPI, Docker, queues, retries, cost"),
   ("C11", "Voice and multimodal agents", "speech in and out, images, real-time"),
   ("C12", "Data and SQL agents", "agents that query databases and tables")]),
 ("D", "Agent frameworks", "How do the frameworks companies use work, in every detail?", AMB, AMB_L, [
   ("D1", "LangChain and LangGraph", "graphs, state, checkpoints, LangSmith"),
   ("D2", "CrewAI", "agents with roles, tasks and crews"),
   ("D3", "Microsoft Agent Framework", "the successor to AutoGen"),
   ("D4", "OpenAI Agents SDK", "agents, handoffs, guardrails, tracing"),
   ("D5", "Claude Agent SDK", "the engine behind Claude Code"),
   ("D6", "Google ADK", "agents, tools and workflows on Gemini"),
   ("D7", "n8n", "visual agent workflows without code"),
   ("D8", "LlamaIndex", "data and document agents"),
   ("D9", "PydanticAI", "typed, tested agents in Python"),
   ("D10", "Hugging Face smolagents", "code-writing agents, open models"),
   ("D11", "DSPy", "programs that optimise their own prompts"),
   ("D12", "AWS Strands Agents", "model-driven agents from AWS")]),
 ("E", "Deploy and connect agents", "How do companies run agents in the cloud and link them together?", RED, RED_L, [
   ("E1", "AWS", "Bedrock, AgentCore, Strands on AWS"),
   ("E2", "Microsoft", "Foundry Agent Service, Copilot Studio"),
   ("E3", "Google Cloud", "Gemini Enterprise Agent Platform"),
   ("E4", "Connecting agents", "MCP and A2A across frameworks and clouds")]),
 ("S", "Specialisation · Speech, audio and the brain", "How do machines hear speech, and how do speech models relate to the brain?", "#db2777", "#fdf2f8", [
   ("S1", "How machines hear", "spectrograms, wav2vec 2.0, Whisper"),
   ("S2", "Speech models and the brain", "TRFs, layer encoding, decoding, BCIs"),
   ("S3", "A speech-tracking agent", "the agent runs the analysis, with nulls and controls")]),
]

W = 1600
PAD = 60
COLS = 3
CH, CG = 92, 18
def track_h(n):
    rows = (n + COLS - 1) // COLS
    return 110 + rows*CH + (rows-1)*CG + 30

H = 190 + 120 + sum(track_h(len(t[5])) + 50 for t in TRACKS) + 150 + 70
s = S(W, H)
s.t(PAD, 80, "AI agents: from user to builder", 44, 800, "#0f172a")
s.t(PAD, 120, "A course series for scientists. Start at 0, then follow tracks A to E, then the speech specialisation, and finish with the final project.", 20, 400, "#475569")

y = 160
cw = W - 2*PAD
# start here
s.rect(PAD, y, cw, 96, SLT_L, SLT, 2, 14)
s.circ(PAD+42, y+48, 24, SLT); s.t(PAD+42, y+56, "0", 22, 700, "#fff", "middle")
s.t(PAD+84, y+42, "Start here", 24, 700, "#0f172a")
s.t(PAD+84, y+72, "What an agent is, the AI agent stack layer by layer, 200+ terms, and what to install", 17, 400, "#334155")
y += 96
for (L, name, q, col, light, items) in TRACKS:
    s.arrow(f"M{W/2} {y+2} V{y+46}")
    y += 50
    h = track_h(len(items))
    s.rect(PAD, y, cw, h, light, col, 2, 16)
    s.circ(PAD+42, y+48, 24, col); s.t(PAD+42, y+56, L, 22, 700, "#fff", "middle")
    s.t(PAD+84, y+42, (f"Track {L} · {name}" if L!="S" else name), 24, 700, "#0f172a")
    s.t(PAD+84, y+72, q, 17, 500, col)
    iw = (cw - 60 - (COLS-1)*CG) / COLS
    for i, (code, title, sub) in enumerate(items):
        r, c = divmod(i, COLS)
        x = PAD + 30 + c*(iw+CG)
        yy = y + 105 + r*(CH+CG)
        s.rect(x, yy, iw, CH, "#ffffff", col, 1.5, 10)
        s.t(x+18, yy+36, code, 18, 800, col)
        s.t(x+70, yy+36, title, 18, 700, "#0f172a")
        s.t(x+70, yy+64, sub, 15, 400, "#475569")
    y += h
s.arrow(f"M{W/2} {y+2} V{y+46}")
y += 50
s.rect(PAD, y, cw, 130, "#fff7ed", "#ea580c", 2, 16)
s.circ(PAD+42, y+48, 24, "#ea580c"); s.t(PAD+42, y+55, "★", 22, 700, "#fff", "middle")
s.t(PAD+84, y+42, "Final project · A speech-neuroscience research agent", 24, 700, "#0f172a")
s.t(PAD+84, y+74, "Finds speech EEG datasets, runs a speech-tracking analysis in a sandbox, and writes a checked report.", 17, 400, "#334155")
s.t(PAD+84, y+102, "Built from scratch, then in one framework, with a full evaluation and a safety review.", 17, 400, "#334155")
y += 130
s.t(PAD, y+50, "Every track ends with a hands-on test.   Every lesson: plain explanation  →  diagram  →  how it works inside  →  every option in a table  →  hands-on lab  →  common mistakes  →  exercises", 16, 500, "#475569")
s.save(sys.argv[1] + "/roadmap")
