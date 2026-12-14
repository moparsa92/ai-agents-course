"""Figure for C2.3: six runs of the same task, one harness change at a time (numbers from the traces)."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
runs = [  # label, change, model, answers (rate, channels, words, duration, wpm), calls, tokens in
    ("Run 1", "3 general tools", "Qwen2.5-3B", ["512 ✓", "9 ✗", "1,882 ✗", "196.0 ✗", "≈600 ✗"], 10, "25,296"),
    ("Run 2", "+ partial-view and repeat warnings, count-with-code prompt", "Qwen2.5-3B", ["– ✗", "– ✗", "– ✗", "– ✗", "– ✗"], 10, "16,896"),
    ("Run 3", "+ file map in the first message", "Qwen2.5-3B", ["– ✗", "7 ✗", "7 ✗", "– ✗", "– ✗"], 3, "3,510"),
    ("Run 4", "same harness as run 3, bigger model", "Qwen3-4B", ["512 ✓", "64 ✗", "654 ✗", "177.54 ✓", "223.3 ✗"], 4, "13,082"),
    ("Run 5", "+ table_summary and textgrid_summary tools", "Qwen3-4B", ["512 ✓", "128 ✓", "581 ✓", "137.11 ✗", "248.3 ✗"], 2, "2,309"),
    ("Run 6", "+ one sentence defining speech rate", "Qwen3-4B", ["512 ✓", "128 ✓", "654 ✗", "177.54 ✓", "221.02 ✗*"], 3, "3,803"),
]
W, H = 1600, 700
s = S(W, H)
s.t(60, 62, "Six runs, one change at a time: what moved the score", 32, 800, "#0f172a")
s.t(60, 96, "Same task, same data, greedy decoding. Truth: 512 Hz · 128 channels · 581 words · 177.54 s · 196.4 words per minute", 17, 400, "#475569")
cols = [60, 160, 640, 790, 900, 1010, 1120, 1250, 1380, 1480]
heads = ["", "What changed", "Model", "Rate", "Channels", "Words", "Duration", "Speech rate", "Calls", "Tokens in"]
y0 = 140
s.rect(40, y0, 1520, 52, SLT_L, "none", 0, 10)
for c, h in zip(cols, heads):
    s.t(c + (0 if c < 700 else 0), y0 + 33, h, 15.5, 800, "#0f172a")
for i, (lab, chg, mdl, ans, calls, tok) in enumerate(runs):
    y = y0 + 60 + i * 66
    score = sum("✓" in a for a in ans)
    s.rect(40, y, 1520, 58, "#ffffff", "#e2e8f0", 1.2, 10)
    s.t(cols[0], y + 36, lab, 17, 800, "#0f172a")
    s.t(cols[1], y + 36, chg, 15, 400, "#1e293b")
    s.t(cols[2], y + 36, mdl, 15, 600, VIO if "Qwen3" in mdl else SLT)
    for j, a in enumerate(ans):
        ok = "✓" in a
        x = cols[3 + j]
        s.rect(x - 8, y + 12, 100 if j < 4 else 120, 34, GRN_L if ok else RED_L, GRN if ok else RED, 1.2, 8)
        s.t(x, y + 35, a, 15, 700, GRN if ok else RED)
    s.t(cols[8], y + 36, str(calls), 16, 600, "#1e293b")
    s.t(cols[9], y + 36, tok, 16, 600, "#1e293b")
s.t(60, y0 + 60 + 6 * 66 + 30, "* Run 6 did the arithmetic in code (no more 248.3 for 254.2), but now counted 654 words. One input sentence changed a different answer: one run is a sample of one.", 15, 400, "#475569")
s.t(60, y0 + 60 + 6 * 66 + 56, "Run 5's 137.11 s is the speaking time with pauses removed, which our own tool reported: an honest number used for the wrong question.", 15, 400, "#475569")
s.save(f"{out}/six-runs")
