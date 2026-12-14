import sys, html
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]

ORANGE, ORANGE_L = "#ea580c", "#fff7ed"
PINK, PINK_L = "#db2777", "#fdf2f8"
CYAN, CYAN_L = "#0891b2", "#ecfeff"
IND, IND_L = "#4f46e5", "#eef2ff"

# top of the stack first (what the user touches) down to hardware
LAYERS = [
 ("10", "Products", "finished agents you use", RED, RED_L,
  ["ChatGPT", "Claude", "Gemini", "Microsoft Copilot", "Perplexity", "NotebookLM", "Claude Code", "Codex", "Cursor", "GitHub Copilot", "Manus", "Agentforce"]),
 ("9", "Safety and governance", "keep agents safe, legal and in bounds", PINK, PINK_L,
  ["guardrails", "Llama Guard", "NeMo Guardrails", "OWASP Top 10 (LLM, Agentic)", "NIST AI RMF", "EU AI Act", "ISO/IEC 42001", "human approval"]),
 ("8", "Deployment platforms", "where companies run agents", ORANGE, ORANGE_L,
  ["Amazon Bedrock AgentCore", "Microsoft Foundry Agent Service", "Gemini Enterprise Agent Platform", "Docker", "FastAPI", "Kubernetes"]),
 ("7", "Observability", "record and inspect every step", SLT, SLT_L,
  ["OpenTelemetry", "LangSmith", "Langfuse", "Arize Phoenix", "W&B Weave", "Braintrust"]),
 ("6", "Evaluation", "measure if the agent really works", AMB, AMB_L,
  ["SWE-bench Verified", "τ²-bench", "GAIA", "OSWorld", "BrowseComp", "Inspect", "promptfoo", "DeepEval", "RAGAS"]),
 ("5", "Memory and knowledge", "what the agent can look up and remember", GRN, GRN_L,
  ["embeddings", "RAG", "pgvector", "Pinecone", "Qdrant", "Weaviate", "Chroma", "Milvus", "Mem0", "Letta"]),
 ("4", "Tools and protocols", "how the agent acts on the world", TEAL, TEAL_L,
  ["function calling", "MCP", "A2A", "code sandbox", "browser (Playwright)", "computer use", "web search", "APIs"]),
 ("3", "Orchestration", "the agent loop and the frameworks", IND, IND_L,
  ["your own loop", "LangGraph", "CrewAI", "Microsoft Agent Framework", "OpenAI Agents SDK", "Claude Agent SDK", "Google ADK", "LlamaIndex", "PydanticAI", "smolagents", "DSPy", "Strands", "n8n"]),
 ("2", "Model access and serving", "how a model is called and run", CYAN, CYAN_L,
  ["OpenAI API", "Anthropic API", "Gemini API", "Amazon Bedrock", "Microsoft Foundry", "Vertex AI", "OpenRouter", "LiteLLM", "vLLM", "SGLang", "llama.cpp", "Ollama"]),
 ("1", "Models", "the language model: the agent's “brain”", BLUE, BLUE_L,
  ["GPT (OpenAI)", "Claude (Anthropic)", "Gemini (Google)", "Llama (Meta)", "Qwen (Alibaba)", "DeepSeek", "Mistral", "Gemma", "gpt-oss", "embedding models"]),
 ("0", "Hardware", "the chips that run the model", VIO, VIO_L,
  ["NVIDIA GPUs (H100, B200)", "Google TPUs", "AWS Trainium and Inferentia", "AMD Instinct", "your laptop (small models)"]),
]

W = 1800
PAD = 50
LW = 380          # label column width
RH = 0            # computed per row
s_rows = []
CH, CG, CPAD = 34, 10, 14
def chip_w(t): return 16 + len(t) * 9.3
def layout(chips, width):
    rows, cur, x = [], [], 0
    for c in chips:
        w = chip_w(c)
        if cur and x + w > width:
            rows.append(cur); cur, x = [], 0
        cur.append((c, x, w)); x += w + CG
    if cur: rows.append(cur)
    return rows

