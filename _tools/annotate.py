"""Add numbered callouts, boxes and arrows to course screenshots.
Usage: python annotate.py <shots_dir> <out_dir> <spec.json>
spec: {"file.png": {"crop": true, "marks": [
   {"n":1, "box":[x0,y0,x1,y1], "text":"label", "at":"right|left|top|bottom"},
   {"arrow":[[x0,y0],[x1,y1]]},
   {"cover":[x0,y0,x1,y1]} ]}}
Coordinates are in the original screenshot pixels."""
import json, sys, math, os
from PIL import ImageFilter, Image, ImageDraw, ImageFont

RED = (229, 57, 53); WHITE = (255, 255, 255); INK = (33, 33, 33)
def font(sz, bold=True):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "C:/Windows/Fonts/arialbd.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def arrow(d, p0, p1, w=5):
    d.line([p0, p1], fill=RED, width=w)
    a = math.atan2(p1[1]-p0[1], p1[0]-p0[0]); L = 18
    pts = [p1, (p1[0]-L*math.cos(a-0.45), p1[1]-L*math.sin(a-0.45)), (p1[0]-L*math.cos(a+0.45), p1[1]-L*math.sin(a+0.45))]
    d.polygon(pts, fill=RED)

def badge(d, c, n, r=19):
    d.ellipse([c[0]-r, c[1]-r, c[0]+r, c[1]+r], fill=RED, outline=WHITE, width=3)
    f = font(22); t = str(n); bb = d.textbbox((0, 0), t, font=f)
    d.text((c[0]-(bb[2]-bb[0])/2-bb[0], c[1]-(bb[3]-bb[1])/2-bb[1]), t, fill=WHITE, font=f)

def label(d, xy, text, anchor_right=False):
    f = font(19); bb = d.textbbox((0, 0), text, font=f); w, h = bb[2]-bb[0], bb[3]-bb[1]
    x, y = xy
    if anchor_right: x -= w + 16
    d.rounded_rectangle([x, y-h/2-8, x+w+16, y+h/2+8], radius=8, fill=(255, 255, 255, 235), outline=RED, width=2)
    d.text((x+8-bb[0], y-h/2-bb[1]), text, fill=INK, font=f)

def run(src, dst, spec):
    os.makedirs(dst, exist_ok=True)
    for name, s in spec.items():
        im = Image.open(os.path.join(src, name)).convert("RGB")
        W, H = im.size
        ox, oy = 0, 0
        for m in s.get("marks", []):
            if "cover" in m:
                x0, y0, x1, y1 = m["cover"]; col = im.getpixel((x0-3, y0))
                ImageDraw.Draw(im).rectangle(m["cover"], fill=col)
            if "blur" in m:  # privacy: pixelate then blur, unreadable
                box = tuple(m["blur"]); reg = im.crop(box)
                w, h = reg.size
                reg = reg.resize((max(1, w//14), max(1, h//14))).resize((w, h), Image.NEAREST)
                reg = reg.filter(ImageFilter.GaussianBlur(6)); im.paste(reg, box)
        if s.get("crop", True):
            right = s.get("right", W - 12); bottom = s.get("bottom", H - 10)
            im = im.crop((10, 0, right, bottom)); ox = 10
        # margin so labels never fall off the picture
        pad = s.get("pad", [0, 0, 0, 0])  # l t r b
        if any(pad):
            big = Image.new("RGB", (im.width+pad[0]+pad[2], im.height+pad[1]+pad[3]), WHITE)
            big.paste(im, (pad[0], pad[1])); im = big; ox -= pad[0]; oy -= pad[1]
        im = im.convert("RGBA"); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        sh = lambda p: (p[0]-ox, p[1]-oy)
        for m in s.get("marks", []):
            if "box" in m:
                x0, y0, x1, y1 = m["box"]; (x0, y0), (x1, y1) = sh((x0, y0)), sh((x1, y1))
                d.rounded_rectangle([x0-4, y0-4, x1+4, y1+4], radius=6, outline=RED, width=4)
                at = m.get("at", "left")
                if at == "left":  c = (x0-28, (y0+y1)/2)
                elif at == "right": c = (x1+28, (y0+y1)/2)
                elif at == "top": c = (x0+12, y0-28)
                else: c = (x0+12, y1+28)
                if "n" in m: badge(d, c, m["n"])
                if m.get("text"):
                    if at == "left": label(d, (c[0]-26, c[1]), m["text"], anchor_right=True)
                    elif at == "right": label(d, (c[0]+26, c[1]), m["text"])
                    elif at == "top": label(d, (c[0]+26, c[1]), m["text"])
                    else: label(d, (c[0]+26, c[1]), m["text"])
            if "arrow" in m:
                p0, p1 = m["arrow"]; arrow(d, sh(p0), sh(p1))
            if "note" in m:
                p, txt = m["note"]; label(d, sh(p), txt)
        out = Image.alpha_composite(im, ov).convert("RGB")
        out.save(os.path.join(dst, name), optimize=True)
        print("ok", name, out.size)

if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])))
