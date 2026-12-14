import sys, math
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]

def node(s, x, y, r, fill, stroke, label="", size=18, col="#0f172a"):
    s.o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>')
    if label: s.t(x, y+size*0.35, label, size, 700, col, "middle")
def line(s, x0, y0, x1, y1, col="#94a3b8", w=1.6):
    s.o.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="{col}" stroke-width="{w}"/>')

# ---------- 1. one neuron, biological and artificial ----------
W, H = 1500, 900
s = S(W, H)
s.t(60, 66, "One neuron: the real one and the artificial one", 36, 800, "#0f172a")
s.t(60, 100, "The artificial neuron keeps one idea from biology: add up weighted inputs, then decide how strongly to respond.", 18, 400, "#475569")
# biological panel
s.rect(60, 140, 560, 520, SLT_L, SLT, 2, 18)
s.t(90, 180, "Biological neuron", 22, 800, "#0f172a")
cx, cy = 340, 400
for ang in [150, 185, 215, 125, 245]:
    a = math.radians(ang); x0 = cx + 210*math.cos(a); y0 = cy - 150*math.sin(a)
    s.o.append(f'<path d="M{x0:.0f} {y0:.0f} Q{(x0+cx)/2:.0f} {(y0+cy)/2-20:.0f} {cx-40} {cy}" fill="none" stroke="{TEAL}" stroke-width="5" stroke-linecap="round"/>')
node(s, cx, cy, 50, "#fde68a", AMB)
s.o.append(f'<path d="M{cx+50} {cy} H{cx+230}" stroke="{VIO}" stroke-width="7" stroke-linecap="round"/>')
s.o.append(f'<path d="M{cx+230} {cy} l30 -30 M{cx+230} {cy} l34 0 M{cx+230} {cy} l30 30" stroke="{VIO}" stroke-width="5" stroke-linecap="round" fill="none"/>')
s.t(110, 250, "dendrites", 17, 700, TEAL); s.t(110, 272, "receive input", 15, 400, "#334155")
s.t(cx, cy+90, "soma", 17, 700, AMB, "middle"); s.t(cx, cy+112, "sums the input", 15, 400, "#334155", "middle")
s.t(cx+150, cy-30, "axon", 17, 700, VIO, "middle"); s.t(cx+150, cy+40, "fires a spike", 15, 400, "#334155", "middle")
s.t(cx+150, cy+60, "if above threshold", 15, 400, "#334155", "middle")
s.t(90, 590, "synapses: some strong, some weak,", 15, 400, "#334155")
s.t(90, 612, "some excitatory, some inhibitory", 15, 400, "#334155")
# artificial panel
s.rect(680, 140, 760, 520, BLUE_L, BLUE, 2, 18)
s.t(710, 180, "Artificial neuron", 22, 800, "#0f172a")
ins = [(760, 270, "x₁"), (760, 400, "x₂"), (760, 530, "x₃")]
sx, sy = 1060, 400
ws = ["w₁", "w₂", "w₃"]
for (x, y, l), wl in zip(ins, ws):
    node(s, x, y, 34, "#ffffff", TEAL, l, 20)
    s.arrow(f"M{x+36} {y} L{sx-50} {sy + (y-sy)*0.25}")
    s.t((x+sx)/2 - 10, (y+sy)/2 - 10, wl, 19, 800, TEAL)
