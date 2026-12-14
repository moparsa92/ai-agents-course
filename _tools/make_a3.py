"""Figure for Course A3: the loop inside a coding agent."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
s = S(1600, 1040)
s.t(60, 64, "Inside a coding agent", 32, 800, "#0f172a")
s.t(60, 98, "The same agent loop as Course C2, with four kinds of tools: search, read, edit, run. The tests are its eyes.", 17, 400, "#475569")
# inputs column
s.rect(60, 140, 360, 380, BLUE_L, BLUE, 2, 14)
s.t(84, 180, "What goes into the context", 20, 800, BLUE)
rows = [("Your task", "\"pytest fails in ..., fix it\""), ("System prompt", "written by the tool maker"),
        ("Project rules file", "AGENTS.md, CLAUDE.md, GEMINI.md,"), ("", "copilot-instructions.md"),
        ("Tool list", "search, view, edit, bash, web"), ("Results so far", "every file read, every test run")]
y = 220
for h, a in rows:
    if h: s.t(84, y, h, 16, 700, "#0f172a"); y += 24
    s.t(84, y, a, 15, 400, "#334155"); y += 30
s.arrow("M420 330 H600")
# loop ring
cx, cy = 820, 340
boxes = [("1  Search and read", "grep, find files, view", 620, 150, TEAL),
         ("2  Plan", "say what it will change", 900, 150, VIO),
         ("3  Edit", "write a patch to a file", 900, 420, AMB),
         ("4  Run", "tests, linter, script", 620, 420, GRN)]
for h, a, x, y, c in boxes:
    s.rect(x, y, 240, 110, "#ffffff", c, 2.5, 14)
    s.t(x + 20, y + 44, h, 19, 800, c)
    s.t(x + 20, y + 76, a, 15, 400, "#334155")
s.arrow("M860 205 H896"); s.arrow("M1020 260 V416"); s.arrow("M900 475 H864"); s.arrow("M740 420 V264")
s.t(760, 345, "repeat until", 16, 700, "#0f172a"); s.t(760, 368, "the tests pass", 16, 700, "#0f172a")
s.t(500, 140, "the model", 14, 700, "#64748b"); s.t(500, 158, "picks the next", 14, 400, "#64748b"); s.t(500, 176, "tool every turn", 14, 400, "#64748b")
# sandbox box
s.rect(1180, 140, 360, 380, RED_L, RED, 2, 14)
s.t(1204, 180, "Where it runs, and who says yes", 19, 800, RED)
sb = ["Your laptop (Claude Code, Codex CLI,", "Gemini CLI, Cursor): it touches your", "real files.", "",
      "A cloud sandbox (Copilot cloud agent,", "Codex cloud, Claude Code on the web):", "a fresh copy of the repo, thrown away", "after.", "",
      "Permission modes decide which tool calls", "need your Allow: ask every time, ask", "only for risky ones, or never."]
y = 216
for l in sb:
    s.t(1204, y, l, 15, 400, "#334155"); y += 24
s.arrow("M1180 330 H1144", dash=True, col=RED)
# output row
s.rect(60, 580, 700, 190, GRN_L, GRN, 2, 14)
s.t(84, 620, "5  Hand back a diff", 20, 800, GRN)
s.t(84, 656, "A branch, a pull request, or changed files on your disk,", 15.5)
s.t(84, 682, "with a summary of what it did and the test output.", 15.5)
s.t(84, 718, "The agent's summary is a claim. The diff and the test", 15.5, 700)
s.t(84, 744, "output are the evidence.", 15.5, 700)
s.arrow("M760 675 H820")
s.rect(820, 580, 720, 190, "#fff7ed", AMB, 2, 14)
s.t(844, 620, "6  You review", 20, 800, AMB)
s.t(844, 656, "Read every changed line. Ask: did it change the test", 15.5)
s.t(844, 682, "instead of the code? Is the fix right for the science,", 15.5)
s.t(844, 708, "not only for the test? Then merge, or reply with", 15.5)
s.t(844, 734, "comments and the loop starts again.", 15.5)
# bottom note
s.rect(60, 810, 1480, 170, "#f8fafc", "#cbd5e1", 1.5, 14)
s.t(84, 850, "Why tests matter so much", 20, 800, "#0f172a")
s.t(84, 886, "A language model cannot see whether code works. Running the tests turns \"looks right\" into a pass or a fail it can read.", 15.5)
s.t(84, 914, "The main coding benchmark, SWE-bench, judges every patch the same way: it runs the project's own tests.", 15.5)
s.t(84, 942, "For a lab: write one small test with a known answer (a simulated signal) before you hand code to an agent.", 15.5, 700)
s.save(out + "/coding-agent-loop")
