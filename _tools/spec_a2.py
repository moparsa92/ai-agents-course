"""Builds spec_a2.json: numbered marks and privacy covers for the Course A2 screenshots."""
import json
def m(n, box, at): return {"n": n, "box": box, "at": at}
def blur(b): return {"blur": b}
def cover(b): return {"cover": b}
NAME_GPT = blur([10, 755, 250, 795]); NAME_GEM = blur([10, 700, 280, 738])
spec = {
 "o01_plus.jpg": [NAME_GPT, m(1, [508, 387, 542, 420], "left"), m(2, [510, 626, 790, 656], "right"),
                  m(3, [510, 554, 830, 584], "right"), m(4, [1100, 390, 1172, 416], "top")],
 "o04_plan.jpg": [NAME_GPT, m(1, [512, 262, 1062, 575], "left"), m(2, [516, 592, 566, 627], "bottom"),
                  m(3, [895, 592, 962, 627], "bottom"), m(4, [972, 592, 1058, 627], "right")],
 "o06_progress.jpg": [NAME_GPT, m(1, [516, 314, 1000, 354], "left"), m(2, [516, 640, 1020, 652], "bottom"),
                      m(3, [1032, 635, 1058, 660], "right"), m(4, [987, 263, 1058, 297], "top")],
 "o07_done.jpg": [NAME_GPT, m(1, [498, 166, 840, 186], "top"), m(2, [1192, 208, 1220, 236], "bottom"),
                  m(3, [1228, 208, 1256, 236], "right"), m(4, [546, 375, 1222, 460], "left")],
 "o09_notes.jpg": [NAME_GPT, cover([515, 75, 615, 98]), m(1, [843, 472, 1362, 566], "left"), m(2, [843, 576, 1190, 596], "left")],
 "g02_more_tools.jpg": [NAME_GEM, m(1, [790, 524, 1010, 552], "right"), m(2, [790, 488, 1010, 516], "right"),
                        m(3, [790, 598, 1010, 638], "right")],
 "g04_sources.jpg": [NAME_GEM, m(1, [586, 397, 735, 431], "top"), m(2, [540, 495, 760, 725], "left"), m(3, [848, 446, 1146, 480], "right")],
 "g06_capacity.jpg": [NAME_GEM, m(1, [503, 264, 1180, 312], "top"), m(2, [562, 318, 592, 346], "bottom")],
 "g07_plan.jpg": [blur([6, 752, 52, 798]), cover([76, 520, 510, 623]), m(1, [140, 120, 460, 420], "right"), m(2, [250, 447, 312, 477], "bottom"),
                  m(3, [331, 447, 451, 477], "right")],
 "g08_report.jpg": [blur([6, 752, 52, 798]), cover([76, 520, 510, 623]), cover([176, 325, 470, 345]), m(1, [583, 40, 850, 70], "bottom"),
                    m(2, [1040, 40, 1140, 70], "bottom"), m(3, [1160, 40, 1309, 70], "bottom"), m(4, [614, 200, 1290, 392], "left")],
 "g09_table.jpg": [blur([6, 752, 52, 798]), cover([76, 520, 510, 623]), m(1, [614, 240, 1300, 420], "left"), m(2, [614, 715, 790, 760], "left")],
 "p01_home_signin.jpg": [m(1, [582, 364, 782, 398], "bottom"), m(2, [1010, 366, 1078, 396], "top"), m(3, [1110, 266, 1410, 734], "left")],
 "p02_plus.jpg": [m(1, [540, 590, 828, 620], "left"), m(2, [540, 626, 828, 654], "left"), m(3, [540, 662, 828, 690], "left")],
 "p05_answer.jpg": [m(1, [312, 300, 400, 320], "right"), m(2, [312, 338, 1010, 438], "right"), m(3, [1090, 72, 1410, 116], "bottom")],
 "p06_sources.jpg": [m(1, [1090, 120, 1410, 420], "left"), m(2, [440, 14, 500, 42], "bottom")],
 "c01_plus.jpg": [blur([8, 340, 285, 745]), blur([537, 530, 1180, 715]), m(1, [552, 638, 840, 666], "right"), m(2, [538, 405, 566, 433], "left")],
 "c04_sources_counting.jpg": [blur([8, 315, 285, 745]), blur([493, 476, 875, 500]), m(1, [490, 354, 1225, 434], "top"),
                              m(2, [1206, 676, 1232, 700], "right")],
}
out = {k: {"marks": v, "pad": [0, 0, 24, 0]} for k, v in spec.items()}
json.dump(out, open(__file__.replace(".py", ".json"), "w"), indent=1)
