"""Figure for lesson B6.1: what LoRA adds to one weight matrix, using the real shapes of Qwen2.5-0.5B."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
W, H = 1600, 830
s = S(W, H)
s.t(60, 66, "LoRA: freeze the big matrix, learn a thin correction beside it", 32, 800, "#0f172a")
s.t(60, 100, "Shapes are from Qwen2.5-0.5B (hidden size 896), the q_proj matrix in one layer, rank r = 16.", 17, 400, "#475569")
# input
s.rect(60, 330, 150, 110, SLT_L, SLT, 2, 12)
s.t(135, 375, "input x", 20, 700, SLT, "middle"); s.t(135, 405, "896 numbers", 15, 400, "#475569", "middle")
# frozen W
s.rect(330, 150, 420, 300, BLUE_L, BLUE, 2, 14)
s.t(540, 200, "W  (frozen)", 24, 800, BLUE, "middle")
s.t(540, 240, "896 × 896 = 802,816 weights", 17, 600, "#1e293b", "middle")
s.t(540, 275, "learned in pre-training", 16, 400, "#475569", "middle")
s.t(540, 300, "never changed by LoRA", 16, 400, "#475569", "middle")
s.t(540, 420, "requires_grad = False", 15, 600, BLUE, "middle")
# A and B
s.rect(330, 520, 180, 230, AMB_L, AMB, 2, 12)
s.t(420, 565, "A", 26, 800, AMB, "middle"); s.t(420, 600, "16 × 896", 16, 600, "#1e293b", "middle")
s.t(420, 628, "14,336", 15, 400, "#475569", "middle"); s.t(420, 660, "squeeze", 15, 600, AMB, "middle")
s.t(420, 684, "896 → 16", 15, 400, "#475569", "middle"); s.t(420, 715, "random start", 14, 400, "#475569", "middle")
s.rect(570, 520, 180, 230, AMB_L, AMB, 2, 12)
s.t(660, 565, "B", 26, 800, AMB, "middle"); s.t(660, 600, "896 × 16", 16, 600, "#1e293b", "middle")
s.t(660, 628, "14,336", 15, 400, "#475569", "middle"); s.t(660, 660, "expand", 15, 600, AMB, "middle")
s.t(660, 684, "16 → 896", 15, 400, "#475569", "middle"); s.t(660, 715, "starts at zero", 14, 400, "#475569", "middle")
s.arrow("M510 635 H560", col=AMB)
s.t(540, 790, "trained: 28,672 numbers = 3.6% of W", 17, 700, AMB, "middle")
# arrows from x
s.arrow("M210 370 H320")
s.arrow("M210 400 H260 V635 H320")
# sum
s.circ(880, 385, 34, "#ffffff")
s.o.append('<circle cx="880" cy="385" r="34" fill="none" stroke="#0f172a" stroke-width="2"/>')
s.t(880, 397, "+", 34, 700, "#0f172a", "middle")
s.arrow("M750 300 H800 V370 H840")
s.arrow("M750 635 H800 V400 H840", col=AMB)
s.t(812, 530, "× α / r", 16, 700, AMB)
s.t(812, 552, "= 32/16 = 2", 14, 400, "#475569")
# output
s.arrow("M914 385 H1000")
s.rect(1010, 330, 520, 110, GRN_L, GRN, 2, 12)
s.t(1030, 372, "output = W x + (α/r) · B A x", 22, 800, GRN)
s.t(1030, 408, "at step 0, B = 0, so the model is exactly the original", 15, 400, "#475569")
# right column notes
s.rect(1010, 490, 520, 300, "#ffffff", "#cbd5e1", 1.5, 12)
s.t(1030, 530, "Across the whole model", 20, 800, "#0f172a")
lines = ["7 matrices per layer: q, k, v, o, gate, up, down",
         "× 24 layers = 168 LoRA pairs",
         "8,798,208 trainable of 502,830,976 (1.75%)",
         "adapter file: about 35 MB in float32",
         "the 2 GB base model stays untouched on disk",
         "after training you can merge: W' = W + 2·BA"]
for i, l in enumerate(lines):
    s.t(1030, 572 + i * 34, "• " + l, 16, 400, "#1e293b")
s.save(f"{out}/lora")