node(s, sx, sy, 48, "#fde68a", AMB, "Σ + b", 20)
s.arrow(f"M{sx+50} {sy} H{sx+120}")
s.rect(sx+124, sy-40, 90, 80, "#ffffff", VIO, 2.5, 12); s.t(sx+169, sy+8, "f( )", 22, 800, VIO, "middle")
s.arrow(f"M{sx+216} {sy} H{sx+262}")
s.t(sx+300, sy+8, "y", 26, 800, "#0f172a", "middle")
s.t(760, 600, "z = w₁x₁ + w₂x₂ + w₃x₃ + b", 22, 700, "#0f172a"); s.t(1150, 600, "y = f(z)", 22, 700, "#0f172a")
s.t(760, 630, "inputs · weights · sum and bias · activation · output", 15, 400, "#475569")
# mapping
s.t(60, 712, "How the parts match", 22, 800, "#0f172a")
rows = [("dendrites and synapse strength", "inputs x and weights w (a negative weight is inhibitory)"),
        ("the soma adds up the input", "the weighted sum z, plus a bias b (how easily it responds)"),
        ("firing threshold, firing rate", "the activation function f (step, sigmoid, ReLU …)"),
        ("learning by changing synapses", "training changes w and b (Lessons B1.3 and B1.4)")]
y = 748
for a, b in rows:
    s.t(80, y, a, 17, 600, SLT); s.t(520, y, "→", 17, 700, "#94a3b8"); s.t(560, y, b, 17, 500, "#0f172a"); y += 34
s.save(out + "/neuron")

# ---------- 2. a network with hidden layers ----------
W, H = 1500, 900
s = S(W, H)
s.t(60, 66, "Layers and hidden layers", 36, 800, "#0f172a")
s.t(60, 100, "A 3–4–4–2 network. Every line is one weight. Every circle after the inputs also has a bias.", 18, 400, "#475569")
layers = [3, 4, 4, 2]; xs = [220, 560, 900, 1240]
cols = [(TEAL, "#ffffff"), (AMB, "#fffbeb"), (AMB, "#fffbeb"), (VIO, "#f5f3ff")]
pos = []
for n, x in zip(layers, xs):
    top = 430 - (n-1)*95/2*1.6
    pos.append([(x, top + i*95*1.6/1.0 if False else top + i*152) for i in range(n)])
# recompute evenly
pos = []
for n, x in zip(layers, xs):
    gap = 120; top = 440 - (n-1)*gap/2
    pos.append([(x, top + i*gap) for i in range(n)])
for L in range(3):
    for (x0, y0) in pos[L]:
        for (x1, y1) in pos[L+1]:
            line(s, x0+32, y0, x1-32, y1)
labels = [["x₁", "x₂", "x₃"], ["h₁", "h₂", "h₃", "h₄"], ["h₁", "h₂", "h₃", "h₄"], ["y₁", "y₂"]]
for L, ps in enumerate(pos):
    for (x, y), lab in zip(ps, labels[L]):
        node(s, x, y, 32, cols[L][1], cols[L][0], lab, 18)
heads = [("Input layer", "3 numbers in", TEAL), ("Hidden layer 1", "4 neurons", AMB), ("Hidden layer 2", "4 neurons", AMB), ("Output layer", "2 numbers out", VIO)]
for x, (a, b, c) in zip(xs, heads):
    s.t(x, 170, a, 20, 800, c, "middle"); s.t(x, 196, b, 16, 400, "#475569", "middle")
s.rect(380, 120+90, 700, 470, "none", "#cbd5e1", 1.5, 18)
s.t(730, 704, "“hidden”: you never set these values; training decides what they represent", 16, 600, AMB, "middle")
# shapes
s.t(60, 770, "Shapes and parameters", 22, 800, "#0f172a")
s.t(60, 806, "W₁: 4×3 + b₁: 4  = 16      W₂: 4×4 + b₂: 4  = 20      W₃: 2×4 + b₃: 2  = 10      total = 46 parameters", 19, 600, "#0f172a")
s.t(60, 840, "Each layer does the same thing:  h = f(W·x + b).  An LLM is this idea repeated with billions of parameters.", 17, 400, "#475569")
s.save(out + "/layers")

