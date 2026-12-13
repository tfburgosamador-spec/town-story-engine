"""Characters for the "temple of powers" video: Marvel-style kid heroes, the masked kid and a stormy Thor.

    python bounce/tools/temple_cast.py

Each one starts as a copy of a bundled kid (hair, body) and is then given a suit (tools/costume.py), a head colour,
a cape and a face set (masks / painted faces). Safe to re-run: it rebuilds every folder from its base.
"""
import json
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import costume  # noqa: E402
import masks as MK  # noqa: E402

AV, FACES, S = MK.AV, MK.FACES, MK.S

# name: (base kid, keep accessories by index (None = all), head colour or None, cape, aura, hair recolour)
CAST = {
    "iron":    ("theo", [], (0.70, 0.08, 0.11), None, None, None),
    "cap":     ("skye", [0], None, None, None, None),
    "panther": ("dex", [], (0.08, 0.08, 0.10), None, None, None),
    "witch":   ("tess", [0], None, {"color": "#7A0D1E", "length": 3.2}, None, None),
    "strange": ("remy", None, None, {"color": "#B3191E", "length": 3.4}, None, None),
    "widow":   ("nora", None, None, None, None, (0.75, 0.16, 0.10)),
    "marvel":  ("lily", None, None, None, None, None),
    "masked":  ("red", [1], None, None, {"color": "#2BFF4A", "strength": 3.5, "size": 1.14, "hidden": True}, None),
    "red_hair": ("red", [1], None, None, None, None),       # the masked kid before the fire: no beanie
    "thor_iw": ("thor", [1], (0.96, 0.80, 0.66), {"color": "#B3191E", "length": 3.6},
                {"color": "#5AB8FF", "strength": 3.2, "size": 1.12, "hidden": True}, (0.55, 0.40, 0.22)),
}


def recolour(path, rgb):
    """Recolour a hair texture to rgb, keeping its light and dark strands."""
    im = np.array(Image.open(path).convert("RGBA")).astype(np.float32)
    lum = im[..., :3].mean(axis=2, keepdims=True) / 255.0
    lum = lum / max(1e-3, np.percentile(lum[im[..., 3] > 0], 70))
    im[..., :3] = np.clip(np.array(rgb) * 255 * (0.35 + 0.75 * lum), 0, 255)
    Image.fromarray(im.astype(np.uint8)).save(path)


def make_folder(name, base, keep, head, cape, aura, hair):
    src, dst = os.path.join(AV, base), os.path.join(AV, name)
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("faces", "*_orig.png"))
    if os.path.exists(os.path.join(src, "body_orig.png")):                # start from the base kid's own clothes
        shutil.copyfile(os.path.join(src, "body_orig.png"), os.path.join(dst, "body.png"))
    if os.path.exists(os.path.join(src, "face_orig.png")):
        shutil.copyfile(os.path.join(src, "face_orig.png"), os.path.join(dst, "face.png"))
    a = json.load(open(os.path.join(dst, "avatar.json")))
    a["name"] = name
    acc = a.get("accessories", [])
    if keep is not None:
        acc = [acc[i] for i in keep if i < len(acc)]
    a["accessories"] = acc
    used = {x["texture"] for x in acc}
    for f in os.listdir(dst):
        if f.startswith("acc_") and f not in used:
            os.remove(os.path.join(dst, f))
    if hair:
        for t in used:
            recolour(os.path.join(dst, t), hair)
    if head:
        a["parts"]["Head"]["color"] = list(head)
    for k, v in (("cape", cape), ("aura", aura)):
        if v:
            a[k] = v
        else:
            a.pop(k, None)
    a.pop("hood", None)
    json.dump(a, open(os.path.join(dst, "avatar.json"), "w"))


# ------------------------------------------------------------------ faces

