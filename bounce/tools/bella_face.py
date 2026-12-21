"""Bella's own detailed face set: big sparkly eyes with lashes, thin brows, blush, a small nose and pink lips.

    python bounce/tools/bella_face.py        (robert_cast.py calls it too)

Writes assets/avatars_classic/bella/faces/<expression>.png (+ default, face.png). Missing expressions fall back to
"default" in the renderer, so every shared expression name she might use is mapped here.
"""
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import masks as MK  # noqa: E402

AV = MK.AV
Z = 2048                     # drawn at 2x, saved at 1024
EX = (Z // 2 - 300, Z // 2 + 300)
EY = 960
IRIS = (64, 150, 205)
IRIS_D = (24, 70, 140)
LASH = (38, 24, 24, 255)
BROW = (150, 110, 60, 255)
LIP = (232, 92, 128, 255)
LIP_D = (180, 50, 90, 255)


def _eye(d, cx, kind):
    if kind == "closed":                       # happy closed eye: a lash curve
        d.arc([cx - 150, EY - 40, cx + 150, EY + 140], 200, 340, fill=LASH, width=30)
        return
    if kind == "heart":
        r = 95
        d.ellipse([cx - r - 70, EY - r, cx - 70 + r, EY + r], fill=(235, 40, 90, 255))
        d.ellipse([cx + 70 - r, EY - r, cx + 70 + r, EY + r], fill=(235, 40, 90, 255))
        d.polygon([(cx - 235, EY + 30), (cx + 235, EY + 30), (cx, EY + 290)], fill=(235, 40, 90, 255))
        d.ellipse([cx - 150, EY - 60, cx - 90, EY], fill=(255, 255, 255, 230))
        return
    h = {"open": 175, "wide": 205, "squint": 70}[kind]
    w = 135 if kind != "wide" else 150
    d.ellipse([cx - w, EY - h, cx + w, EY + h], fill=(255, 255, 255, 255), outline=(60, 40, 40, 255), width=10)
    ir = min(h, 120) if kind != "wide" else 95
    d.ellipse([cx - ir, EY - ir * 1.15 + 15, cx + ir, EY + ir * 1.15 + 15], fill=IRIS_D + (255,))
    d.ellipse([cx - ir + 18, EY - ir * 1.15 + 45, cx + ir - 18, EY + ir * 1.15 + 5], fill=IRIS + (255,))
    d.ellipse([cx - ir * 0.45, EY - ir * 0.5 + 15, cx + ir * 0.45, EY + ir * 0.5 + 15], fill=(15, 20, 40, 255))
    d.ellipse([cx - ir * 0.75, EY - ir * 0.95, cx - ir * 0.1, EY - ir * 0.3], fill=(255, 255, 255, 255))   # sparkles
    d.ellipse([cx + ir * 0.25, EY + ir * 0.35, cx + ir * 0.6, EY + ir * 0.7], fill=(255, 255, 255, 220))
    if kind == "squint":                       # lids half down (disgust)
        d.rectangle([cx - w - 10, EY - h - 200, cx + w + 10, EY - h * 0.2], fill=(0, 0, 0, 0))
    # upper lash line + flicks
    d.arc([cx - w - 15, EY - h - 10, cx + w + 15, EY + h + 10], 190, 350, fill=LASH, width=34)
    s = 1 if cx > Z // 2 else -1
    for k in range(3):
        x0 = cx + s * (w - 20 - k * 45)
        y0 = EY - h * (0.55 + 0.22 * k)
        d.line([(x0, y0), (x0 + s * (75 - k * 12), y0 - 60 - k * 12)], fill=LASH, width=22)


def _brows(d, kind):
    for cx in EX:
        s = 1 if cx > Z // 2 else -1
        y = EY - 290 + {"normal": 0, "up": -70, "worried": -30, "angry": 10}[kind]
        if kind == "worried":
            pts = [(cx - s * 130, y + 10), (cx + s * 130, y - 50)]
            d.line(pts, fill=BROW, width=26)
        elif kind == "angry":
            d.line([(cx - s * 130, y + 50), (cx + s * 130, y - 10)], fill=BROW, width=26)
        else:
            d.arc([cx - 150, y - 30, cx + 150, y + 120], 205, 335, fill=BROW, width=26)


def _mouth(d, kind):
    cx, y = Z // 2, 1440
    if kind == "smile":
        d.chord([cx - 150, y - 90, cx + 150, y + 90], 10, 170, fill=LIP)
        d.arc([cx - 150, y - 90, cx + 150, y + 90], 10, 170, fill=LIP_D, width=12)
        d.ellipse([cx - 40, y + 35, cx + 30, y + 60], fill=(255, 200, 215, 200))
    elif kind == "grin":
        d.chord([cx - 190, y - 110, cx + 190, y + 130], 0, 180, fill=(170, 40, 70, 255))
        d.chord([cx - 170, y - 90, cx + 170, y + 30], 0, 180, fill=(255, 255, 255, 255))
        d.arc([cx - 190, y - 110, cx + 190, y + 130], 0, 180, fill=LIP, width=26)
    elif kind == "o":
        d.ellipse([cx - 75, y - 70, cx + 75, y + 110], fill=(150, 35, 60, 255), outline=LIP, width=26)
    elif kind == "wavy":                       # yuck
        pts = [(cx - 140 + i * 20, y + 30 + (25 if (i // 2) % 2 else -25)) for i in range(15)]
        d.line(pts, fill=LIP_D, width=26, joint="curve")
    elif kind == "sad":
        d.arc([cx - 120, y + 20, cx + 120, y + 180], 200, 340, fill=LIP_D, width=24)
    else:
        d.line([(cx - 90, y + 30), (cx + 90, y + 30)], fill=LIP_D, width=22)


def face(eyes="open", mouth="smile", brows="normal", blush=1.0, tear=False):
    im = Image.new("RGBA", (Z, Z), (0, 0, 0, 0))
    bl = Image.new("RGBA", (Z, Z), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bl)
    for cx in (Z // 2 - 470, Z // 2 + 470):
        bd.ellipse([cx - 190, 1180, cx + 190, 1350], fill=(255, 110, 140, int(130 * blush)))
    im.alpha_composite(bl.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    _brows(d, brows)
    for cx in EX:
        _eye(d, cx, eyes)
    d.arc([Z // 2 - 40, 1200, Z // 2 + 40, 1280], 20, 160, fill=(200, 140, 120, 255), width=14)      # little nose
    _mouth(d, mouth)
    if tear:
        d.ellipse([EX[0] - 40, EY + 200, EX[0] + 20, EY + 300], fill=(130, 200, 255, 230))
    return im.resize((Z // 2, Z // 2), Image.LANCZOS)


SET = {
    "default": dict(), "neutral": dict(mouth="flat"), "happy": dict(), "smug": dict(eyes="squint", mouth="smile"),
    "joy": dict(eyes="closed", mouth="grin"), "grin": dict(mouth="grin"), "talk": dict(mouth="o"),
    "love": dict(eyes="heart", mouth="smile", blush=1.6), "blushing": dict(blush=1.8),
    "shock": dict(eyes="wide", mouth="o", brows="up"), "terror": dict(eyes="wide", mouth="o", brows="worried"),
    "scream": dict(eyes="wide", mouth="o", brows="up"),
    "sus": dict(eyes="squint", mouth="wavy", brows="angry"), "pain": dict(eyes="squint", mouth="wavy", brows="worried"),
    "angry": dict(eyes="squint", mouth="sad", brows="angry"), "worried": dict(mouth="sad", brows="worried"),
    "sad": dict(mouth="sad", brows="worried"), "cry": dict(mouth="sad", brows="worried", tear=True),
    "sleep": dict(eyes="closed", mouth="flat"),
}


def main():
    out = os.path.join(AV, "bella", "faces")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    for name, kw in SET.items():
        face(**kw).save(os.path.join(out, name + ".png"))
    shutil.copyfile(os.path.join(out, "default.png"), os.path.join(AV, "bella", "face.png"))
    print("bella faces:", len(SET))


if __name__ == "__main__":
    main()
