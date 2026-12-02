"""Per-avatar face sets: hero domino masks and the villain's iron mask (with glowing green eyes when he attacks).

    python bounce/tools/masks.py

Writes assets/avatars_classic/<avatar>/faces/<expression>.png (+ default.png) and replaces face.png.
The renderer uses an avatar's own faces folder before the shared faces (blender_render.face_image).
"""
import os
import shutil

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AV = os.path.join(ROOT, "assets", "avatars_classic")
FACES = os.path.join(ROOT, "assets", "generated", "faces")
S = 1024


def domino(col, trim):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for sx in (-1, 1):                                     # two lenses joined at the nose, pointy outer tips
        cx = S // 2 + sx * 190
        d.polygon([(cx + sx * 190, 330), (cx + sx * 330, 270), (cx + sx * 250, 470)], fill=trim)
        d.ellipse([cx - 245, 290, cx + 245, 660], fill=trim)
        d.polygon([(cx + sx * 175, 345), (cx + sx * 300, 295), (cx + sx * 230, 460)], fill=col)
        d.ellipse([cx - 230, 305, cx + 230, 645], fill=col)
    d.rectangle([S // 2 - 80, 400, S // 2 + 80, 500], fill=col)
    return im


def hero_faces(avatar, col, trim):
    d = os.path.join(AV, avatar)
    out = os.path.join(d, "faces")
    os.makedirs(out, exist_ok=True)
    m = domino(col, trim)
    for f in os.listdir(FACES):
        face = Image.open(os.path.join(FACES, f)).convert("RGBA").resize((S, S))
        im = m.copy()
        im.alpha_composite(face)
        im.save(os.path.join(out, f))
    orig = os.path.join(d, "face_orig.png")
    if not os.path.exists(orig):
        shutil.copyfile(os.path.join(d, "face.png"), orig)
    shutil.copyfile(os.path.join(out, "neutral.png"), os.path.join(d, "face.png"))
    shutil.copyfile(os.path.join(out, "neutral.png"), os.path.join(out, "default.png"))


def iron_mask(glow):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    plate, dark, black = (122, 128, 136, 255), (70, 74, 80, 255), (12, 12, 14, 255)
    d.rounded_rectangle([90, 150, S - 90, S - 60], 120, fill=plate)            # face plate
    d.rectangle([90, 300, S - 90, 330], fill=dark)                             # brow ridge
    d.polygon([(S // 2 - 30, 330), (S // 2 + 30, 330), (S // 2 + 45, 640), (S // 2 - 45, 640)], fill=(140, 146, 154, 255))
    d.line([(S // 2, 330), (S // 2, 640)], fill=dark, width=8)                # nose ridge
    eye = (60, 255, 90, 255) if glow else black
    for sx in (-1, 1):
        cx = S // 2 + sx * 210
        pts = [(cx - 140, 400 - sx * 25), (cx + 140, 400 + sx * 25), (cx + 130, 470 + sx * 20), (cx - 130, 470 - sx * 20)]
        d.polygon(pts, fill=eye)
    for k in range(7):                                                         # mouth grille
        x = S // 2 - 210 + k * 70
        d.rounded_rectangle([x - 14, 720, x + 14, 900], 10, fill=black)
    for x, y in ((150, 230), (S - 150, 230), (150, 880), (S - 150, 880), (160, 560), (S - 160, 560)):
        d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=dark)                 # rivets
    if glow:                                                                   # green halo around the eyes
        halo = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        for sx in (-1, 1):
            cx = S // 2 + sx * 210
            hd.ellipse([cx - 190, 340, cx + 190, 530], fill=(40, 255, 80, 150))
        halo = halo.filter(ImageFilter.GaussianBlur(40))
        im.alpha_composite(halo)
        d = ImageDraw.Draw(im)
        for sx in (-1, 1):
            cx = S // 2 + sx * 210
            pts = [(cx - 140, 400 - sx * 25), (cx + 140, 400 + sx * 25), (cx + 130, 470 + sx * 20), (cx - 130, 470 - sx * 20)]
            d.polygon(pts, fill=(150, 255, 160, 255))
    return im


def villain_faces(avatar, glow_on=("evil", "furious", "angry", "scream")):
    d = os.path.join(AV, avatar)
    out = os.path.join(d, "faces")
    os.makedirs(out, exist_ok=True)
    calm, lit = iron_mask(False), iron_mask(True)
    calm.save(os.path.join(out, "default.png"))
    for g in glow_on:
        lit.save(os.path.join(out, g + ".png"))
    orig = os.path.join(d, "face_orig.png")
    if not os.path.exists(orig):
        shutil.copyfile(os.path.join(d, "face.png"), orig)
    calm.save(os.path.join(d, "face.png"))


def spider_mask():
    """Full red mask with big white lenses and black web lines; same for every expression."""
    im = Image.new("RGBA", (S, S), (201, 22, 30, 255))
    d = ImageDraw.Draw(im)
    c = (S // 2, S // 2 - 40)
    import math
    for k in range(16):
        a = 2 * math.pi * k / 16
        d.line([c, (c[0] + math.cos(a) * S, c[1] + math.sin(a) * S)], fill=(17, 17, 17, 255), width=8)
    for r in range(90, S, 110):
        d.ellipse([c[0] - r, c[1] - r * 0.9, c[0] + r, c[1] + r * 0.9], outline=(17, 17, 17, 255), width=8)
    for sx in (-1, 1):
        cx = S // 2 + sx * 215
        pts = [(cx - sx * 150, 520), (cx - sx * 40, 300), (cx + sx * 175, 330), (cx + sx * 150, 560)]
        d.polygon(pts, fill=(17, 17, 17, 255))
        pts2 = [(cx - sx * 120, 505), (cx - sx * 30, 325), (cx + sx * 150, 350), (cx + sx * 128, 540)]
        d.polygon(pts2, fill=(245, 248, 255, 255))
    return im


def plain(avatar):
    """No mask: drop the avatar's faces folder and put its own face back."""
    d = os.path.join(AV, avatar)
    if os.path.isdir(os.path.join(d, "faces")):
        shutil.rmtree(os.path.join(d, "faces"))
    if os.path.exists(os.path.join(d, "face_orig.png")):
        shutil.copyfile(os.path.join(d, "face_orig.png"), os.path.join(d, "face.png"))


def full_mask(avatar, im):
    d = os.path.join(AV, avatar)
    out = os.path.join(d, "faces")
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(FACES):
        im.save(os.path.join(out, f))
    im.save(os.path.join(out, "default.png"))
    orig = os.path.join(d, "face_orig.png")
    if not os.path.exists(orig):
        shutil.copyfile(os.path.join(d, "face.png"), orig)
    im.save(os.path.join(d, "face.png"))


if __name__ == "__main__":
    for a in ("jax_hero", "ben_hero", "ben_tiny", "ben_giant"):
        plain(a)                         # speedster and the giant show their faces
    full_mask("mia_hero", spider_mask())
    villain_faces("gloom")
    print("faces done")
