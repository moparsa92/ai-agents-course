import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]

W, H = 1500, 980
s = S(W, H)
s.t(60, 66, "Five levels of AI agents in science", 36, 800, "#0f172a")
s.t(60, 100, "Each level hands one more step of the scientific loop to the agent. Real systems from the lesson are placed where they sit today.", 18, 400, "#475569")
levels = [
 (1, "Reader", "finds and summarises papers and datasets", "ChatGPT, Claude and Gemini search; Deep Research; Elicit", TEAL, TEAL_L),
 (2, "Analyst", "runs code on your data and reports what it found", "Claude and ChatGPT code execution; Biomni", BLUE, BLUE_L),
 (3, "Hypothesis generator", "proposes, criticises and ranks new ideas", "Google AI co-scientist; BrainGPT (predicts results)", VIO, VIO_L),
 (4, "Lab operator", "plans an experiment and runs the robots", "Coscientist (Opentrons, Emerald Cloud Lab); ChemCrow", AMB, AMB_L),
 (5, "End-to-end researcher", "idea → experiment → analysis → paper", "Robin (FutureHouse); The AI Scientist v2 (Sakana)", RED, RED_L),
]
y0 = 150
for i, (n, name, what, ex, c, l) in enumerate(levels):
    x = 60 + i*40; y = y0 + i*140; w = 1380 - i*40
    s.rect(x, y, w, 118, l, c, 2, 14)
    s.circ(x+44, y+59, 26, c); s.t(x+44, y+68, str(n), 24, 800, "#ffffff", "middle")
    s.t(x+90, y+44, name, 22, 800, "#0f172a"); s.t(x+90, y+74, what, 17, 500, "#334155")
    s.t(x+90, y+100, "Examples: " + ex, 15, 400, "#475569")
s.arrow("M1460 170 V860", col="#94a3b8")
s.t(1446, 880, "more autonomy,", 14, 600, "#64748b", "end"); s.t(1446, 900, "more risk", 14, 600, "#64748b", "end")
s.t(60, 900, "Levels 1 and 2 are on your laptop today. Levels 3 to 5 exist as research systems, and each was checked by human scientists.", 17, 600, "#0f172a")
s.t(60, 930, "The higher the level, the more important it becomes to verify every step yourself (Lesson A7.2 shows how).", 17, 400, "#475569")
s.save(out + "/five-levels")

# ---------- A7.6: the scheduled monitor ----------
s = S(1500, 560)
s.t(750, 50, "A monitor: code finds what is new, a model explains only what passed", 28, 800, "#0f172a", "middle")
s.t(750, 82, "Numbers are from the first real run of monitor.py on OpenNeuro and OpenAlex", 17, 400, "#475569", "middle")
steps = [("Schedule", "cron, Task Scheduler,\nGitHub Actions, n8n", SLT, SLT_L),
         ("List sources", "2,578 datasets\n10 newest papers", BLUE, BLUE_L),
         ("Compare with state", "40 datasets not\nseen before", BLUE, BLUE_L),
         ("Code filters", "21 with EEG/MEG/iEEG\n4 passed keywords", AMB, AMB_L),
         ("Model step", "two sentences and a\nscore, per item", VIO, VIO_L),
         ("Digest + log", "digest.md for you,\nlog.jsonl for checks", TEAL, TEAL_L)]
for i, (a, b, col, fill) in enumerate(steps):
    x = 40 + i * 240
    s.rect(x, 140, 215, 150, fill, col, 2, 14)
    s.t(x + 107, 190, a, 19, 800, "#0f172a", "middle")
    for k, line in enumerate(b.split("\n")):
        s.t(x + 107, 225 + k * 24, line, 15, 400, "#334155", "middle")
    if i < 5:
        s.arrow(f"M{x+215} 215 H{x+238}")
s.arrow("M1350 290 V340 H147 V292", dash=True)
s.t(750, 330, "state.json is saved, so next week only new items are reported", 15, 600, "#475569", "middle")
s.rect(40, 380, 1420, 140, "#fff", RED, 1.5, 14)
s.t(70, 418, "What went wrong in run 1, and the fix in version 2", 19, 800, RED)
s.t(70, 455, "•  The keyword filter passed 4 irrelevant datasets and missed a French story-listening MEG dataset whose README held only references.", 15, 400, "#334155")
s.t(70, 485, "   Fix: every EEG/MEG/iEEG dataset goes to the model, which scores it.   •  Sorting a broad search by date returned statistics papers. Fix: filter on title and abstract.", 15, 400, "#334155")
s.save(out + "/monitor-pipeline")

