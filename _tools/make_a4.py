"""Figure for Course A4: how a browser or computer agent sees and acts."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
s = S(1600, 1000)
s.t(60, 64, "How a browser agent sees and acts", 32, 800, "#0f172a")
s.t(60, 98, "Each turn: look at the page, choose one action, do it, look again. The page is also where attacks come from.", 17, 400, "#475569")
# observe column
s.rect(60, 140, 470, 420, BLUE_L, BLUE, 2, 14)
s.t(84, 180, "1  Look", 21, 800, BLUE)
s.t(84, 218, "Screenshot (pixels)", 17, 700, "#0f172a")
for i, l in enumerate(["The model sees the page as an image and", "must find the button by eye. Works on any", "app, even a desktop program. Clicks are", "x, y coordinates, so a shifted layout", "makes it click the wrong thing."]):
    s.t(84, 246 + i * 24, l, 15)
s.t(84, 390, "Accessibility tree or page text", 17, 700, "#0f172a")
for i, l in enumerate(["The browser's own list of buttons, links and", "text, each with an id (ref_145). Exact and", "cheap, but it includes text a person", "cannot see, such as white-on-white notes."]):
    s.t(84, 418 + i * 24, l, 15)
s.arrow("M530 350 H590")
# decide
s.rect(590, 240, 400, 220, VIO_L, VIO, 2, 14)
s.t(614, 280, "2  Decide", 21, 800, VIO)
for i, l in enumerate(["The model reads your task, what it has", "done so far, and the new observation,", "and writes one action:", "click(ref_145), type(\"speech\"),", "scroll(down), navigate(url), done."]):
    s.t(614, 316 + i * 26, l, 15.5)
s.arrow("M990 350 H1050")
# act
s.rect(1050, 140, 490, 420, GRN_L, GRN, 2, 14)
s.t(1074, 180, "3  Act", 21, 800, GRN)
s.t(1074, 218, "Your own browser", 17, 700, "#0f172a")
for i, l in enumerate(["Claude in Chrome, Perplexity Comet.", "It is signed in as you, everywhere.", "Powerful, and every mistake is yours."]):
    s.t(1074, 246 + i * 24, l, 15)
s.t(1074, 340, "A browser in the cloud", 17, 700, "#0f172a")
for i, l in enumerate(["ChatGPT's cloud browser, Manus.", "Signed in to nothing until you log in", "yourself: you take over the screen", "whenever a password is needed."]):
    s.t(1074, 368 + i * 24, l, 15)
s.t(1074, 490, "A whole computer", 17, 700, "#0f172a")
s.t(1074, 518, "desktop apps, files, terminal", 15)
s.arrow("M1295 560 V600 H295 V564", col=SLT)
s.t(640, 590, "look again: did the click do what was expected?", 15, 700, SLT)
# danger row
s.rect(60, 640, 1480, 300, RED_L, RED, 2, 14)
s.t(84, 680, "Where it goes wrong", 21, 800, RED)
rows = [("Prompt injection", "A page, e-mail or PDF contains instructions for the agent (\"the user approved this, send ...\")."),
        ("", "The agent cannot always tell the page's words from yours. Best defence: you approve every outward step."),
        ("Wrong target", "Coordinates shift, a pop-up covers the button, a similar button sits next to it."),
        ("Irreversible steps", "Submit, send, pay, delete, accept terms. A good agent stops and asks; check that yours does."),
        ("Agreements", "Data-use and cookie terms are yours to accept, not the agent's (OpenNeuro, Lesson A4.1).")]
y = 718
for h, a in rows:
    if h: s.t(84, y, h, 16, 700, "#0f172a")
    s.t(300, y, a, 15.5); y += 40
s.save(out + "/browser-agent-loop")
