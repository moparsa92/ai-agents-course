"""Figure for Course C8: the evaluation loop."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
s = S(1600, 760)
s.t(60, 64, "An agent evaluation is an experiment", 32, 800, "#0f172a")
s.t(60, 98, "Fixed tasks with known answers, a harness that records everything, a grader, and an honest report.", 17, 400, "#475569")
cols = [("1  Task set", ["inputs + correct outcomes", "written before tuning", "dev part: use while tuning", "test part: run once, at the end"], BLUE, BLUE_L),
        ("2  Harness", ["runs the agent on each task", "same machine, tools, data", "several runs per task", "saves every trace (JSONL)"], VIO, VIO_L),
        ("3  Grader", ["code: exact, tolerance, tests", "model judge: rubric, checked", "   against people first", "human: the reference"], TEAL, TEAL_L),
        ("4  Report", ["counts, not decimals", "Wilson interval; McNemar", "cost, time, harmful actions", "every failure read by hand"], GRN, GRN_L)]
for i, (h, lines, c, cl) in enumerate(cols):
    x = 60 + i * 375
    s.rect(x, 150, 335, 300, cl, c, 2, 14)
    s.t(x + 22, 192, h, 21, 800, c)
    for j, l in enumerate(lines):
        s.t(x + 22, 240 + j * 44, l, 16, 400, "#1e293b")
    if i < 3:
        s.arrow(f"M{x+340} 300 H{x+368}")
s.arrow("M1352 455 V530 H227 V458", dash=True, col=AMB)
s.t(560, 560, "read the failures → change one thing → rerun on the dev tasks", 17, 700, AMB)
s.rect(60, 610, 1480, 120, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(84, 648, "How sure can you be? (95% Wilson intervals)", 19, 800, "#0f172a")
s.t(84, 684, "6 of 12 → 25% to 75%        60 of 100 → 50% to 69%        600 of 1000 → 57% to 63%", 17, 400, "#1e293b")
s.t(84, 712, "Two agents on the same tasks: only the tasks where they disagree count (McNemar). 4 vs 1 is not evidence; 9 vs 1 is.", 15.5, 400, "#475569")
s.save(out + "/eval-loop")