# ---------- A7.2: two designs ----------
s = S(1500, 640)
s.t(750, 50, "Same task, same small model, two designs", 28, 800, "#0f172a", "middle")
s.t(750, 82, "Qwen3-4B on 4 CPU cores, one EEG recording from OpenNeuro ds004408", 17, 400, "#475569", "middle")
for i, (title, sub, col, fill, rows) in enumerate([
    ("Design 1: the agent writes code", "tools: list_files, read_text, run_python", RED, RED_L,
     ["11 model steps, 8 scripts, all crashed", "guessed a .fif file, then read the .eeg without .vhdr",
      "invented raw.events and mne.io.read_events", "53,205 tokens in, 7,640 out, about 56 min",
      "stopped by me: no report at all"]),
    ("Design 2: the agent calls tested tools", "recording_info, amplitude_summary, spectrum_peaks, ...", GRN, GRN_L,
     ["4 model steps, 7 tool calls, no crash", "every measured number right",
      "but: 2.5 dB called 'significant' line noise", "frontal eye channels called 'electrode issues'",
      "6,795 tokens in, 941 out, 17 min"])]):
    x = 60 + i * 710
    s.rect(x, 120, 670, 470, fill, col, 2, 16)
    s.t(x + 335, 165, title, 22, 800, "#0f172a", "middle")
    s.t(x + 335, 195, sub, 15, 500, "#475569", "middle")
    for j, r in enumerate(rows):
        s.rect(x + 30, 225 + j * 70, 610, 52, "#fff", col, 1.5, 10)
        s.t(x + 335, 257 + j * 70, r, 16, 600, "#0f172a", "middle")
s.save(out + "/two-designs")

# ---------- A7.3: extraction pipeline ----------
s = S(1500, 600)
s.t(750, 50, "Extracting data from 40 abstracts: what each safeguard caught", 28, 800, "#0f172a", "middle")
s.t(750, 82, "Qwen3-4B, two briefs, scored against labels a person wrote first", 17, 400, "#475569", "middle")
steps = [("40 abstracts", "OpenAlex, speech\ntracking with EEG", SLT, SLT_L),
         ("Brief A and brief B", "same schema,\ndifferent wording", BLUE, BLUE_L),
         ("Code checks", "quotes must be in the\nabstract; N in its quote", AMB, AMB_L),
         ("A vs B", "disagreements and\nfailed checks", VIO, VIO_L),
         ("A person reads", "13 of 40 papers\nin the queue", TEAL, TEAL_L)]
for i, (a, b, col, fill) in enumerate(steps):
    x = 50 + i * 285
    s.rect(x, 130, 255, 150, fill, col, 2, 14)
    s.t(x + 127, 180, a, 19, 800, "#0f172a", "middle")
    for k, line in enumerate(b.split("\n")):
        s.t(x + 127, 215 + k * 24, line, 15, 400, "#334155", "middle")
    if i < 4:
        s.arrow(f"M{x+255} 205 H{x+283}")
s.rect(50, 320, 1395, 230, "#fff", RED, 1.5, 14)
s.t(80, 360, "The result that matters", 20, 800, RED)
rows = ["Sample size: 39 of 40 right. The miss counted 12 trial types as 12 participants.",
        "Study type: 30 of 40 right (brief A). Seven method papers were called empirical EEG studies.",
        "Direction of the model: 25 of 40 right. Eight 'other' papers were called forward models.",
        "17 papers were wrong in both runs, in the same way, and passed every check. Agreement between two runs",
        "of the same model is not independent confirmation: their errors are correlated."]
for k, r in enumerate(rows):
    s.t(80, 400 + k * 30, ("•  " if k < 4 else "    ") + r, 16, 400, "#334155")
s.save(out + "/extraction-pipeline")

# ---------- A7.7: the hypothesis team ----------
s = S(1500, 620)
s.t(750, 50, "A team of agents ranks hypotheses, and the judge only reads the order", 28, 800, "#0f172a", "middle")
s.t(750, 82, "Generator, critic and judge are the same 4B model with different briefs", 17, 400, "#475569", "middle")
steps = [("Generator", "4 hypotheses with\nmechanism and test", BLUE, BLUE_L),
         ("Critic", "weakness, alternative,\ntestability 1-5", VIO, VIO_L),
         ("Judge, both orders", "6 pairs x 2 orders\n= 12 verdicts", AMB, AMB_L),
         ("Elo ranking", "only pairs with the\nsame winner both ways", TEAL, TEAL_L),
         ("Literature check", "OpenAlex count for a\nquery per hypothesis", SLT, SLT_L)]
for i, (a, b, col, fill) in enumerate(steps):
    x = 50 + i * 285
    s.rect(x, 130, 255, 150, fill, col, 2, 14)
    s.t(x + 127, 180, a, 19, 800, "#0f172a", "middle")
    for k, line in enumerate(b.split("\n")):
        s.t(x + 127, 215 + k * 24, line, 15, 400, "#334155", "middle")
    if i < 4:
        s.arrow(f"M{x+255} 205 H{x+283}")
s.rect(50, 320, 1395, 250, "#fff", RED, 1.5, 14)
s.t(80, 360, "What happened", 20, 800, RED)
rows = ["The judge answered 'A' in 11 of 12 verdicts: it picked whichever hypothesis came first.",
        "Only 1 of 6 pairs had the same winner both ways, so the Elo ranking is nearly flat (984 to 1016) and means nothing.",
        "Swapping the order is what exposed it. Without the swap the ranking would look decisive: H1 first, 3 wins of 3.",
        "The hypotheses themselves contain errors a specialist sees at once (a '10-15 Hz theta' band, TMS aimed at interneurons),",
        "and one runs against the main account in the literature (age-related LOSS of inhibition, not an increase)."]
for k, r in enumerate(rows):
    s.t(80, 400 + k * 32, "•  " + r, 16, 400, "#334155")
s.save(out + "/hypothesis-team")
