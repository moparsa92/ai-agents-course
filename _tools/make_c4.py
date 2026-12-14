"""Figure for Course C4: four ways to organise planning and reasoning in an agent."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
s = S(1600, 1000)
s.t(60, 64, "Four ways to make an agent plan and reason", 32, 800, "#0f172a")
s.t(60, 98, "Same model, same tools. What changes is when the model thinks, and who checks its work.", 17, 400, "#475569")

def pill(x, y, w, txt, col, light):
    s.rect(x, y, w, 46, light, col, 1.8, 23)
    s.t(x + w / 2, y + 29, txt, 15, 700, col, "middle")

def panel(x, y, title, sub, col, light):
    s.rect(x, y, 720, 400, "#ffffff", "#cbd5e1", 1.5, 16)
    s.t(x + 26, y + 40, title, 21, 800, col)
    s.t(x + 26, y + 66, sub, 14.5, 400, "#475569")

# 1 ReAct
x, y = 60, 140
panel(x, y, "1  ReAct: think, act, observe, repeat", "Yao et al. 2022. The loop of Course C2; the plan lives only in the model's head.", BLUE, BLUE_L)
pill(x + 40, y + 110, 170, "thought", BLUE, BLUE_L); pill(x + 270, y + 110, 170, "tool call", AMB, AMB_L); pill(x + 500, y + 110, 170, "observation", GRN, GRN_L)
s.arrow(f"M{x+210} {y+133} H{x+262}"); s.arrow(f"M{x+440} {y+133} H{x+492}")
s.arrow(f"M{x+585} {y+156} V{y+200} H{x+125} V{y+164}", dash=True)
s.t(x + 300, y + 225, "repeat until the model answers", 14.5, 600, "#475569")
for i, l in enumerate(["+ adapts to what it finds", "− can wander, repeat, or stop early", "− no step is ever checked"]):
    s.t(x + 40, y + 280 + i * 28, l, 16, 400, "#1e293b")
# 2 Plan and execute
x, y = 820, 140
panel(x, y, "2  Plan, then execute", "Wang et al. 2023 (Plan-and-Solve). One call writes the plan; the loop follows it.", VIO, VIO_L)
pill(x + 40, y + 110, 150, "plan (no tools)", VIO, VIO_L)
for i in range(3):
    pill(x + 250 + i * 150, y + 110, 130, f"step {i+1}", AMB, AMB_L)
s.arrow(f"M{x+190} {y+133} H{x+242}"); s.arrow(f"M{x+380} {y+133} H{x+392}"); s.arrow(f"M{x+530} {y+133} H{x+542}")
for i, l in enumerate(["+ the plan is visible, so a person can review it", "+ fewer aimless steps on long tasks", "− a wrong plan is followed faithfully", "− rigid when the data surprise you (replan)"]):
    s.t(x + 40, y + 240 + i * 28, l, 16, 400, "#1e293b")
# 3 Verify
x, y = 60, 570
panel(x, y, "3  Generate, then verify", "Reflexion, self-refine, LLM critics. A second pass checks the first, ideally with tools.", TEAL, TEAL_L)
pill(x + 40, y + 110, 200, "agent answers", BLUE, BLUE_L); pill(x + 300, y + 110, 200, "checker recomputes", TEAL, TEAL_L); pill(x + 560, y + 110, 120, "final", GRN, GRN_L)
s.arrow(f"M{x+240} {y+133} H{x+292}"); s.arrow(f"M{x+500} {y+133} H{x+552}")
for i, l in enumerate(["+ catches slips if the check is independent", "  (fresh context, different method, real tools)", "− a checker that only re-reads tends to agree", "− doubles the cost"]):
    s.t(x + 40, y + 220 + i * 28, l, 16, 400, "#1e293b")
# 4 Thinking
x, y = 820, 570
panel(x, y, "4  A reasoning model thinks before each step", "o-series, Claude thinking, Gemini thinking, DeepSeek-R1, Qwen3-Thinking.", RED, RED_L)
pill(x + 40, y + 110, 230, "hidden reasoning tokens", RED, RED_L); pill(x + 330, y + 110, 150, "tool call", AMB, AMB_L); pill(x + 540, y + 110, 140, "observation", GRN, GRN_L)
s.arrow(f"M{x+270} {y+133} H{x+322}"); s.arrow(f"M{x+480} {y+133} H{x+532}")
for i, l in enumerate(["+ trained with reinforcement learning to reason", "  on checkable problems (B4, B6)", "+ effort / budget settings trade cost for depth", "− many more tokens and seconds per step"]):
    s.t(x + 40, y + 220 + i * 28, l, 16, 400, "#1e293b")
s.save(f"{out}/patterns")
