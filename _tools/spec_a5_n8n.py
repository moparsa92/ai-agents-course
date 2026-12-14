"""Builds spec_a5_n8n.json: marks for the A5 n8n screenshots (local n8n 3, test login).
Boxes are written in the 2000-px display scale and multiplied by 1.44 to the 2880-px originals."""
import json
S = 1.44
def m(n, box, at): return {"n": n, "box": [round(v * S) for v in box], "at": at}
spec = {
 "20_run_done.png": [m(1, [215, 510, 305, 600], "top"), m(2, [700, 535, 762, 556], "top"), m(3, [965, 512, 1160, 600], "top"),
                     m(4, [895, 700, 1175, 800], "bottom"), m(5, [1645, 512, 1840, 600], "top"), m(6, [957, 1127, 1100, 1177], "right")],
 "19_running.png": [m(1, [895, 702, 972, 778], "right"), m(2, [1038, 1127, 1087, 1177], "right")],
 "11_extractor.png": [m(1, [732, 297, 1270, 367], "left"), m(2, [732, 390, 790, 452], "right"), m(3, [776, 730, 1270, 915], "left"),
                      m(4, [776, 968, 1270, 1006], "left"), m(5, [730, 1150, 1275, 1215], "top")],
 "12_model.png": [m(1, [732, 192, 1242, 233], "right"), m(2, [732, 287, 1270, 328], "right"), m(3, [776, 423, 1270, 462], "right")],
 "21_checker_out.png": [m(1, [60, 168, 552, 440], "bottom"), m(2, [579, 203, 1422, 243], "bottom"), m(3, [579, 395, 1422, 890], "bottom"),
                        m(4, [1462, 195, 1962, 1210], "left")],
 "22_writer_out.png": [m(1, [55, 165, 700, 700], "bottom"), m(2, [732, 297, 1270, 460], "bottom"), m(3, [776, 768, 1270, 953], "bottom"),
                       m(4, [1310, 195, 1948, 353], "bottom")],
 "17_node_search.png": [m(1, [1475, 275, 1990, 362], "left"), m(2, [1475, 385, 1990, 447], "left"), m(3, [1470, 620, 1990, 707], "left")],
}
out = {k: {"marks": v, "pad": [0, 0, 24, 0]} for k, v in spec.items()}
json.dump(out, open(__file__.replace(".py", ".json"), "w"), indent=1)
