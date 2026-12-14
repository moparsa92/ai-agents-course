"""Diagram for lesson A1.4: what happened inside Copilot for the research question."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
W, H = 1600, 860
s = S(W, H)
s.t(60, 66, "Copilot: one question, a router, a search loop and a two-part source list", 32, 800, "#0f172a")
s.t(60, 100, "What the Sources panel showed for our question: 7 pages cited, 25 more opened or retrieved and not cited.", 17, 400, "#475569")
def box(x, y, w, h, title, lines, col, light):
    s.rect(x, y, w, h, light, col, 2, 14)
    s.t(x + w/2, y + 34, title, 19, 800, "#0f172a", "middle")
    for i, l in enumerate(lines):
        s.t(x + w/2, y + 62 + i*22, l, 15, 400, "#334155", "middle")
box(60, 150, 250, 150, "You", ["one prompt,", "mode: Auto"], SLT, SLT_L)
box(380, 150, 280, 150, "Mode router", ["Auto decides how long", "to think: Quick Response", "or Think Deeper"], VIO, VIO_L)
box(730, 150, 300, 150, "Language model", ["plans: search OpenNeuro,", "GitHub mirrors, EEGDash,", "NEMAR"], BLUE, BLUE_L)
box(1100, 150, 440, 150, "Web search and page reading", ["32 source entries: GitHub READMEs,", "dataset_description.json, EEGDash,", "OpenNeuro pages, a Hugging Face mirror"], TEAL, TEAL_L)
s.arrow("M310 225 H370"); s.arrow("M660 225 H720"); s.arrow("M1030 210 H1090"); s.arrow("M1090 250 H1040", col=TEAL)
# filter
s.rect(730, 370, 810, 190, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(760, 408, "The model reads and filters (this is where the judgement happens)", 18, 800, "#0f172a")
rows = [("kept", "ds004408 audiobook · ds006104 speech sounds · ds008892 speech attention", GRN),
        ("dropped", "ds003020 fMRI · ds005574 ECoG · ds004703 iEEG · ds002778 Parkinson's resting state", RED),
        ("dropped", "ds007058 reading · an inner-speech dataset · a multimodal language dataset", RED)]
for i, (k, t, c) in enumerate(rows):
    s.t(760, 448 + i*34, k, 16, 800, c); s.t(850, 448 + i*34, t, 16, 400, "#1e293b")
s.arrow("M1320 300 V360", col=TEAL)
box(60, 370, 600, 190, "Sources panel (open it!)", ["Citations: the 7 pages behind the answer", "More: the 25 pages it looked at and did not cite",
    "This is the closest thing to a trace", "that Copilot shows you"], AMB, AMB_L)
s.arrow("M730 465 H670", col=AMB)
box(730, 620, 810, 170, "The answer", ["a table: 3 datasets, participants, task, link", "small grey citation pills after each claim",
    "three suggested follow-ups (they fill the box; you still press send)"], GRN, GRN_L)
s.arrow("M1135 560 V610", col=GRN)
box(60, 620, 600, 170, "Not used here (but available)", ["Sources: connectors such as GitHub, Gmail, Notion MCP",
    "Pages and Designer: documents and images", "Cowork: the agent that acts in apps and a browser (paid)"], SLT, SLT_L)
s.save(f"{out}/copilot-research-run")
