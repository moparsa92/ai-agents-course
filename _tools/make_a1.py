import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]

def box(s, x, y, w, h, title, lines, col, light, tsize=19):
    s.rect(x, y, w, h, light, col, 2, 14)
    s.t(x + w/2, y + 34, title, tsize, 700, "#0f172a", "middle")
    yy = y + 60
    for l in lines:
        s.t(x + w/2, yy, l, 15, 400, "#334155", "middle"); yy += 22

# ---------- what happens when you press send with Web search ----------
W, H = 1500, 820
s = S(W, H)
s.t(60, 66, "ChatGPT with Web search is a small agent", 36, 800, "#0f172a")
s.t(60, 100, "One question from you turned into several model steps and several searches. You only see the last step.", 18, 400, "#475569")

# column of your side
box(s, 60, 170, 250, 150, "You", ["type a question", "with Web search on"], SLT, SLT_L)
box(s, 60, 560, 250, 170, "You see", ["the answer, with", "small source pills", "you can click"], SLT, SLT_L)

# OpenAI side panel
s.rect(370, 140, 1070, 620, "#fafafa", "#cbd5e1", 1.5, 18)
s.t(395, 172, "Inside OpenAI's servers (hidden from you)", 16, 700, "#64748b")
box(s, 410, 200, 300, 170, "Context", ["system prompt from OpenAI", "your custom instructions", "memory about you", "your question"], VIO, VIO_L)
box(s, 790, 200, 290, 170, "Language model", ["decides: search first,", "and writes search", "queries"], BLUE, BLUE_L)
box(s, 1150, 200, 260, 170, "Search tool", ["runs the queries,", "opens pages", "(“Searching 6 websites”)"], TEAL, TEAL_L)
box(s, 1150, 450, 260, 170, "Page text", ["snippets from GitHub,", "OpenNeuro, NEMAR …", "back into the context"], GRN, GRN_L)
box(s, 790, 450, 290, 170, "Language model", ["enough information?", "no: search again", "yes: write the answer"], BLUE, BLUE_L)
box(s, 410, 450, 300, 170, "Answer + citations", ["each claim is linked to", "the page it came from"], RED, RED_L)

s.arrow("M312 245 H404")
s.arrow("M712 285 H784")
s.arrow("M1082 285 H1144")
s.arrow("M1280 372 V444")
s.arrow("M1148 535 H1086")
s.arrow("M935 448 V376", dash=True)
s.t(950, 418, "repeat", 15, 600, BLUE)
s.arrow("M788 535 H716")
s.arrow("M408 600 C340 640 340 645 316 645")
s.t(60, 790, "This is the agent loop from Lesson 0.1. The tool here is web search, and OpenAI wrote the loop for you.", 16, 500, "#475569")
s.save(out + "/chatgpt-web-search-loop")

# ---------- Claude: one question, many tool calls ----------
W, H = 1500, 900
s = S(W, H)
s.t(60, 66, "What Claude actually did with one question", 36, 800, "#0f172a")
s.t(60, 100, "The real run from Lesson A1.2, step by step. Three kinds of tools, two failures, and a change of plan.", 18, 400, "#475569")

def step(x, y, n, title, lines, col, light):
    box(s, x, y, 300, 150, title, lines, col, light, 18)
    s.circ(x + 6, y + 6, 18, col); s.t(x + 6, y + 12, str(n), 16, 800, "#ffffff", "middle")

# row 1
step(60, 150, 1, "Web search", ["two queries, e.g.", "“OpenNeuro EEG natural", "speech listening dataset”"], TEAL, TEAL_L)
step(420, 150, 2, "Read pages", ["openneuro.org and", "huggingface.co", "(fetch the page text)"], TEAL, TEAL_L)
step(780, 150, 3, "Change of plan", ["OpenNeuro pages need", "JavaScript, so the text is", "empty. Use GitHub instead."], BLUE, BLUE_L)
step(1140, 150, 4, "Read GitHub pages", ["two fetches", "both Failed", "(the loop keeps going)"], RED, RED_L)
# row 2
step(1140, 420, 5, "Run code", ["in Claude's sandbox:", "clone dataset trees,", "count sub- folders"], VIO, VIO_L)
step(780, 420, 6, "Search again", ["look for a third", "clean dataset,", "clone two more"], TEAL, TEAL_L)
step(420, 420, 7, "Check the numbers", ["compare its own count", "with what EEGDash", "lists (51 vs 52)"], BLUE, BLUE_L)
step(60, 420, 8, "Final answer", ["table + notes +", "citation chips +", "list of sources"], GRN, GRN_L)

