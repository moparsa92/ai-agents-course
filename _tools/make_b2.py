import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]

# ---------- tokenization pipeline ----------
W, H = 1600, 900
s = S(W, H)
s.t(60, 66, "From text to vectors: what happens before the first Transformer layer", 34, 800, "#0f172a")
s.t(60, 102, "Real output of the o200k_base tokenizer (GPT-4o family). Each piece becomes an integer id, and each id selects one row of the embedding matrix.", 18, 400, "#475569")
# step 1 text
s.rect(60, 140, W-120, 70, SLT_L, SLT, 2, 12)
s.t(84, 184, "1  Text", 20, 800, SLT)
s.t(240, 184, "The EEG tracked the speech envelope during listening.", 22, 500, "#0f172a")
pieces = ['The', ' EEG', ' tracked', ' the', ' speech', ' envelope', ' during', ' listening', '.']
ids = [976, 148212, 59530, 290, 18926, 55992, 3354, 20192, 13]
s.arrow("M800 214 V250")
s.t(84, 290, "2  Tokens", 20, 800, BLUE)
s.t(84, 400, "3  Token ids", 20, 800, VIO)
x = 240
bx = []
for p, i in zip(pieces, ids):
    w = max(70, 15 * len(p) + 26)
    s.rect(x, 258, w, 52, BLUE_L, BLUE, 2, 10)
    s.t(x + w/2, 292, p.replace(" ", "␣"), 19, 700, "#0f172a", "middle")
    s.arrow(f"M{x+w/2} 314 V360")
    s.rect(x, 368, w, 48, VIO_L, VIO, 2, 10)
    s.t(x + w/2, 399, str(i), 18, 700, VIO, "middle")
    bx.append((x, w, i)); x += w + 12
s.t(240, 446, "␣ marks a space. Most words carry their leading space, so ' the' and 'The' are different tokens.", 16, 400, "#475569")
# step 4 embedding matrix
s.t(84, 520, "4  Embedding", 20, 800, TEAL)
s.t(84, 544, "lookup", 20, 800, TEAL)
mx, my, mw, mh = 300, 490, 560, 330
s.rect(mx, my, mw, mh, TEAL_L, TEAL, 2, 10)
rows = [("0", "!"), ("13", "."), ("290", " the"), ("976", "The"), ("…", ""), ("18926", " speech"), ("…", ""), ("148212", " EEG"), ("…", ""), ("200018", "last id")]
for k, (r, lab) in enumerate(rows):
    yy = my + 18 + k * 30
    s.t(mx + 16, yy + 16, r, 15, 700, TEAL)
    s.t(mx + 90, yy + 16, lab, 15, 500, "#334155")
    if r != "…":
        for c in range(12):
            shade = ["#99f6e4", "#5eead4", "#ccfbf1", "#2dd4bf"][(c * 7 + k * 3) % 4]
            s.rect(mx + 200 + c * 28, yy + 2, 24, 20, shade, "none", 0, 3)
        s.t(mx + 200 + 12 * 28 + 6, yy + 16, "…", 15, 700, "#334155")
s.t(mx, my + mh + 30, "200,019 rows (one per token) × d columns (d = 768 in GPT-2, 4,096 in Llama 3 8B)", 16, 500, "#334155")
# step 5 output
s.arrow(f"M{mx+mw+10} {my+mh/2} H{mx+mw+90}")
ox = mx + mw + 100
s.rect(ox, my + 40, 560, 250, "#ffffff", "#cbd5e1", 1.5, 12)
s.t(ox + 24, my + 80, "5  A matrix of shape (9 tokens × d)", 20, 800, "#0f172a")
s.t(ox + 24, my + 116, "This is all the Transformer ever sees.", 17, 500, "#334155")
s.t(ox + 24, my + 146, "No letters, no words: 9 vectors of numbers.", 17, 500, "#334155")
s.t(ox + 24, my + 186, "A position signal is added (GPT-2) or applied", 17, 500, "#334155")
s.t(ox + 24, my + 212, "inside attention (RoPE, in Llama and most", 17, 500, "#334155")
s.t(ox + 24, my + 238, "current models), so word order is not lost.", 17, 500, "#334155")
s.save(out + "/tokens-to-vectors")
