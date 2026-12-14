"""Figures for Course A5: agent workflow patterns and the worked literature pipeline."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]

def node(s, x, y, w, h, label, col, fill, sub=None):
    s.rect(x, y, w, h, fill, col, 2, 10)
    s.t(x + w / 2, y + (h / 2 + 6 if not sub else h / 2 - 4), label, 16, 700, "#0f172a", "middle")
    if sub:
        s.t(x + w / 2, y + h / 2 + 18, sub, 13, 400, "#475569", "middle")

def io(s, x, y, label):
    s.rect(x, y, 90, 50, SLT_L, SLT, 1.5, 25)
    s.t(x + 45, y + 31, label, 15, 700, SLT, "middle")

# each pattern drawn in a 760 x 330 panel whose top-left is (ox, oy)
def p_chain(s, ox, oy):
    io(s, ox, oy + 140, "input")
    xs = [ox + 130, ox + 330, ox + 530]
    for i, (x, l) in enumerate(zip(xs, ["Agent A", "Agent B", "Agent C"])):
        node(s, x, oy + 125, 150, 80, l, BLUE, BLUE_L, ["extract", "analyse", "write"][i])
    s.arrow(f"M{ox+90} {oy+165} H{ox+126}")
    s.arrow(f"M{ox+280} {oy+165} H{ox+326}")
    s.arrow(f"M{ox+480} {oy+165} H{ox+526}")
    s.arrow(f"M{ox+680} {oy+165} H{ox+720}")
    s.rect(ox + 380, oy + 245, 210, 44, AMB_L, AMB, 1.5, 8)
    s.t(ox + 485, oy + 273, "gate: check before going on", 13, 700, AMB, "middle")
    s.arrow(f"M{ox+430} {oy+205} V{oy+243}", dash=True, col=AMB)

def p_route(s, ox, oy):
    io(s, ox, oy + 140, "input")
    node(s, ox + 130, oy + 125, 150, 80, "Router", VIO, VIO_L, "classifies")
    s.arrow(f"M{ox+90} {oy+165} H{ox+126}")
    for i, (l, sub) in enumerate([("Path 1", "empirical study"), ("Path 2", "review"), ("Path 3", "off-topic: drop")]):
        y = oy + 30 + i * 105
        node(s, ox + 400, y, 180, 70, l, BLUE, BLUE_L, sub)
        s.arrow(f"M{ox+280} {oy+165} L{ox+396} {y+35}")
    s.t(ox + 600, oy + 170, "only one path runs", 14, 700, VIO)

def p_parallel(s, ox, oy):
    io(s, ox, oy + 140, "items")
    for i in range(3):
        y = oy + 30 + i * 105
        node(s, ox + 200, y, 170, 70, f"Agent (copy {i+1})", BLUE, BLUE_L, f"paper {i+1}")
        s.arrow(f"M{ox+90} {oy+165} L{ox+196} {y+35}")
        s.arrow(f"M{ox+370} {y+35} L{ox+476} {oy+165}")
    node(s, ox + 480, oy + 125, 160, 80, "Merge (code)", GRN, GRN_L, "table, vote")
    s.t(ox + 200, oy + 330, "same agent, many inputs, at the same time", 14, 700, "#475569")

def p_orch(s, ox, oy):
    io(s, ox, oy + 30, "goal")
    node(s, ox + 130, oy + 15, 220, 80, "Orchestrator", VIO, VIO_L, "plans the subtasks")
    s.arrow(f"M{ox+90} {oy+55} H{ox+126}")
    for i in range(3):
        x = ox + 40 + i * 220
        node(s, x, oy + 170, 180, 70, f"Worker {i+1}", BLUE, BLUE_L, ["search A", "search B", "search C"][i])
        s.arrow(f"M{ox+240} {oy+95} L{x+90} {oy+166}")
        s.arrow(f"M{x+90} {oy+240} L{ox+460} {oy+276}", col=GRN)
    node(s, ox + 400, oy + 270, 180, 54, "Merge", GRN, GRN_L)
    s.t(ox + 400, oy + 60, "the number and kind of", 13, 400, "#475569")
    s.t(ox + 400, oy + 78, "subtasks is decided at run time", 13, 400, "#475569")

def p_evalopt(s, ox, oy):
    io(s, ox, oy + 140, "task")
    node(s, ox + 140, oy + 125, 170, 80, "Generator", BLUE, BLUE_L, "writes a draft")
    node(s, ox + 430, oy + 125, 170, 80, "Evaluator", RED, RED_L, "checks it")
    s.arrow(f"M{ox+90} {oy+165} H{ox+136}")
    s.arrow(f"M{ox+310} {oy+150} H{ox+426}")
    s.t(ox + 368, oy + 140, "draft", 13, 700, "#475569", "middle")
    s.arrow(f"M{ox+515} {oy+205} V{oy+260} H{ox+225} V{oy+209}", col=RED)
    s.t(ox + 370, oy + 285, "feedback (until OK or max rounds)", 13, 700, RED, "middle")
    s.arrow(f"M{ox+600} {oy+165} H{ox+680}", col=GRN)
    s.t(ox + 640, oy + 150, "OK", 14, 700, GRN, "middle")

def p_handoff(s, ox, oy):
    io(s, ox, oy + 140, "request")
    node(s, ox + 130, oy + 125, 150, 80, "Triage", VIO, VIO_L, "who owns this?")
    s.arrow(f"M{ox+90} {oy+165} H{ox+126}")
    for i, (l, sub) in enumerate([("Statistics agent", "takes over"), ("Data agent", ""), ("Writing agent", "")]):
        y = oy + 30 + i * 105
        node(s, ox + 400, y, 190, 70, l, BLUE, BLUE_L, sub or None)
        s.arrow(f"M{ox+280} {oy+165} L{ox+396} {y+35}", dash=(i > 0))
    s.arrow(f"M{ox+590} {oy+65} H{ox+700}")
    s.t(ox + 600, oy + 100, "answers the user", 13, 700, "#475569")
    s.t(ox + 600, oy + 118, "directly", 13, 700, "#475569")

def p_human(s, ox, oy):
    node(s, ox + 10, oy + 125, 160, 80, "Agents", BLUE, BLUE_L, "propose")
    s.rect(ox + 250, oy + 110, 200, 110, AMB_L, AMB, 2.5, 12)
    s.t(ox + 350, oy + 155, "A person", 17, 800, AMB, "middle")
    s.t(ox + 350, oy + 180, "approves, edits", 13, 400, "#475569", "middle")
    s.t(ox + 350, oy + 198, "or stops", 13, 400, "#475569", "middle")
    node(s, ox + 530, oy + 125, 160, 80, "Agents", BLUE, BLUE_L, "act")
    s.arrow(f"M{ox+170} {oy+165} H{ox+246}")
    s.arrow(f"M{ox+450} {oy+165} H{ox+526}", col=GRN)
    s.t(ox + 350, oy + 270, "before anything costly or hard to undo:", 13, 700, "#475569", "middle")
    s.t(ox + 350, oy + 290, "sending, deleting, spending, publishing", 13, 400, "#475569", "middle")

PATTERNS = [
    ("chain", "1  Chain (pipeline)", "Fixed steps in a fixed order. Each output is the next input.", p_chain),
    ("route", "2  Routing", "A classifier sends each input down one of several paths.", p_route),
    ("parallel", "3  Parallel (map, then merge)", "The same agent on many inputs at once; code merges the results.", p_parallel),
    ("orchestrator", "4  Orchestrator-workers", "A planner decides the subtasks at run time and hands them out.", p_orch),
    ("evaluator", "5  Evaluator-optimizer", "One agent writes, another checks, feedback goes back, bounded.", p_evalopt),
    ("handoff", "6  Handoff", "Triage passes the whole conversation to the specialist who owns it.", p_handoff),
    ("human", "7  Human in the loop", "The workflow pauses until a person decides.", p_human),
]

for key, title, cap, fn in PATTERNS:
    s = S(800, 440)
    s.t(30, 46, title, 24, 800, "#0f172a")
    s.t(30, 74, cap, 15, 400, "#475569")
    fn(s, 30, 95)
    s.save(f"{out}/pattern-{key}")

# overview grid
s = S(1640, 1900)
s.t(40, 60, "Seven ways to connect agents", 34, 800, "#0f172a")
s.t(40, 94, "Every multi-agent system you will meet is built from these, usually several at once.", 17, 400, "#475569")
for i, (key, title, cap, fn) in enumerate(PATTERNS):
    ox, oy = 40 + (i % 2) * 800, 130 + (i // 2) * 440
    s.rect(ox - 10, oy - 10, 780, 420, "#ffffff", "#e2e8f0", 1.5, 14)
    s.t(ox + 10, oy + 26, title, 20, 800, "#0f172a")
    s.t(ox + 10, oy + 50, cap, 13.5, 400, "#475569")
    fn(s, ox + 5, oy + 60)
# workflow vs agent box in last cell
ox, oy = 840, 130 + 3 * 440
s.rect(ox - 10, oy - 10, 780, 420, SLT_L, SLT, 1.5, 14)
s.t(ox + 10, oy + 26, "Who decides the next step?", 20, 800, "#0f172a")
rows = [("Workflow", "your code decides; models fill in the steps", BLUE),
        ("", "predictable, cheap, testable: patterns 1, 2, 3, 5, 7", BLUE),
        ("Agent", "the model decides the next step at run time", VIO),
        ("", "flexible, costlier, harder to test: patterns 4, 6", VIO),
        ("Rule", "use the least autonomy that does the job", GRN)]
for j, (a, b, c) in enumerate(rows):
    s.t(ox + 20, oy + 90 + j * 52, a, 18, 800, c)
    s.t(ox + 140, oy + 90 + j * 52, b, 16, 400, "#1e293b")
s.save(f"{out}/patterns")

# the worked pipeline
s = S(1700, 980)
s.t(50, 62, "The worked example: from a question to a checked paragraph", 32, 800, "#0f172a")
s.t(50, 96, "Five model agents with narrow briefs, four code steps, one person. Every hand-over is a file you can open.", 17, 400, "#475569")
steps = [("Planner", "LLM", "question -> 3 queries", VIO, VIO_L), ("Searchers x3", "code, parallel", "OpenAlex API", BLUE, BLUE_L),
         ("You", "human gate", "approve the list", AMB, AMB_L), ("Router", "LLM", "empirical / review / ...", VIO, VIO_L),
         ("Extractor", "LLM, parallel", "N, population, quote", BLUE, BLUE_L)]
for i, (a, b, c, col, fill) in enumerate(steps):
    x = 50 + i * 330
    s.rect(x, 150, 270, 130, fill, col, 2, 12)
    s.t(x + 20, 188, a, 21, 800, col)
    s.t(x + 20, 216, b, 14, 700, "#475569")
    s.t(x + 20, 248, c, 15, 400, "#1e293b")
    if i < 4:
        s.arrow(f"M{x+270} 215 H{x+326}")
steps2 = [("Checker", "code", "quote in abstract?", RED, RED_L), ("Analyst", "code", "table, stats, figure", GRN, GRN_L),
          ("Writer", "LLM", "paragraph from facts", BLUE, BLUE_L), ("Reviewer", "code + LLM", "numbers, citations", RED, RED_L),
          ("Report", "code", "report.md + trace", SLT, SLT_L)]
s.arrow("M1505 280 V330 H185 V376")
for i, (a, b, c, col, fill) in enumerate(steps2):
    x = 50 + i * 330
    s.rect(x, 380, 270, 130, fill, col, 2, 12)
    s.t(x + 20, 418, a, 21, 800, col)
    s.t(x + 20, 446, b, 14, 700, "#475569")
    s.t(x + 20, 478, c, 15, 400, "#1e293b")
    if i < 4:
        s.arrow(f"M{x+270} 445 H{x+326}")
s.arrow("M150 510 V560 H1650 V215 H1600", dash=True, col=RED)
s.t(700, 585, "rejected: one retry with the reason", 14, 700, RED)
s.arrow("M1100 510 V545 H790 V514", dash=True, col=RED)
s.t(820, 540, "max 3 rounds", 14, 700, RED)
s.rect(50, 640, 1600, 290, "#ffffff", "#e2e8f0", 1.5, 14)
s.t(80, 682, "What travels between the agents", 21, 800, "#0f172a")
for j, l in enumerate(["1_queries.json   a list of 3 strings", "2_papers.json   id, title, year, abstract for each paper",
                       "4_routes.json   one label per paper", "5_extractions.json   the extracted fields, the quote, checked yes/no",
                       "7_facts.json   only the checked rows and the statistics: the writer sees nothing else",
                       "report.md, table.csv, sample_sizes.png, trace.jsonl   for you and for a reviewer"]):
    s.t(80, 722 + j * 34, l, 16)
s.save(f"{out}/pipeline")
print("ok")
