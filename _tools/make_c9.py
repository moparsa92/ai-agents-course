"""Figure for Course C9: where untrusted text enters an agent, and where the defences sit."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
s = S(1600, 900)
s.t(60, 64, "Where attacks enter an agent, and where defences sit", 32, 800, "#0f172a")
s.t(60, 98, "Everything the model reads is one stream of tokens. Untrusted text can look exactly like an instruction.", 17, 400, "#475569")
# trusted inputs
s.rect(60, 150, 330, 230, GRN_L, GRN, 2, 14)
s.t(82, 188, "Trusted", 20, 800, GRN)
for j, l in enumerate(["your request", "system prompt", "tool code you wrote"]):
    s.t(82, 232 + j * 40, l, 16, 400, "#1e293b")
s.rect(60, 410, 330, 330, RED_L, RED, 2, 14)
s.t(82, 448, "Untrusted (from strangers)", 20, 800, RED)
for j, l in enumerate(["web pages (C7)", "PDFs, papers, e-mails", "dataset READMEs (C3)", "MCP tool descriptions", "  and results (C5)", "saved memories (C3.3)"]):
    s.t(82, 492 + j * 38, l, 16, 400, "#1e293b")
# model
s.rect(510, 300, 360, 220, VIO_L, VIO, 2, 14)
s.t(532, 340, "Model context", 20, 800, VIO)
for j, l in enumerate(["one sequence of tokens", "no separate channel for", "instructions vs data", "→ proposes a tool call"]):
    s.t(532, 384 + j * 32, l, 16, 400, "#1e293b")
s.arrow("M390 265 H450 V380 H502", col=GRN)
s.arrow("M390 575 H450 V450 H502", col=RED)
# guard
s.rect(980, 250, 250, 320, BLUE_L, BLUE, 2, 14)
s.t(1000, 290, "Code checks", 20, 800, BLUE)
for j, l in enumerate(["allowlists", "argument rules", "human approval", "sandbox", "rate and budget", "logs"]):
    s.t(1000, 332 + j * 36, l, 16, 400, "#1e293b")
s.arrow("M870 410 H972")
# actions
s.rect(1320, 150, 220, 590, AMB_L, AMB, 2, 14)
s.t(1340, 190, "Actions", 20, 800, AMB)
for j, l in enumerate(["read files", "run code", "fetch URLs", "submit forms", "send e-mail", "write memory", "delete"]):
    s.t(1340, 236 + j * 40, l, 16, 400, "#1e293b")
s.arrow("M1230 410 H1312")
s.rect(60, 770, 1480, 100, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(84, 808, "The lethal trifecta: private data + untrusted content + a way to send data out. Remove one leg.", 18, 800, "#0f172a")
s.t(84, 842, "Prompt rules lower how often attacks work. Code checks limit what a successful attack can do. Use both.", 16, 400, "#475569")
s.save(out + "/attack-surface")
