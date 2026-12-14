import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
W, H = 1600, 1500
s = S(W, H)
s.t(60, 66, "GPT-2 small, every part with its shape and its parameters", 34, 800, "#0f172a")
s.t(60, 102, "Current LLMs use the same basic design, much larger and with refinements. All numbers here are counted from the real weights.", 18, 400, "#475569")
cx = 560          # residual stream x
bw = 520
def box(y, h, title, sub, col, light, params="", x=None, w=bw):
    x = cx - w/2 if x is None else x
    s.rect(x, y, w, h, light, col, 2, 12)
    s.t(x + 20, y + 32, title, 19, 800, "#0f172a")
    for k, line in enumerate(sub):
        s.t(x + 20, y + 58 + 22*k, line, 15, 400, "#334155")
    if params: s.t(x + w - 16, y + 32, params, 16, 700, col, "end")
# input
box(140, 70, "Token ids", ["12 integers: 464 6809 16399 284 262 1621 ... 4046"], SLT, SLT_L)
s.arrow(f"M{cx} 212 V246")
box(250, 96, "Token embedding + position embedding", ["(T, 768): one 768-number vector per token", "this is the start of the residual stream"], TEAL, TEAL_L, "39.4 M")
s.arrow(f"M{cx} 348 V392")
# block frame
by, bh = 396, 650
s.rect(cx - bw/2 - 60, by, bw + 120 + 230, bh, "#fafafa", VIO, 2.5, 18)
s.t(cx - bw/2 - 40, by + 36, "Transformer block  × 12 (identical design, separate weights)", 21, 800, VIO)
s.t(cx - bw/2 - 40, by + 62, "7.09 M parameters each, 85.1 M in total", 16, 600, "#475569")
# residual stream line
s.o.append(f'<path d="M{cx} {by+80} V{by+bh-10}" stroke="#94a3b8" stroke-width="10" stroke-linecap="round" opacity="0.5"/>')
s.t(cx + 14, by + 100, "residual stream", 15, 700, "#64748b")
bx = cx - bw/2 + 20
# attention part
y = by + 120
box(y, 66, "LayerNorm 1", ["each vector to mean 0, variance 1, then scale and shift"], SLT, "#ffffff", "1,536", x=cx+50, w=470)
y += 84
box(y, 118, "Multi-head self-attention", ["W_Q, W_K, W_V: 768 → 3 × 768 (12 heads × 64)", "causal mask, softmax, mix the values", "W_O: 768 → 768"], BLUE, BLUE_L, "2.36 M", x=cx+50, w=470)
s.arrow(f"M{cx+50+235} {y+118} V{y+150} H{cx+22}")
y += 136
s.circ(cx, y + 14, 18, BLUE); s.t(cx, y + 21, "+", 24, 800, "#fff", "middle")
s.t(cx - 30, y + 22, "add back (residual connection)", 15, 600, BLUE, "end")
y += 56
box(y, 66, "LayerNorm 2", ["normalise again"], SLT, "#ffffff", "1,536", x=cx+50, w=470)
y += 84
box(y, 118, "MLP (feed-forward network)", ["768 → 3,072 (4×), GELU activation", "3,072 → 768", "the same small network applied to each token"], AMB, AMB_L, "4.72 M", x=cx+50, w=470)
s.arrow(f"M{cx+50+235} {y+118} V{y+150} H{cx+22}")
y += 136
s.circ(cx, y + 14, 18, AMB); s.t(cx, y + 21, "+", 24, 800, "#fff", "middle")
s.t(cx - 30, y + 22, "add back", 15, 600, AMB, "end")
# arrows from stream into sublayers
for yy in [by + 153, by + 513]:
    s.arrow(f"M{cx+6} {yy} H{cx+46}")
# output
s.arrow(f"M{cx} {by+bh+2} V{by+bh+40}")
y = by + bh + 44
box(y, 66, "Final LayerNorm", ["(T, 768)"], SLT, SLT_L, "1,536")
s.arrow(f"M{cx} {y+68} V{y+104}")
y += 108
box(y, 96, "Output layer (unembedding)", ["(T, 768) × (768, 50,257) → one score (logit) per token", "re-uses the token embedding matrix (weight tying)"], TEAL, TEAL_L, "0 extra")
s.arrow(f"M{cx} {y+98} V{y+134}")
y += 138
box(y, 70, "Softmax → probability of each next token", ["after '...tracked the speech': '.' 0.21, ' and' 0.10, ',' 0.07"], RED, RED_L)
# side notes
nx = 1180
s.rect(nx, 140, 360, 220, "#ffffff", "#cbd5e1", 1.5, 12)
s.t(nx + 20, 176, "Total: 124,439,808", 20, 800, "#0f172a")
s.t(nx + 20, 206, "embeddings  39.4 M  (32%)", 16, 500, "#334155")
s.t(nx + 20, 232, "attention   28.4 M  (23%)", 16, 500, BLUE)
s.t(nx + 20, 258, "MLPs        56.7 M  (46%)", 16, 500, AMB)
s.t(nx + 20, 284, "LayerNorms   0.04 M", 16, 500, "#334155")
s.t(nx + 20, 320, "Matches Hugging Face exactly.", 15, 600, GRN)
s.save(out + "/gpt2-architecture")
