"""Builds spec_a3_copilot.json: marks and privacy covers for the GitHub Copilot screenshots."""
import json
def m(n, box, at): return {"n": n, "box": box, "at": at}
AV = {"blur": [1372, 10, 1416, 54]}              # profile photo
spec = {
 "cp01_tour1.jpg": [AV, m(1, [16, 80, 304, 208], "right"), m(2, [489, 281, 1257, 330], "top"), m(3, [489, 348, 1257, 450], "right"),
                    m(4, [398, 500, 718, 672], "left")],
 "cp03_env.jpg": [AV, m(1, [628, 490, 935, 668], "right")],
 "cp04_mode.jpg": [AV, m(1, [535, 450, 838, 640], "left"), m(2, [535, 655, 838, 695], "left")],
 "cp05_perms.jpg": [AV, m(1, [838, 505, 1155, 556], "right"), m(2, [838, 560, 1155, 625], "right"), m(3, [838, 630, 1155, 680], "right")],
 "cp06_models.jpg": [AV, m(1, [537, 450, 741, 566], "right")],
 "cp07_attach.jpg": [AV, m(1, [498, 450, 695, 520], "left"), m(2, [498, 535, 695, 602], "left")],
 "cp08_repo_picker.jpg": [AV, {"blur": [555, 683, 640, 740]}, m(1, [493, 580, 813, 640], "right"), m(2, [493, 655, 813, 745], "right")],
 "cp09_prompt.jpg": [AV, m(1, [490, 343, 1257, 410], "top"), m(2, [533, 420, 600, 446], "bottom"), m(3, [495, 462, 680, 494], "bottom")],
 "cp10_connecting.jpg": [AV, {"blur": [395, 143, 470, 167]}, m(1, [370, 140, 720, 170], "bottom"), m(2, [16, 296, 304, 360], "right"),
                         m(3, [1122, 70, 1278, 106], "bottom")],
 "cp11_permission.jpg": [AV, m(1, [370, 290, 1380, 320], "top"), m(2, [370, 340, 680, 364], "right"), m(3, [370, 420, 1380, 465], "top"),
                         m(4, [384, 640, 1362, 672], "top"), m(5, [384, 684, 1362, 780], "left")],
 "cp12_toolcalls.jpg": [AV, m(1, [395, 110, 960, 300], "right"), m(2, [395, 305, 720, 365], "right")],
"cp13_done.jpg": [AV, {"cover": [470, 556, 530, 578]}, m(1, [355, 150, 940, 235], "left"), m(2, [380, 250, 940, 480], "left"), m(3, [962, 125, 1426, 665], "left"),
                  m(4, [350, 605, 685, 640], "top"), m(5, [395, 702, 485, 732], "top")],
 "cp14_diff.jpg": [AV, {"cover": [470, 556, 530, 578]}, m(1, [962, 345, 1426, 382], "left"), m(2, [962, 382, 1426, 418], "left"), m(3, [1020, 125, 1170, 152], "bottom")],
 "cp15_branch_question.jpg": [AV, m(1, [355, 115, 940, 190], "left"), m(2, [368, 365, 913, 500], "left"), m(3, [368, 518, 913, 615], "left")],
 "cp16_branch_denied.jpg": [AV, {"cover": [380, 428, 590, 448]}, {"cover": [478, 556, 530, 578]}, m(1, [355, 145, 930, 180], "left"), m(2, [381, 262, 930, 405], "left"),
                           m(3, [355, 525, 930, 550], "left")],
}
out = {k: {"marks": v, "pad": [0, 0, 24, 0]} for k, v in spec.items()}
json.dump(out, open(__file__.replace(".py", ".json"), "w"), indent=1)
