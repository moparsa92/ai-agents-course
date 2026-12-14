"""Figures for Course A6: the decision path for choosing a tool, and the A1 scorecard."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]

# ---------- 1. the decision path ----------
s = S(1500, 1000)
s.t(750, 50, "Which kind of tool? Ask six questions, in this order", 28, 800, "#0f172a", "middle")
s.t(750, 82, "The first yes decides. Whatever the answer, the last step is the same.", 17, 400, "#475569", "middle")

qs = [
    ("1", "Does the input contain data you may not share?", "participant data, unpublished results, patient records"),
    ("2", "Will you do this again and again?", "every week, every new paper, every new recording"),
    ("3", "Must it run code or change files?", "analysis, plots, refactoring, a repository"),
    ("4", "Must it click and type on websites?", "portals without an API, forms, downloads"),
    ("5", "Does it need many sources you don't have yet?", "a field you don't know, a broad literature question"),
    ("6", "Are the answers in documents you already have?", "5 to 50 papers, protocols, your own notes"),
]
ans = [
    ("Local model, or a tool your institution approved", "D0 local server, E1–E3 cloud with a data agreement", RED, RED_L),
    ("A workflow", "A5: n8n, Make, Zapier, or code with LangGraph and friends", VIO, VIO_L),
    ("A coding agent", "A3: Claude Code, Codex, Copilot, Gemini CLI", BLUE, BLUE_L),
    ("A browser agent, read-only first", "A4: Claude in Chrome, ChatGPT, Comet", AMB, AMB_L),
    ("Deep research", "A2.1: ChatGPT, Gemini, Claude, Perplexity", TEAL, TEAL_L),
    ("A grounded notebook", "A2.2: NotebookLM, or projects with files", GRN, GRN_L),
]
y0, step = 120, 125
for i, ((n, q, sub), (a, asub, col, fill)) in enumerate(zip(qs, ans)):
    y = y0 + i * step
    s.rect(60, y, 640, 90, SLT_L, SLT, 1.5, 12)
    s.circ(100, y + 45, 22, SLT)
    s.t(100, y + 52, n, 20, 800, "#ffffff", "middle")
    s.t(140, y + 40, q, 19, 700, "#0f172a")
    s.t(140, y + 66, sub, 15, 400, "#475569")
    s.arrow(f"M700 {y+45} H806", col=col)
    s.t(752, y + 36, "yes", 15, 700, col, "middle")
    s.rect(810, y, 630, 90, fill, col, 2, 12)
    s.t(835, y + 40, a, 19, 700, "#0f172a")
    s.t(835, y + 66, asub, 15, 400, "#475569")
    if i < len(qs) - 1:
        s.arrow(f"M380 {y+90} V{y+step-4}")
        s.t(392, y + 112, "no", 15, 700, SLT)
y = y0 + 6 * step
s.arrow(f"M380 {y-35} V{y+6}")
s.t(392, y - 10, "no", 15, 700, SLT)
s.rect(60, y + 10, 640, 70, SLT_L, SLT, 1.5, 12)
s.t(85, y + 53, "A chat assistant (A1): ChatGPT, Claude, Gemini, Copilot", 19, 700, "#0f172a")
s.rect(810, y + 10, 630, 70, "#fff7ed", RED, 2.5, 12)
s.t(835, y + 42, "Every path ends here: check the answer", 19, 800, RED)
s.t(835, y + 66, "against the files, the paper or the database, never another AI", 15, 400, "#475569")
s.arrow(f"M700 {y+45} H806", col=RED)
s.save(f"{out}/decision-path")

# ---------- 2. the A1 scorecard with intervals ----------
from math import sqrt
def wilson(k, n, z=1.96):
    p = k / n
    c = (p + z*z/(2*n)) / (1 + z*z/n)
    h = z*sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return max(0, c-h), min(1, c+h)

rows = [("ChatGPT", 1, 3), ("Claude", 2, 3), ("Gemini", 2, 3), ("Copilot", 3, 3), ("All four", 8, 12)]
s = S(1300, 560)
s.t(650, 50, "Participant counts that matched the EEG files (Course A1)", 26, 800, "#0f172a", "middle")
s.t(650, 82, "Dot: share correct. Bar: 95% Wilson interval. Three items per tool.", 17, 400, "#475569", "middle")
X0, X1 = 260, 1180
def X(v): return X0 + v * (X1 - X0)
for v in [0, .25, .5, .75, 1]:
    s.o.append(f'<line x1="{X(v)}" y1="115" x2="{X(v)}" y2="470" stroke="#e2e8f0" stroke-width="1.5"/>')
    s.t(X(v), 500, f"{int(v*100)}%", 15, 400, "#475569", "middle")
for i, (name, k, n) in enumerate(rows):
    y = 150 + i * 68
    lo, hi = wilson(k, n)
    col = SLT if name == "All four" else BLUE
    s.t(240, y + 6, name, 19, 700, "#0f172a", "end")
    s.o.append(f'<line x1="{X(lo)}" y1="{y}" x2="{X(hi)}" y2="{y}" stroke="{col}" stroke-width="10" stroke-linecap="round" opacity="0.25"/>')
    s.circ(X(k/n), y, 10, col)
    s.t(X(1) + 0, y - 18, "", 1)
    s.t(X(k/n) + (18 if k < n else -18), y - 16, f"{k} of {n}", 15, 700, col, "start" if k < n else "end")
s.t(650, 540, "Every interval overlaps every other: three items cannot rank four tools.", 17, 700, RED, "middle")
s.save(f"{out}/a1-scorecard")
print("ok")
