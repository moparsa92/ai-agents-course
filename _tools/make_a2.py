"""Figure for Course A2: what happens inside a deep research run."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
s = S(1600, 1000)
s.t(60, 64, "Inside a deep research run", 32, 800, "#0f172a")
s.t(60, 98, "Plan, search in parallel, read, write, attach citations. Minutes of work and many times the tokens of a chat answer.", 17, 400, "#475569")
# 1 question + plan
s.rect(60, 140, 300, 170, BLUE_L, BLUE, 2, 14)
s.t(84, 180, "1  Your question", 20, 800, BLUE)
s.t(84, 214, "The model rewrites it as", 15.5)
s.t(84, 240, "a research plan. ChatGPT shows", 15.5)
s.t(84, 266, "the plan and lets you edit it", 15.5)
s.t(84, 292, "before it starts.", 15.5)
s.arrow("M360 225 H420")
# 2 lead agent
s.rect(420, 140, 340, 170, VIO_L, VIO, 2, 14)
s.t(444, 180, "2  Lead agent (orchestrator)", 20, 800, VIO)
s.t(444, 214, "splits the plan into sub-questions,", 15.5)
s.t(444, 240, "keeps the plan in memory, decides", 15.5)
s.t(444, 266, "when there is enough evidence", 15.5)
s.t(444, 292, "to stop", 15.5)
# 3 workers
for i, (h, a) in enumerate([("Worker A", "latency papers"), ("Worker B", "open datasets"), ("Worker C", "reviews and critiques")]):
    x = 820 + i * 250
    s.rect(x, 140, 225, 170, TEAL_L, TEAL, 2, 14)
    s.t(x + 20, 180, "3  " + h, 19, 800, TEAL)
    s.t(x + 20, 214, a, 15.5)
    s.t(x + 20, 248, "search → open page", 15, 400, "#334155")
    s.t(x + 20, 272, "→ read → search again", 15, 400, "#334155")
    s.t(x + 20, 296, "(its own context)", 15, 400, "#64748b")
s.arrow("M760 200 H816")
s.arrow("M1040 330 V370 H590 V318", col=AMB)
s.t(1060, 356, "findings come back, compressed", 15, 700, AMB)
# tools row
s.rect(60, 400, 1480, 150, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(84, 440, "Tools the workers call, over and over", 20, 800, "#0f172a")
tools = [("web search", "a query in, ten links out"), ("open / fetch page", "HTML or PDF turned into text"),
         ("code (Python)", "to read a CSV or redo a sum"), ("your files, Drive, mail", "only if you turned them on")]
for i, (h, a) in enumerate(tools):
    x = 84 + i * 362
    s.t(x, 482, h, 17, 700, SLT)
    s.t(x, 510, a, 15, 400, "#334155")
# 4 write + 5 cite
s.rect(60, 590, 560, 170, GRN_L, GRN, 2, 14)
s.t(84, 630, "4  Write the report", 20, 800, GRN)
s.t(84, 664, "The lead agent merges the findings into", 15.5)
s.t(84, 690, "sections and tables. This is where facts", 15.5)
s.t(84, 716, "from two papers can get mixed together.", 15.5)
s.arrow("M620 675 H680")
s.rect(680, 590, 420, 170, GRN_L, GRN, 2, 14)
s.t(704, 630, "5  Attach citations", 20, 800, GRN)
s.t(704, 664, "Each sentence is matched to a", 15.5)
s.t(704, 690, "page it read. A link proves the page", 15.5)
s.t(704, 716, "exists, not that it says the sentence.", 15.5)
s.arrow("M1100 675 H1160")
s.rect(1160, 590, 380, 170, RED_L, RED, 2, 14)
s.t(1184, 630, "6  You check it", 20, 800, RED)
s.t(1184, 664, "Open every source behind a", 15.5)
s.t(1184, 690, "number you will use. Recompute", 15.5)
s.t(1184, 716, "anything you can from the data.", 15.5)
# bottom facts
s.rect(60, 800, 1480, 160, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(84, 840, "What the companies have published about their systems", 19, 800, "#0f172a")
s.t(84, 876, "Anthropic: a lead agent with parallel subagents and a separate citation step. About 15 times the tokens of a chat; token use alone", 15)
s.t(84, 902, "explained 80% of the score differences on their browsing test.   OpenAI: a reasoning model trained end to end with reinforcement", 15)
s.t(84, 928, "learning on browsing and Python tasks; runs take 5 to 30 minutes.   Google: an asynchronous agent with a plan you can review, also sold as an API.", 15)
s.save(out + "/deep-research-inside")