area = W - 2*PAD - LW - 30
heights = []
for L in LAYERS:
    nr = len(layout(L[5], area))
    heights.append(max(96, 2*CPAD + nr*CH + (nr-1)*CG + 8))
H = 170 + sum(heights) + 10*len(LAYERS) + 90
s = S(W, H)
s.t(PAD, 70, "The AI agent stack", 40, 800, "#0f172a")
s.t(PAD, 106, "Every name you will meet in this field, placed on the layer where it belongs. Users touch the top; the bottom does the computing.", 18, 400, "#475569")
y = 140
for (n, name, sub, col, light), h in zip([L[:5] for L in LAYERS], heights):
    chips = [L for L in LAYERS if L[0] == n][0][5]
    s.rect(PAD, y, W-2*PAD, h, light, col, 2, 14)
    s.circ(PAD+36, y+h/2, 20, col); s.t(PAD+36, y+h/2+7, n, 19, 700, "#fff", "middle")
    s.t(PAD+70, y+h/2-4, name, 21, 700, "#0f172a")
    s.t(PAD+70, y+h/2+22, sub, 15, 500, col)
    rows = layout(chips, area)
    tot = len(rows)*CH + (len(rows)-1)*CG
    yy = y + (h - tot)/2
    x0 = PAD + LW + 10
    for r in rows:
        for (c, x, w) in r:
            s.rect(x0+x, yy, w, CH, "#ffffff", col, 1.3, 17)
            s.t(x0+x+w/2, yy+23, c, 15, 500, "#1e293b", "middle")
        yy += CH + CG
    y += h + 10
s.t(PAD, y+40, "Course links: 0 B4, B6 · 1 B1–B5 · 2 C1 · 3 Track C, Track D · 4 C2, C5, C7 · 5 C3 · 6 C8 · 7 C10 · 8 Track E · 9 C9 · 10 Track A", 16, 500, "#475569")
s.save(out + "/ai-agent-stack")

# ---------- one request through the stack ----------
steps = [
 ("You", "“Summarise new EEG papers on speech and save the list to my notes.”", SLT, SLT_L, "10"),
 ("Product / app", "the app adds its system prompt and your settings, then starts the loop", RED, RED_L, "10"),
 ("Orchestration", "the loop (or a framework such as LangGraph) builds the context and calls the model", IND, IND_L, "3"),
 ("Model access", "the request goes over HTTPS to an API (e.g. the Anthropic API or Amazon Bedrock)", CYAN, CYAN_L, "2"),
 ("Model on hardware", "the model runs on GPUs or TPUs and returns a tool call: search_papers(…)", BLUE, BLUE_L, "1, 0"),
 ("Tools", "your code runs the search through an MCP server and returns results", TEAL, TEAL_L, "4"),
 ("Memory", "relevant notes are fetched from a vector database and added to the context", GRN, GRN_L, "5"),
 ("Loop again", "model → tool → result, until the summary is done", IND, IND_L, "3"),
 ("Guardrails", "the output is checked; writing to notes may need your approval", PINK, PINK_L, "9"),
 ("Tracing", "every step is recorded, so you can debug and evaluate later", SLT, SLT_L, "7, 6"),
]
W2, H2 = 1500, 170 + len(steps)*78 + 60
s = S(W2, H2)
s.t(60, 68, "One request, through the whole stack", 36, 800, "#0f172a")
s.t(60, 102, "The numbers on the right are the stack layers from the AI agent stack diagram.", 18, 400, "#475569")
y = 140
for i, (t, d, col, light, lay) in enumerate(steps):
    s.rect(60, y, W2-120, 62, light, col, 1.8, 12)
    s.circ(96, y+31, 17, col); s.t(96, y+37, str(i+1), 16, 700, "#fff", "middle")
    s.t(128, y+38, t, 19, 700, "#0f172a")
    s.t(390, y+38, d, 16, 400, "#334155")
    s.t(W2-80, y+38, "layer " + lay, 15, 600, col, "end")
    if i < len(steps)-1:
        s.arrow(f"M96 {y+64} V{y+76}")
    y += 78
s.save(out + "/one-request-through-the-stack")
