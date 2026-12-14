"""Builds spec_a2_notebook.json: marks and privacy covers for the NotebookLM (Gemini Notebook) screenshots."""
import json
def m(n, box, at): return {"n": n, "box": box, "at": at}
AV = {"blur": [1356, 10, 1400, 54]}              # profile photo
DATE = {"cover": [411, 238, 590, 260]}           # notebook creation date
TODAY = {"cover": [590, 56, 820, 80]}            # chat time stamp
spec = {
 "n01_home.jpg": [AV, m(1, [22, 125, 182, 160], "bottom"), m(2, [22, 170, 350, 262], "right"),
                  m(3, [1063, 108, 1395, 380], "left"), m(4, [395, 702, 1020, 764], "top")],
 "n02_add.jpg": [AV, m(1, [378, 264, 1037, 358], "top"), m(2, [440, 380, 975, 466], "left"), m(3, [378, 488, 1037, 628], "bottom")],
 "n03_websites.jpg": [AV, m(1, [396, 227, 1018, 422], "right"), m(2, [404, 462, 800, 600], "right"), m(3, [909, 617, 996, 657], "right")],
 "n04_justamoment.jpg": [AV, DATE, m(1, [30, 415, 340, 484], "right"), m(2, [890, 720, 960, 746], "top")],
 "n05_bot_page.jpg": [AV, DATE, m(1, [22, 220, 340, 700], "right")],
 "n06_remove.jpg": [AV, DATE, m(1, [282, 452, 430, 525], "right")],
 "n07_three_sources.jpg": [AV, DATE, m(1, [30, 305, 340, 410], "right"), m(2, [411, 305, 1000, 640], "left")],
 "n08_answer.jpg": [AV, TODAY, m(1, [425, 298, 532, 322], "right"), m(2, [416, 490, 1000, 700], "left"),
                    m(3, [909, 573, 930, 594], "right"), m(4, [890, 720, 960, 746], "top")],
 "n09_citation.jpg": [AV, TODAY, m(1, [922, 170, 1310, 540], "left"), m(2, [22, 460, 330, 770], "right"), m(3, [1205, 508, 1290, 532], "bottom")],
 "n10_mindmap_dialog.jpg": [AV, m(1, [295, 388, 1119, 516], "top"), m(2, [285, 565, 580, 600], "top"), m(3, [870, 562, 1127, 608], "top")],
 "n12_mindmap_expanded.jpg": [AV, {"cover": [520, 176, 680, 198]}, m(1, [1090, 410, 1340, 532], "bottom"), m(2, [892, 165, 1082, 193], "bottom"),
                              m(3, [1222, 128, 1372, 160], "bottom")],
 "n13_audio_options.jpg": [AV, m(1, [288, 177, 1114, 338], "top"), m(2, [571, 390, 670, 426], "bottom"), m(3, [288, 478, 1114, 670], "left"),
                           m(4, [1006, 694, 1134, 740], "top")],
 "n14_audio_generating.jpg": [AV, TODAY, m(1, [1063, 395, 1393, 452], "left")],
}
out = {k: {"marks": v, "pad": [0, 0, 24, 0]} for k, v in spec.items()}
json.dump(out, open(__file__.replace(".py", ".json"), "w"), indent=1)
