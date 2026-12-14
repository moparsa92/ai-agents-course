"""Figure for Course C7: the browser-agent loop, three ways to show a page, and the guard rails in code."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
s = S(1600, 980)
s.t(60, 64, "How a browser agent sees a page and acts on it", 32, 800, "#0f172a")
s.t(60, 98, "The C2 loop with browser tools. The new question is what the model is shown after each action.", 17, 400, "#475569")
# loop boxes
boxes = [(80, 150, "Language model", "reads the request + the latest page view", "writes a tool call: click(\"Next page\")", VIO, VIO_L),
         (80, 330, "Your code (the harness)", "checks the call, applies the guard rails,", "asks approval for submit_form", BLUE, BLUE_L),
         (80, 510, "Playwright → DevTools protocol", "get_by_role(\"link\", name=...).click()", "fill, check, goto, aria_snapshot()", TEAL, TEAL_L),
         (80, 690, "Browser (fresh profile, no logins)", "loads the page, runs its scripts,", "builds the DOM and the accessibility tree", SLT, SLT_L)]
for x, y, h, a, b, c, cl in boxes:
    s.rect(x, y, 640, 130, cl, c, 2, 14)
    s.t(x + 24, y + 40, h, 20, 800, c)
    s.t(x + 24, y + 74, a, 15.5, 400, "#1e293b")
    s.t(x + 24, y + 102, b, 15.5, 400, "#1e293b")
for y in (280, 460, 640):
    s.arrow(f"M300 {y} V{y+46}")
s.arrow("M720 755 H790 V215 H728", col=AMB)
s.t(800, 470, "page view", 16, 700, AMB)
s.t(800, 492, "goes back", 16, 700, AMB)
s.t(800, 514, "as the tool", 16, 700, AMB)
s.t(800, 536, "result", 16, 700, AMB)
# right: three views
s.rect(930, 150, 610, 670, "#ffffff", "#cbd5e1", 1.5, 16)
s.t(956, 190, "Three ways to show the page", 21, 800, "#0f172a")
views = [("HTML", "everything, but tens of thousands of", "tokens on a real site; mostly layout", RED, RED_L),
         ("Accessibility tree (this course)", "- link \"ds003626: Inner Speech\"", "- textbox \"Your name\"   - button \"Submit\"", GRN, GRN_L),
         ("Screenshot (computer use)", "an image; the model answers with", "pixel coordinates; works on any app", BLUE, BLUE_L)]
for i, (h, a, b, c, cl) in enumerate(views):
    y = 215 + i * 150
    s.rect(956, y, 558, 130, cl, c, 2, 12)
    s.t(978, y + 36, h, 18, 800, c)
    s.t(978, y + 70, a, 15, 400, "#1e293b")
    s.t(978, y + 98, b, 15, 400, "#1e293b")
s.t(956, 700, "Hidden text a person cannot see (white, 1 px)", 15.5, 700, RED)
s.t(956, 726, "is plain text in the HTML and the accessibility tree,", 15.5, 400, "#1e293b")
s.t(956, 752, "so the model reads it. That is indirect prompt injection.", 15.5, 400, "#1e293b")
# guard rails
s.rect(60, 850, 1480, 105, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(84, 888, "Guard rails in code, not in the prompt", 19, 800, "#0f172a")
s.t(84, 922, "allowlist of sites  ·  links and submit buttons are different tools  ·  submit needs approval  ·  the approval rule reads the filled form  ·  no logins", 15.5, 400, "#1e293b")
s.save(out + "/browser-loop")
