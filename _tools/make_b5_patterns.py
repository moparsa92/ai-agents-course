import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
W, H = 1600, 1180
s = S(W, H)
s.t(60, 66, "Seven ways to build with LLMs, from fixed workflows to autonomous agents", 32, 800, "#0f172a")
s.t(60, 100, "Left to right and top to bottom: more freedom for the model, more power, and more need for testing and guardrails.", 17, 400, "#475569")
PW, PH = 470, 330
def panel(i, title, sub, col, light):
    r, c = divmod(i, 3)
    x, y = 60 + c * (PW + 35), 130 + r * (PH + 30)
    s.rect(x, y, PW, PH, light, col, 2, 14)
    s.t(x + 20, y + 34, title, 20, 800, "#0f172a")
    s.t(x + 20, y + 58, sub, 14, 500, col)
    return x, y
def node(x, y, w, h, label, col="#334155", fill="#fff"):
    s.rect(x, y, w, h, fill, col, 1.6, 8)
    s.t(x + w/2, y + h/2 + 5, label, 14, 700, "#0f172a", "middle")
def llm(x, y, label="LLM", w=78): node(x, y, w, 34, label, BLUE, BLUE_L)
def tool(x, y, label, w=78): node(x, y, w, 34, label, TEAL, TEAL_L)
def ar(d): s.arrow(d)
# 1 prompt chaining
x, y = panel(0, "1  Prompt chaining", "fixed steps, each LLM call uses the last output", SLT, SLT_L)
yy = y + 140
node(x + 20, yy, 60, 34, "in"); llm(x + 105, yy, "LLM 1"); node(x + 205, yy, 60, 34, "check", AMB, AMB_L); llm(x + 290, yy, "LLM 2"); node(x + 390, yy, 60, 34, "out")
for a, b in [(80, 105), (183, 205), (265, 290), (368, 390)]: ar(f"M{x+a} {yy+17} H{x+b-4}")
s.t(x + 20, y + 250, "e.g. extract methods from a paper →", 14, 400, "#334155"); s.t(x + 20, y + 272, "check the JSON → write a summary table", 14, 400, "#334155")
# 2 routing
x, y = panel(1, "2  Routing", "a classifier sends each input to a specialised path", SLT, SLT_L)
node(x + 20, y + 140, 60, 34, "in"); llm(x + 110, y + 140, "router", 80)
for k, lab in enumerate(["stats Q", "EEG Q", "other"]):
    yy = y + 90 + k * 55; llm(x + 270, yy, lab, 90); ar(f"M{x+190} {y+157} L{x+266} {yy+17}")
ar(f"M{x+80} {y+157} H{x+106}")
s.t(x + 20, y + 290, "cheap model for easy inputs, strong for hard", 14, 400, "#334155")
# 3 parallelisation
x, y = panel(2, "3  Parallelisation", "split into independent parts, or vote", SLT, SLT_L)
node(x + 20, y + 140, 60, 34, "in")
for k in range(3):
    yy = y + 90 + k * 55; llm(x + 140, yy, f"LLM {k+1}"); ar(f"M{x+80} {y+157} L{x+136} {yy+17}"); ar(f"M{x+218} {yy+17} L{x+296} {y+157}")
node(x + 300, y + 140, 90, 34, "combine", AMB, AMB_L)
s.t(x + 20, y + 290, "e.g. screen 3 papers at once; 3 votes on one", 14, 400, "#334155")
# 4 orchestrator-workers
x, y = panel(3, "4  Orchestrator and workers", "an LLM decides the subtasks at run time", VIO, VIO_L)
llm(x + 30, y + 150, "orchestrator", 120)
for k in range(3):
    yy = y + 95 + k * 55; llm(x + 240, yy, f"worker {k+1}", 100); ar(f"M{x+150} {y+167} L{x+236} {yy+17}")
s.t(x + 20, y + 290, "e.g. a research agent that spawns searchers", 14, 400, "#334155")
# 5 evaluator-optimizer
x, y = panel(4, "5  Evaluator and optimiser", "one LLM drafts, another critiques, repeat", VIO, VIO_L)
llm(x + 60, y + 140, "writer", 100); llm(x + 290, y + 140, "critic", 100)
ar(f"M{x+160} {y+150} H{x+286}"); ar(f"M{x+290} {y+168} C{x+240} {y+230} {x+200} {y+230} {x+160} {y+168}")
s.t(x + 190, y + 130, "draft", 13, 600, "#334155"); s.t(x + 200, y + 250, "feedback", 13, 600, "#334155")
s.t(x + 20, y + 290, "e.g. revise a methods section against a checklist", 14, 400, "#334155")
# 6 agent
x, y = panel(5, "6  Agent (the loop)", "the LLM chooses tools until it decides it is done", BLUE, BLUE_L)
llm(x + 40, y + 140, "LLM", 90)
for k, lab in enumerate(["search", "Python", "files"]):
    yy = y + 90 + k * 55; tool(x + 300, yy, lab, 90)
ar(f"M{x+130} {y+150} C{x+200} {y+100} {x+250} {y+100} {x+296} {y+107}")
ar(f"M{x+296} {y+222} C{x+250} {y+230} {x+200} {y+220} {x+134} {y+170}")
s.t(x + 180, y + 95, "action", 13, 600, "#334155"); s.t(x + 170, y + 250, "observation", 13, 600, "#334155")
s.t(x + 20, y + 290, "e.g. Claude Code, ChatGPT agent, deep research", 14, 400, "#334155")
# 7 multi-agent bottom wide
yb = 130 + 2 * (PH + 30)
s.rect(60, yb, W - 120, 270, RED_L, RED, 2, 14)
s.t(80, yb + 34, "7  Multi-agent systems", 20, 800, "#0f172a")
s.t(80, yb + 58, "several agents, each with its own loop, tools and context, coordinated by a lead agent or by messages (A2A)", 14, 500, RED)
llm(W/2 - 60, yb + 72, "lead agent", 120)
for k, lab in enumerate(["literature agent", "data agent", "statistics agent", "writing agent"]):
    xx = 150 + k * 340
    s.rect(xx, yb + 130, 250, 66, "#fff", RED, 1.5, 10)
    s.t(xx + 125, yb + 156, lab, 15, 800, "#0f172a", "middle")
    s.t(xx + 125, yb + 180, "own loop, tools and context window", 12, 500, "#475569", "middle")
    ar(f"M{W/2} {yb+106} L{xx+125} {yb+126}")
s.t(80, yb + 225, "Anthropic's research system: lead + parallel subagents beat a single agent by 90% on its internal research eval, using about 15× more tokens than a chat.", 15, 500, "#334155")
s.t(80, yb + 250, "Use it when the work splits into independent parts that each need a lot of reading. Otherwise one agent is simpler, cheaper and easier to debug.", 15, 500, "#334155")
s.save(out + "/agent-patterns")