s.arrow("M362 225 H414"); s.arrow("M722 225 H774"); s.arrow("M1082 225 H1134")
s.arrow("M1290 302 V414")
s.arrow("M1138 495 H1086"); s.arrow("M778 495 H726"); s.arrow("M418 495 H366")

# legend
s.rect(60, 640, 1380, 200, "#fafafa", "#cbd5e1", 1.5, 18)
s.t(90, 680, "How to read this", 20, 800, "#0f172a")
s.circ(100, 715, 9, TEAL); s.t(120, 721, "Teal: tools that touch the web (search, fetch). Each one is a tool call; the result goes back into the context.", 16, 400, "#334155")
s.circ(100, 750, 9, VIO); s.t(120, 756, "Violet: running code in a sandbox. This is what let Claude count subjects itself instead of trusting a web page.", 16, 400, "#334155")
s.circ(100, 785, 9, BLUE); s.t(120, 791, "Blue: the model thinking between tool calls. Red: a tool failed, and the model chose another route instead of stopping.", 16, 400, "#334155")
s.t(120, 826, "Every box is one turn of the agent loop from Lesson 0.1. You saw all of it as the grey list under “Reckoning 25s”.", 16, 600, "#475569")
s.save(out + "/claude-research-run")

# ---------- Gemini: a router, then a search loop ----------
W, H = 1500, 860
s = S(W, H)
s.t(60, 66, "Gemini in Auto mode: a router, then a search loop", 36, 800, "#0f172a")
s.t(60, 100, "Two decisions happen before you see an answer: which model answers, and whether to search Google first.", 18, 400, "#475569")
box(s, 60, 170, 240, 150, "You", ["type the question", "(Chat mode, model: Auto)"], SLT, SLT_L)
box(s, 370, 170, 280, 150, "Router", ["a small, fast step that", "picks the model for", "this question"], AMB, AMB_L)
# three models
for i, (nm, use) in enumerate([("4 Hydrogen", "everyday help"), ("4 Neon", "deeper analysis"), ("4 Carbon", "code & complex work")]):
    y = 140 + i*72
    s.rect(720, y, 260, 60, BLUE_L if i == 0 else "#ffffff", BLUE, 2, 12)
    s.t(740, y+26, nm, 17, 800, "#0f172a"); s.t(740, y+47, use, 14, 400, "#475569")
s.t(990, 180, "← free plan: Auto only;", 14, 600, AMB); s.t(1004, 200, "picking one needs a paid plan", 14, 400, "#475569")
s.arrow("M302 245 H364"); s.arrow("M652 245 H714")
# loop
s.rect(370, 400, 1070, 250, "#fafafa", "#cbd5e1", 1.5, 18)
s.t(1420, 432, "The search loop (our run: three Google searches)", 16, 700, "#64748b", "end")
box(s, 410, 460, 280, 160, "Model", ["writes a search query", "or decides it has enough"], BLUE, BLUE_L)
box(s, 790, 460, 280, 160, "Google Search", ["returns results and", "page snippets", "(openneuro.org and more)"], TEAL, TEAL_L)
box(s, 1140, 460, 270, 160, "Answer", ["table + dataset", "citations (DOIs)", "+ follow-up ideas"], GRN, GRN_L)
s.arrow("M692 520 H784"); s.arrow("M788 570 H696")
s.t(740, 510, "query", 14, 600, TEAL, "middle"); s.t(740, 595, "results", 14, 600, TEAL, "middle")
s.arrow("M1072 540 H1134", dash=True)
s.arrow("M850 348 C850 390 560 380 550 454")
s.t(60, 712, "What it did not do: open the dataset files or run code. Every number came from text on the web.", 18, 700, "#0f172a")
s.t(60, 744, "That made it fast (about 15 seconds) and good at facts the READMEs state, but it cannot catch a README that is wrong.", 17, 400, "#475569")
s.t(60, 776, "See all of this yourself under the answer: the three-dots menu, then Show thinking steps.", 17, 600, "#475569")
s.save(out + "/gemini-router-search")
