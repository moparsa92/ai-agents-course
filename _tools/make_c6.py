"""Figure for Course C6: single agent vs orchestrator with sub-agents, and what each one's context holds."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
s = S(1600, 900)
s.t(60, 64, "One agent, or an orchestrator with sub-agents", 32, 800, "#0f172a")
s.t(60, 98, "Same model, same tools. The difference is what each context window has to hold.", 17, 400, "#475569")
# left: single
s.rect(60, 140, 700, 560, "#ffffff", "#cbd5e1", 1.5, 16)
s.t(86, 182, "Single agent", 22, 800, BLUE)
s.rect(90, 210, 640, 330, BLUE_L, BLUE, 2, 12)
s.t(110, 242, "one context, growing every step", 16, 700, BLUE)
items = ["task: 5 datasets", "ds004408: file list, participants.tsv, eeg.json", "ds004279: file list, participants.tsv, eeg.json",
         "ds006033: file list, participants.tsv, eeg.json", "ds008809: file list, participants.tsv, eeg.json",
         "ds008895: file list, participants.tsv, eeg.json", "… every result stays until the end"]
for i, t in enumerate(items):
    s.rect(110, 258 + i * 38, 600, 30, "#ffffff", "#bfdbfe", 1, 6)
    s.t(124, 279 + i * 38, t, 14.5, 400, "#1e293b")
for i, l in enumerate(["+ simplest; one trace to read", "− the prompt grows with every dataset", "− later datasets are read through a crowded context"]):
    s.t(90, 590 + i * 30, l, 16, 400, "#1e293b")
# right: multi
s.rect(840, 140, 700, 560, "#ffffff", "#cbd5e1", 1.5, 16)
s.t(866, 182, "Orchestrator + sub-agents", 22, 800, VIO)
s.rect(1010, 205, 360, 80, VIO_L, VIO, 2, 12)
s.t(1030, 236, "orchestrator", 16, 700, VIO)
s.t(1030, 262, "sees only 5 RESULT lines", 14.5, 400, "#1e293b")
for i in range(5):
    x = 866 + i * 132
    s.rect(x, 360, 118, 170, TEAL_L, TEAL, 2, 10)
    s.t(x + 12, 386, f"worker {i+1}", 14.5, 700, TEAL)
    for j, l in enumerate(["fresh context", "1 dataset", "file list", "tsv, json", "→ 1 line"]):
        s.t(x + 12, 410 + j * 22, l, 13, 400, "#1e293b")
    s.arrow(f"M{1190} 285 V320 H{x+59} V352", col="#94a3b8")
s.t(1200, 312, "delegate(dataset)", 14, 600, "#475569")
for i, l in enumerate(["+ each context stays small", "+ workers can run in parallel; narrow permissions", "− more calls; system prompt and tools re-read by each"]):
    s.t(866, 590 + i * 30, l, 16, 400, "#1e293b")
s.rect(60, 730, 1480, 130, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(84, 768, "The rule of thumb", 19, 800, "#0f172a")
s.t(84, 800, "Split when the work divides into independent parts that each need a lot of reading. Keep one agent when steps depend on each other.", 15.5, 400, "#1e293b")
s.t(84, 828, "Either way: write a precise brief, fix the return format, and give every agent a step and token budget.", 15.5, 400, "#1e293b")
s.save(f"{out}/patterns")
