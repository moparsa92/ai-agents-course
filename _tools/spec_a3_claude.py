"""Builds spec_a3_claude.json: marks and privacy covers for the Claude Code (web) screenshots."""
import json
def m(n, box, at): return {"n": n, "box": box, "at": at}
NAME = {"blur": [905, 220, 1045, 262]}           # first name in the greeting
ME = {"blur": [10, 714, 140, 744]}               # account name, bottom left
PIN = {"blur": [10, 305, 282, 405]}              # private pinned projects
RESET = {"cover": [790, 296, 1005, 318]}         # usage reset date and time
REPO_OWNER = {"blur": [705, 510, 800, 575]}      # GitHub user name next to repos
base = [ME, PIN]
spec = {
 "cc01_home.jpg": base + [NAME, RESET, m(1, [8, 50, 278, 250], "right"), m(2, [530, 285, 1186, 330], "top"),
                         m(3, [530, 340, 1186, 442], "left"), m(4, [536, 450, 720, 478], "bottom"), m(5, [722, 450, 930, 478], "bottom"),
                         m(6, [1015, 450, 1175, 478], "bottom")],
 "cc02_start.jpg": base + [NAME, RESET, m(1, [537, 530, 836, 625], "right")],
 "cc04_models.jpg": base + [m(1, [885, 170, 1173, 282], "left"), m(2, [885, 290, 1173, 316], "left"), m(3, [885, 362, 1173, 438], "left")],
 "cc05_effort.jpg": base + [m(1, [563, 355, 882, 495], "left"), m(2, [563, 505, 882, 570], "left")],
 "cc06_runs_on.jpg": base + [NAME, RESET, {"blur": [700, 510, 725, 575]}, m(1, [722, 515, 1022, 600], "right")],
}
out = {k: {"marks": v, "pad": [0, 0, 24, 0]} for k, v in spec.items()}
json.dump(out, open(__file__.replace(".py", ".json"), "w"), indent=1)
