"""Builds spec_a4.json: marks for the A4 browser-agent screenshots (OpenNeuro, public pages)."""
import json
def m(n, box, at): return {"n": n, "box": box, "at": at}
spec = {
 "on01_agreement.jpg": [m(1, [30, 576, 115, 610], "right"), m(2, [0, 622, 1410, 735], "top"), m(3, [1285, 663, 1360, 707], "left")],
 "on02_results.jpg": [m(1, [470, 30, 740, 62], "right"), m(2, [470, 200, 980, 545], "left"), m(3, [856, 423, 960, 464], "left")],
 "on03_details.jpg": [{"cover": [1066, 486, 1395, 530]}, m(1, [510, 195, 822, 465], "left"), m(2, [1060, 380, 1395, 480], "left"),
                      m(3, [510, 480, 822, 595], "left")],
}
out = {k: {"marks": v, "pad": [0, 0, 24, 0]} for k, v in spec.items()}
json.dump(out, open(__file__.replace(".py", ".json"), "w"), indent=1)