# ---------- 3. XOR needs a hidden layer ----------
W, H = 1500, 760
s = S(W, H)
s.t(60, 66, "Why hidden layers matter: XOR", 36, 800, "#0f172a")
s.t(60, 100, "One neuron can only draw one straight line. XOR needs two lines, so it needs a hidden layer.", 18, 400, "#475569")
def panel(x0, title):
    s.rect(x0, 140, 420, 420, "#ffffff", "#cbd5e1", 1.5, 14); s.t(x0+210, 180, title, 19, 800, "#0f172a", "middle")
    ax = lambda u, v: (x0 + 90 + u*240, 500 - v*240)
    s.o.append(f'<line x1="{x0+60}" y1="500" x2="{x0+380}" y2="500" stroke="#94a3b8" stroke-width="1.5"/>')
    s.o.append(f'<line x1="{x0+90}" y1="530" x2="{x0+90}" y2="200" stroke="#94a3b8" stroke-width="1.5"/>')
    s.t(x0+380, 524, "x₁", 15, 600, "#475569", "end"); s.t(x0+70, 214, "x₂", 15, 600, "#475569", "end")
    for (u, v, yv) in [(0,0,0),(0,1,1),(1,0,1),(1,1,0)]:
        X, Y = ax(u, v)
        s.o.append(f'<circle cx="{X}" cy="{Y}" r="17" fill="{GRN if yv else RED}"/>')
        s.t(X, Y+6, str(yv), 16, 800, "#ffffff", "middle")
    return ax
ax = panel(60, "One neuron: no line works")
for (a, b) in [((-0.2, 0.75), (1.2, 0.95)), ((-0.1, 1.3), (1.3, -0.1)), ((0.5, -0.2), (0.75, 1.25))]:
    p, q = ax(*a), ax(*b); s.o.append(f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="#94a3b8" stroke-width="2.5" stroke-dasharray="7 6"/>')
ax = panel(540, "Two hidden neurons: two lines")
for c, (a, b) in [(BLUE, ((-0.1, 0.6), (0.6, -0.1))), (AMB, ((0.3, 1.2), (1.2, 0.3)))]:
    p, q = ax(*a), ax(*b); s.o.append(f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="{c}" stroke-width="3.5"/>')
s.t(750, 205, "blue: h₁ = OR     orange: h₂ = AND", 14, 600, "#334155", "middle")
# small net
s.rect(1020, 140, 420, 420, "#ffffff", "#cbd5e1", 1.5, 14); s.t(1230, 180, "The network", 19, 800, "#0f172a", "middle")
P = {"x1": (1090, 290), "x2": (1090, 450), "h1": (1230, 290), "h2": (1230, 450), "y": (1370, 370)}
for a, b in [("x1","h1"),("x1","h2"),("x2","h1"),("x2","h2"),("h1","y"),("h2","y")]:
    line(s, P[a][0]+28, P[a][1], P[b][0]-28, P[b][1], "#94a3b8", 2)
for k, (c, f) in {"x1": (TEAL, "#fff"), "x2": (TEAL, "#fff"), "h1": (BLUE, BLUE_L), "h2": (AMB, AMB_L), "y": (VIO, VIO_L)}.items():
    node(s, *P[k], 28, f, c, {"x1":"x₁","x2":"x₂","h1":"h₁","h2":"h₂","y":"y"}[k], 17)
s.t(1230, 250, "weights 1, 1;  b = −0.5", 13, 600, BLUE, "middle")
s.t(1230, 505, "weights 1, 1;  b = −1.5", 13, 600, AMB, "middle")
s.t(1370, 420, "+1, −1", 13, 600, VIO, "middle"); s.t(1370, 438, "b = −0.5", 13, 600, VIO, "middle")
s.t(60, 620, "Read the right panel as: y = “at least one is on” AND NOT “both are on”.", 18, 600, "#0f172a")
s.t(60, 652, "The hidden layer built two new features (OR, AND) that make the problem easy for the output neuron.", 17, 400, "#475569")
s.t(60, 684, "That is what every hidden layer does, in every network up to GPT: it re-describes the input so the next layer's job is easier.", 17, 400, "#475569")
s.save(out + "/xor")
