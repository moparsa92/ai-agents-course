"""Figure for Course C2: the agent loop inside mini_agent.py, step by step."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
W, H = 1600, 980
s = S(W, H)
s.t(60, 66, "The agent loop: a model that asks, a harness that checks and acts", 32, 800, "#0f172a")
s.t(60, 100, "The grey boxes are ordinary code you write (mini_agent.py, about 200 lines). The model only ever writes text.", 17, 400, "#475569")

def box(x, y, w, h, title, lines, col, light, ts=18):
    s.rect(x, y, w, h, light, col, 2, 14)
    s.t(x + 18, y + 32, title, ts, 800, col)
    for i, l in enumerate(lines):
        s.t(x + 18, y + 58 + i * 22, l, 14.5, 400, "#1e293b")

# inputs
box(60, 140, 330, 190, "What goes in", ["system prompt: the rules", "tool schemas: name, description,", "   JSON Schema of the arguments", "messages: task + everything", "   that has happened so far"], BLUE, BLUE_L)
# model
box(470, 150, 330, 170, "1  Model call", ["reads the whole message list", "writes text and, maybe,", "one or more tool calls (JSON)", "usage: tokens in and out"], VIO, VIO_L)
s.arrow("M390 235 H460")
# decision
s.rect(880, 175, 260, 120, AMB_L, AMB, 2, 60)
s.t(1010, 225, "2  Any tool calls?", 18, 800, AMB, "middle")
s.t(1010, 252, "(stop_reason = tool_use)", 14.5, 400, "#1e293b", "middle")
s.arrow("M800 235 H870")
# final
box(1220, 160, 320, 150, "Done: final answer", ["no tool call means the model", "thinks it has finished.", "Finished is not the same", "as correct (see run 1)."], GRN, GRN_L)
s.arrow("M1140 235 H1210")
s.t(1160, 222, "no", 15, 700, GRN)
s.t(1020, 320, "yes", 15, 700, AMB)
# harness checks row
y = 395
steps = [("3  Known tool?", ["no → error text:", "\"unknown tool, the", "available tools are …\""]),
         ("4  Valid arguments?", ["missing, unknown or", "wrong-type field →", "error text, not a crash"]),
         ("5  Needs approval?", ["run_python asks a", "human first. Declined", "→ told not to retry"]),
         ("6  Run the function", ["inside try/except:", "an exception becomes", "an error result"]),
         ("7  Shape the result", ["truncate long output,", "mark partial views,", "warn on repeated calls"])]
xs = [1240, 960, 680, 400, 120]
for (title, lines), x in zip(steps, xs):
    box(x, y, 250, 150, title, lines, SLT, SLT_L, 17)
for a, b in zip(xs[:-1], xs[1:]):
    s.arrow(f"M{a} {y + 75} H{b + 260}")
s.arrow(f"M1010 295 V365 H1365 V{y-8}")
# append
box(120, 610, 640, 120, "8  Append to messages", ["the model's own reply (assistant turn), then ALL tool results", "in one user turn, each tied to its call id, with is_error set"], BLUE, BLUE_L)
s.arrow(f"M245 {y + 150} V600")
s.arrow("M120 670 H40 V235 H52", dash=True)
s.t(52, 582, "back to step 1", 15, 700, "#475569")
# guards
box(840, 610, 700, 120, "Guards around the loop", ["max_steps (12): stop instead of looping forever and paying for it", "trace file (JSONL): every call, argument, result and token count, for debugging"], RED, RED_L)
# bottom note
s.rect(60, 770, 1480, 170, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(84, 808, "Where each part lives", 19, 800, "#0f172a")
rows = [("Model (B3–B5)", "turns the message list into text; tool calls are text in a fixed format that the harness parses"),
        ("Harness (this course)", "the while-loop, the checks, the approval gate, truncation, the trace; frameworks in Track D are this, pre-written"),
        ("Tools (your code)", "plain Python functions; the docstring and type hints become the schema the model reads"),
        ("Environment", "the files, APIs and people the tools touch; the only place where real things happen")]
for i, (a, b) in enumerate(rows):
    s.t(84, 842 + i * 25, a, 15, 700, "#334155")
    s.t(330, 842 + i * 25, b, 15, 400, "#1e293b")
s.save(f"{out}/agent-loop")