def blank():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def iron_helmet():
    im = Image.new("RGBA", (S, S), (179, 20, 28, 255))
    d = ImageDraw.Draw(im)
    gold, dark = (224, 178, 58, 255), (122, 13, 18, 255)
    d.polygon([(170, 250), (S - 170, 250), (S - 150, 700), (S // 2 + 170, 960), (S // 2 - 170, 960), (150, 700)], fill=gold)
    d.line([(S // 2, 250), (S // 2, 330)], fill=dark, width=10)
    for sx in (-1, 1):
        cx = S // 2 + sx * 190
        d.polygon([(cx - 120, 430 - sx * 18), (cx + 120, 430 + sx * 18), (cx + 110, 480 + sx * 14), (cx - 110, 480 - sx * 14)],
                  fill=(225, 251, 255, 255))
    d.line([(S // 2 - 150, 800), (S // 2 + 150, 800)], fill=dark, width=12)
    for x in (S // 2 - 150, S // 2 + 150):
        d.line([(x, 800), (x + (40 if x > S // 2 else -40), 900)], fill=dark, width=10)
    return im


def panther_mask():
    im = Image.new("RGBA", (S, S), (20, 20, 24, 255))
    d = ImageDraw.Draw(im)
    silver = (201, 206, 214, 255)
    for sx in (-1, 1):
        cx = S // 2 + sx * 200
        d.polygon([(cx - sx * 130, 470), (cx + sx * 150, 380), (cx + sx * 140, 450), (cx - sx * 110, 520)], fill=(240, 244, 250, 255))
        d.line([(cx + sx * 160, 360), (cx + sx * 40, 220)], fill=silver, width=10)
    d.line([(S // 2, 140), (S // 2, 380)], fill=silver, width=10)
    d.line([(S // 2 - 160, 860), (S // 2, 940), (S // 2 + 160, 860)], fill=silver, width=10)
    return im


def overlay_faces(avatar, top=None, under=None, only=None):
    """Every shared expression with a drawing on top (beard, tiara...) or under it (a mask)."""
    out = os.path.join(AV, avatar, "faces")
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(FACES):
        if only and f[:-4] not in only:
            continue
        face = Image.open(os.path.join(FACES, f)).convert("RGBA").resize((S, S))
        im = under.copy() if under is not None else blank()
        im.alpha_composite(face)
        if top is not None:
            im.alpha_composite(top)
        im.save(os.path.join(out, f))
    shutil.copyfile(os.path.join(out, "neutral.png"), os.path.join(out, "default.png"))
    shutil.copyfile(os.path.join(out, "default.png"), os.path.join(AV, avatar, "face.png"))


def tiara():
    im = blank()
    d = ImageDraw.Draw(im)
    red = (190, 20, 40, 255)
    d.polygon([(S // 2 - 330, 230), (S // 2, 150), (S // 2 + 330, 230), (S // 2 + 330, 270), (S // 2, 200), (S // 2 - 330, 270)], fill=red)
    d.polygon([(S // 2 - 60, 200), (S // 2, 40), (S // 2 + 60, 200)], fill=red)
    return im


def goatee():
    im = blank()
    d = ImageDraw.Draw(im)
    c = (60, 45, 40, 255)
    d.polygon([(S // 2 - 230, 690), (S // 2 - 120, 650), (S // 2, 670), (S // 2 + 120, 650), (S // 2 + 230, 690),
               (S // 2 + 130, 700), (S // 2, 690), (S // 2 - 130, 700)], fill=c)                 # moustache
    d.polygon([(S // 2 - 90, 900), (S // 2 + 90, 900), (S // 2 + 50, 1010), (S // 2 - 50, 1010)], fill=c)
    for x in (S // 2 - 330, S // 2 + 330):
        d.rectangle([x - 40, 120, x + 40, 260], fill=(200, 200, 205, 255))              # grey temples
    return im


def beard(col=(140, 96, 52, 255)):
    im = blank()
    d = ImageDraw.Draw(im)
    d.polygon([(110, 470), (230, 640), (S // 2 - 200, 820), (S // 2, 840), (S // 2 + 200, 820), (S - 230, 640),
               (S - 110, 470), (S - 90, 760), (S // 2 + 250, 1010), (S // 2 - 250, 1010), (90, 760)], fill=col)
    d.polygon([(S // 2 - 220, 690), (S // 2, 650), (S // 2 + 220, 690), (S // 2 + 200, 730), (S // 2, 700),
               (S // 2 - 200, 730)], fill=col)                                                # moustache
    return im


def thor_faces():
    """Short-haired thunder god: beard, a scar over one eye, and glowing blue eyes when the lightning comes."""
    av = "thor_iw"
    out = os.path.join(AV, av, "faces")
    os.makedirs(out, exist_ok=True)
    angry = Image.open(os.path.join(AV, "thor", "faces", "angry.png")).convert("RGBA").resize((S, S))
    b = beard()
    for f in os.listdir(FACES):
        face = Image.open(os.path.join(FACES, f)).convert("RGBA").resize((S, S))
        im = blank()
        im.alpha_composite(face)
        im.alpha_composite(b)
        im.save(os.path.join(out, f))
    for name in ("angry", "furious"):
        im = blank()
        im.alpha_composite(angry)
        im.alpha_composite(b)
        im.save(os.path.join(out, name + ".png"))
    glow = blank()                                                                       # "power": eyes lit blue
    d = ImageDraw.Draw(glow)
    halo = blank()
    hd = ImageDraw.Draw(halo)
    for sx in (-1, 1):
        cx = S // 2 + sx * 190
        hd.ellipse([cx - 170, 360, cx + 170, 560], fill=(90, 190, 255, 200))
    glow.alpha_composite(halo.filter(ImageFilter.GaussianBlur(45)))
    d = ImageDraw.Draw(glow)
    d.line([(150, 260), (430, 380)], fill=(20, 20, 20, 255), width=52)
    d.line([(S - 150, 260), (S - 430, 380)], fill=(20, 20, 20, 255), width=52)
    for sx in (-1, 1):
        cx = S // 2 + sx * 190
        d.polygon([(cx - 110, 430 - sx * 20), (cx + 110, 430 + sx * 20), (cx + 100, 500), (cx - 100, 500)], fill=(225, 245, 255, 255))
    d.rounded_rectangle([S // 2 - 170, 860, S // 2 + 170, 940], 20, fill=(255, 255, 255, 255), outline=(20, 20, 20, 255), width=20)
    glow.alpha_composite(b)
    for name in ("power", "scream", "evil"):
        glow.save(os.path.join(out, name + ".png"))
    shutil.copyfile(os.path.join(out, "angry.png"), os.path.join(out, "default.png"))
    shutil.copyfile(os.path.join(out, "default.png"), os.path.join(AV, av, "face.png"))


def main():
    for name, spec in CAST.items():
        make_folder(name, *spec)
        if name in costume.COSTUMES:
            costume.paint_avatar(name)
    MK.full_mask("iron", iron_helmet())
    MK.full_mask("panther", panther_mask())
    overlay_faces("cap", under=MK.domino((30, 58, 138, 255), (233, 236, 242, 255)))
    overlay_faces("witch", top=tiara())
    overlay_faces("strange", top=goatee())
    overlay_faces("widow")
    overlay_faces("marvel")
    MK.villain_faces("masked")                     # the iron mask stuck to his face: eyes go green when he snaps
    thor_faces()
    print("cast ready:", ", ".join(CAST))


if __name__ == "__main__":
    main()
