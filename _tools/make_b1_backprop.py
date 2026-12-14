import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
W, H = 1600, 860
s = S(W, H)
s.t(60, 66, "Backpropagation on one EEG epoch: values go forward, errors come back", 34, 800, "#0f172a")
s.t(60, 102, "Network 2-2-1 with sigmoid units and binary cross-entropy. Label y = 1 (speech). Blue: forward pass. Red: gradient of the loss.", 18, 400, "#475569")

def box(x, y, w, h, title, fwd, bwd, col=BLUE, light=BLUE_L, ts=20):
    s.rect(x, y, w, h, light, col, 2, 14)
    s.t(x+w/2, y+34, title, ts, 800, "#0f172a", "middle")
    s.t(x+w/2, y+66, fwd, 18, 700, BLUE, "middle")
    s.t(x+w/2, y+96, bwd, 18, 700, RED, "middle")

cols = [70, 330, 590, 880, 1140, 1380]
bw = 190; bh = 116
ys = [210, 430]
# inputs
box(cols[0], ys[0], bw, bh, "x₁ alpha", "0.8", "", SLT, SLT_L)
box(cols[0], ys[1], bw, bh, "x₂ envelope", "0.2", "", SLT, SLT_L)
# z1
box(cols[1], ys[0], bw, bh, "z₁ = 0.5x₁ − 0.4x₂ + 0.1", "0.42", "∂L/∂z₁ = −0.116", ts=16)
box(cols[1], ys[1], bw, bh, "z₂ = 0.3x₁ + 0.9x₂ − 0.2", "0.22", "∂L/∂z₂ = 0.070", ts=16)
# h
box(cols[2], ys[0], bw+40, bh, "h₁ = σ(z₁)", "0.6035", "∂L/∂h₁ = −0.486", VIO, VIO_L)
box(cols[2], ys[1], bw+40, bh, "h₂ = σ(z₂)", "0.5548", "∂L/∂h₂ = 0.283", VIO, VIO_L)
ym = (ys[0]+ys[1])/2
box(cols[3], ym, bw, bh, "z = 1.2h₁ − 0.7h₂ + 0.05", "0.3858", "∂L/∂z = −0.405", TEAL, TEAL_L, ts=16)
box(cols[4], ym, bw-20, bh, "p = σ(z)", "0.5953", "∂L/∂p = −1.680", TEAL, TEAL_L)
box(cols[5], ym, bw, bh, "L = −log p", "0.5187", "∂L/∂L = 1", RED, RED_L)
# arrows
for y in ys:
    for y2 in ys:
        s.arrow(f"M{cols[0]+bw} {y+bh/2} L{cols[1]-6} {y2+bh/2}")
    s.arrow(f"M{cols[1]+bw} {y+bh/2} H{cols[2]-6}")
    s.arrow(f"M{cols[2]+bw+40} {y+bh/2} L{cols[3]-6} {ym+bh/2}")
s.arrow(f"M{cols[3]+bw} {ym+bh/2} H{cols[4]-6}")
s.arrow(f"M{cols[4]+bw-20} {ym+bh/2} H{cols[5]-6}")
# backward arrow band
s.o.append(f'<path d="M{cols[5]+bw/2} {ys[1]+bh+70} H{cols[1]+bw/2}" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="10 7" marker-end="url(#ah)"/>')
s.t(W/2, ys[1]+bh+40, "backward pass: multiply local slopes along the path (chain rule)", 18, 700, RED, "middle")
# summary panel
y0 = 690
s.rect(60, y0, W-120, 130, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(90, y0+38, "Weight gradients come from (error arriving at a neuron) × (the input on that weight):", 18, 700, "#0f172a")
s.t(90, y0+70, "∂L/∂w(h₁→out) = −0.405 × 0.6035 = −0.244        ∂L/∂w(x₁→h₁) = −0.116 × 0.8 = −0.093        ∂L/∂w(x₂→h₂) = 0.070 × 0.2 = 0.014", 17, 500, "#334155")
s.t(90, y0+102, "Every gradient matches a numerical check to within 1e-10. One step with learning rate 0.5 raises p from 0.595 to 0.682 and lowers L from 0.519 to 0.383.", 17, 500, "#334155")
s.save(out + "/backprop")
