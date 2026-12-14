"""Figure for Course A8: what every business agent is made of."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
s = S(1500, 820)
s.t(750, 50, "Inside a business agent: the same five parts in every product", 28, 800, "#0f172a", "middle")
s.t(750, 82, "Microsoft 365 Copilot, Salesforce Agentforce and Glean differ mainly in where their data lives", 17, 400, "#475569", "middle")
# sources
srcs = ["mail and calendar", "files and wikis", "chat", "CRM records", "tickets", "your lab's drive"]
for i, t in enumerate(srcs):
    y = 130 + i * 95
    s.rect(40, y, 230, 70, SLT_L, SLT, 1.5, 10)
    s.t(155, y + 42, t, 17, 700, "#0f172a", "middle")
    s.arrow(f"M270 {y+35} L348 {420}")
s.t(155, 720, "1. connectors", 18, 800, SLT, "middle")
# index
s.rect(350, 300, 260, 240, TEAL_L, TEAL, 2, 14)
s.t(480, 345, "2. index with", 19, 800, "#0f172a", "middle")
s.t(480, 372, "permissions", 19, 800, "#0f172a", "middle")
for j, t in enumerate(["text and embeddings", "who may see what", "people, projects, links"]):
    s.t(480, 412 + j * 30, t, 15, 400, "#475569", "middle")
s.arrow("M610 420 H688")
# model loop
s.rect(690, 250, 330, 340, BLUE_L, BLUE, 2, 14)
s.t(855, 295, "3. the agent loop", 20, 800, "#0f172a", "middle")
for j, t in enumerate(["route the request to a skill", "fetch what this user may see", "call a model, then an action", "check the answer is grounded", "repeat until it can answer"]):
    s.t(715, 345 + j * 34, t, 16, 400, "#0f172a")
s.arrow("M1020 330 H1098")
s.arrow("M1020 500 H1098")
# actions and guardrails
s.rect(1100, 250, 360, 150, AMB_L, AMB, 2, 14)
s.t(1280, 292, "4. actions", 19, 800, "#0f172a", "middle")
s.t(1280, 325, "update a record, send a mail,", 15, 400, "#475569", "middle")
s.t(1280, 350, "open a ticket, run a flow", 15, 400, "#475569", "middle")
s.t(1280, 375, "(often needs approval)", 15, 400, "#475569", "middle")
s.rect(1100, 440, 360, 150, RED_L, RED, 2, 14)
s.t(1280, 482, "5. guardrails and audit", 19, 800, "#0f172a", "middle")
s.t(1280, 515, "data not kept or trained on,", 15, 400, "#475569", "middle")
s.t(1280, 540, "grounding and toxicity checks,", 15, 400, "#475569", "middle")
s.t(1280, 565, "logs an admin can read", 15, 400, "#475569", "middle")
s.rect(350, 650, 1110, 110, VIO_L, VIO, 2, 14)
s.t(905, 695, "The permission index is the product.", 20, 800, VIO, "middle")
s.t(905, 728, "An agent can only be as careful as the permissions on the files it reads: overshared files get found.", 16, 400, "#475569", "middle")
s.save(f"{out}/business-agent-parts")
print("ok")
