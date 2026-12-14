import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]

def box(s, x, y, w, h, title, lines, col, light, tsize=20):
    s.rect(x, y, w, h, light, col, 2, 14)
    s.t(x + w/2, y + 36, title, tsize, 700, "#0f172a", "middle")
    yy = y + 64
    for l in lines:
        s.t(x + w/2, yy, l, 15.5, 400, "#334155", "middle"); yy += 23

# ---------- 1. the agent loop ----------
W, H = 1500, 900
s = S(W, H)
s.t(60, 70, "The agent loop", 38, 800, "#0f172a")
s.t(60, 106, "An agent is a language model that runs in a loop: it decides, a tool acts, the result comes back, and it decides again.", 18, 400, "#475569")

# user
box(s, 60, 200, 260, 140, "You", ["give a goal:", "“Find 5 recent papers on", "EEG and LLMs, summarise them”"], SLT, SLT_L)
# context
box(s, 420, 170, 330, 200, "Context window", ["everything the model can see:", "system prompt (rules)", "your goal", "tool descriptions", "every earlier step and result"], VIO, VIO_L)
# model
box(s, 850, 170, 300, 200, "Language model", ["reads the whole context", "and writes ONE next step:", "either a tool call", "or a final answer"], BLUE, BLUE_L)
# decision diamond
dx, dy = 1000, 500
s.o.append(f'<path d="M{dx} {dy-70} L{dx+150} {dy} L{dx} {dy+70} L{dx-150} {dy} Z" fill="#ffffff" stroke="{AMB}" stroke-width="2"/>')
s.t(dx, dy-6, "Tool call or", 17, 700, "#0f172a", "middle")
s.t(dx, dy+18, "final answer?", 17, 700, "#0f172a", "middle")
# tool + environment
box(s, 850, 650, 300, 170, "Tool runs", ["your code, not the model:", "web search, read a file,", "run Python, call an API"], TEAL, TEAL_L)
box(s, 420, 650, 330, 170, "Observation", ["the tool's result as text,", "for example search results", "or an error message"], GRN, GRN_L)
# answer
box(s, 1240, 430, 210, 140, "Final answer", ["returned to you;", "the loop stops"], RED, RED_L, 19)

s.arrow("M322 270 H414")
s.arrow("M752 270 H844")
s.arrow(f"M{dx} 372 V{dy-74}")
s.arrow(f"M{dx+150} {dy} H1234")
s.t(dx+170, dy-12, "answer", 15, 600, RED)
s.arrow(f"M{dx} {dy+72} V644")
s.t(dx+14, dy+110, "tool call", 15, 600, TEAL)
s.arrow("M848 735 H756")
s.arrow("M585 648 V376")
s.t(600, 520, "added to the context,", 15, 600, GRN)
s.t(600, 542, "then the loop repeats", 15, 600, GRN)
s.t(60, 870, "A stop rule (a step limit, a cost limit, or a human check) keeps the loop from running forever.", 16, 500, "#475569")
s.save(out + "/agent-loop")

# ---------- 2. chatbot vs workflow vs agent ----------
W, H = 1500, 640
s = S(W, H)
s.t(60, 70, "Three ways to use a language model", 38, 800, "#0f172a")
s.t(60, 106, "The difference is who decides the next step: nobody, your code, or the model itself.", 18, 400, "#475569")
cols = [("Chat", "one question, one answer", BLUE, BLUE_L,
         ["You ask, the model answers once.", "No tools, no steps.", "", "Example: “explain ICA”"],
         "You decide everything"),
        ("Workflow", "fixed steps written in code", TEAL, TEAL_L,
         ["Your code calls the model in a", "fixed order: step 1, step 2, step 3.", "", "Example: summarise each paper,", "then merge the summaries"],
         "Your code decides the steps"),
        ("Agent", "the model chooses the steps", AMB, AMB_L,
         ["The model decides which tool to use,", "looks at the result, and decides again,", "until the goal is done.", "", "Example: “find and compare papers”"],
         "The model decides the steps")]
cw, gap = 440, 30
for i, (t, sub, col, light, lines, who) in enumerate(cols):
    x = 60 + i*(cw+gap)
    s.rect(x, 150, cw, 400, light, col, 2, 16)
    s.t(x+30, 200, t, 28, 800, "#0f172a")
    s.t(x+30, 232, sub, 17, 600, col)
    yy = 290
    for l in lines:
        s.t(x+30, yy, l, 16.5, 400, "#334155"); yy += 27
    s.rect(x+20, 480, cw-40, 48, "#ffffff", col, 1.5, 24)
    s.t(x+cw/2, 511, who, 17, 700, col, "middle")
s.arrow("M60 600 H1430")
s.t(60, 630, "more control, easier to test", 15, 600, "#475569")
s.t(1440, 630, "more freedom, harder to test", 15, 600, "#475569", "end")
s.save(out + "/chat-workflow-agent")
