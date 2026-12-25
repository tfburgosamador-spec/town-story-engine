"""Paint a costume straight onto an R6 avatar's body.png atlas, by 3D position on each body part.

    python bounce/tools/costume.py <avatar>            (avatar = folder in assets/avatars_classic)

Costumes live in COSTUMES below: a function (part, x, y, z, nx, ny, nz) -> colour array, per pixel.
Part space is Roblox local: x right, y up, -z is the FRONT. Torso: x -1..1, y -1..1; arms/legs: x -0.5..0.5, y -1..1.
The original atlas is kept as body_orig.png the first time, and every run paints from it.
"""
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AV = os.path.join(ROOT, "assets", "avatars_classic")


def part_maps(av, W, H):
    """Per atlas pixel: part index (-1 = none), local position (3) and face normal (3)."""
    pid = np.full((H, W), -1, np.int16)
    pos = np.zeros((H, W, 3), np.float32)
    nrm = np.zeros((H, W, 3), np.float32)
    names = []
    for pname, p in av["parts"].items():
        if p["texture"] != "body.png":
            continue
        k = len(names)
        names.append(pname)
        V = np.array(p["verts"], np.float32)
        UV = np.array(p["uvs"], np.float32) * [W, H]
        for f in p["faces"]:
            for i in range(1, len(f) - 1):
                tri = [f[0], f[i], f[i + 1]]
                a, b, c = UV[tri]
                n = np.cross(V[tri[1]] - V[tri[0]], V[tri[2]] - V[tri[0]])
                n = n / (np.linalg.norm(n) + 1e-9)
                x0, x1 = int(max(0, np.floor(min(a[0], b[0], c[0])))), int(min(W - 1, np.ceil(max(a[0], b[0], c[0]))))
                y0, y1 = int(max(0, np.floor(min(a[1], b[1], c[1])))), int(min(H - 1, np.ceil(max(a[1], b[1], c[1]))))
                if x1 < x0 or y1 < y0:
                    continue
                xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(d) < 1e-9:
                    continue
                l1 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / d
                l2 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / d
                l3 = 1 - l1 - l2
                m = (l1 >= -0.02) & (l2 >= -0.02) & (l3 >= -0.02)
                if not m.any():
                    continue
                P = l1[..., None] * V[tri[0]] + l2[..., None] * V[tri[1]] + l3[..., None] * V[tri[2]]
                sl = (slice(y0, y1 + 1), slice(x0, x1 + 1))
                pid[sl][m] = k
                pos[sl][m] = P[m]
                nrm[sl][m] = n
    return names, pid, pos, nrm


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def bolt(x, y):
    """Lightning bolt shape on a unit square around (0, 0) (x right, y up)."""
    up = (y > 0) & (y < 0.85) & (x > -0.05 - 0.45 * y) & (x < 0.35 - 0.45 * y)
    dn = (y <= 0.05) & (y > -0.85) & (x > -0.35 - 0.45 * y) & (x < 0.05 - 0.45 * y)
    return up | dn


def star(x, y, r=0.85):
    """Five-point star: straight edges between tips (radius r) and valleys (0.4 r)."""
    a = np.mod(np.arctan2(x, y), 2 * np.pi / 5) - np.pi / 5          # angle from the nearest valley... tip at +-pi/5
    t = np.abs(a) / (np.pi / 5)                                         # 0 at the valley, 1 at the tip
    ri, ro = 0.4 * r, r
    # edge from valley point (ri at angle 0) to tip point (ro at angle pi/5), in polar: line through two points
    vx, vy = ri, 0.0
    tx, ty = ro * np.cos(np.pi / 5), ro * np.sin(np.pi / 5)
    th = np.abs(a)
    nx_, ny_ = ty - vy, -(tx - vx)
    c = nx_ * vx + ny_ * vy
    lim = c / (nx_ * np.cos(th) + ny_ * np.sin(th))
    return np.hypot(x, y) < np.abs(lim)


def suit(base, dark, trim, emblem=None, emblem_col=None, boots=None, gloves=None, belt=None, skin_arms=None):
    """A sleek hero suit: base colour, darker side panels, trim piping, chest emblem, belt, boots, gloves."""
    B, D, T = hexc(base), hexc(dark), hexc(trim)

    def paint(part, x, y, z, nx, ny, nz, out):
        front, back = nz < -0.7, nz > 0.7
        side = np.abs(nx) > 0.7
        col = np.where(side[..., None], D, B)
        out[:] = col
        shade = 1.0 - 0.10 * np.clip(np.abs(x) - 0.5, 0, 1) * (part == "Torso")        # soft muscle shading
        out *= shade[..., None] if np.ndim(shade) else shade
        if part == "Torso":
            # V-shaped trim lines from shoulders to the belt, on front and back
            v = np.abs(np.abs(x) - (0.85 - 0.45 * (1 - y) / 2)) < 0.06
            out[(front | back) & v & (y > -0.6)] = T
            if emblem is not None:
                ex, ey = x / 0.42, (y - 0.25) / 0.42
                ring = (np.hypot(ex, ey) < 1.0) & (np.hypot(ex, ey) > 0.82)
                out[front & ring] = T
                out[front & (np.hypot(ex, ey) <= 0.82)] = D
                out[front & emblem(ex / 0.8, ey / 0.8)] = hexc(emblem_col)
            if belt:
                b = (y < -0.62) & (y > -0.86)
                out[b] = hexc(belt)
                out[front & b & (np.abs(x) < 0.2)] = T                                    # buckle
        if part in ("Left Arm", "Right Arm"):
            if skin_arms is not None:
                out[:] = hexc(skin_arms)
                out[y > 0.55] = B                                                       # torn sleeves
            out[(np.abs(nx) > 0.7) & (np.abs(y + 0.0) < 0.9) & (np.abs(z) < 0.07)] = T  # stripe down the sleeve
            if gloves:
                out[y < -0.45] = hexc(gloves)
                out[(y < -0.45) & (y > -0.53)] = T
        if part in ("Left Leg", "Right Leg"):
            out[(np.abs(nx) > 0.7) & (np.abs(z) < 0.07)] = T                            # stripe down the leg
            if boots:
                out[y < -0.2] = hexc(boots)
                out[(y < -0.2) & (y > -0.28)] = T
                out[(ny < -0.7)] = hexc(boots) * 0.5                                    # soles
        return out
    return paint


def doom_paint(part, x, y, z, nx, ny, nz, out):
    """Iron armour arms and legs, green tunic with a gold belt, rivets and plates."""
    metal, metal_d, green, green_d, gold = hexc("#8E949C"), hexc("#5A6068"), hexc("#1F6B2E"), hexc("#134520"), hexc("#C9A23A")
    front = nz < -0.7
    out[:] = metal
    plate = (np.mod(y + 1.0, 0.5) < 0.05)                                                # armour plate seams
    out[plate] = metal_d
    rivet = (np.hypot(np.mod(x + 1.0, 0.5) - 0.25, np.mod(y + 1.0, 0.5) - 0.12) < 0.04)
    out[rivet] = metal_d * 0.8
    if part == "Torso":
        out[:] = green
        out[(np.abs(x) < 0.08)] = green_d                                                # tunic seam
        out[front & (np.abs(np.abs(x) - (0.25 + 0.6 * (y + 1) / 2)) < 0.06) & (y > 0.2)] = green_d   # hood folds
        b = (y < -0.45) & (y > -0.65)
        out[b] = gold
        out[front & b & (np.abs(x) < 0.15)] = hexc("#8A6A1A")
        out[y < -0.65] = green_d                                                          # tunic skirt
    if part in ("Left Arm", "Right Arm"):
        out[y > 0.45] = green                                                             # cloak shoulders
        out[(y > 0.45) & (y < 0.52)] = green_d
    if part in ("Left Leg", "Right Leg"):
        out[y > 0.55] = green_d                                                           # tunic hem
        out[y < -0.55] = metal_d                                                          # iron boots
    return out


def quicksilver_paint(part, x, y, z, nx, ny, nz, out):
    """Speedster: pale blue suit, darker blue sides, a big white zigzag bolt across the chest, silver boots."""
    blue, dark, white, silver = hexc("#5FB2EE"), hexc("#25639E"), hexc("#F4F8FF"), hexc("#B8C2CC")
    front, back = nz < -0.7, nz > 0.7
    side = np.abs(nx) > 0.7
    out[:] = np.where(side[..., None], dark, blue)
    if part == "Torso":
        u = y + 0.9 * x                                     # zigzag band falling from left shoulder to right hip
        zz = 0.18 * np.sign(np.sin(x * 5.0)) * np.abs(np.sin(x * 5.0)) ** 0.3
        out[(front | back) & (np.abs(u - zz) < 0.22)] = white
        out[(front | back) & (np.abs(u - zz) < 0.22) & (np.abs(u - zz) > 0.16)] = dark
    if part in ("Left Arm", "Right Arm"):
        out[side & (np.abs(z) < 0.12)] = white
        out[y < -0.55] = dark
    if part in ("Left Leg", "Right Leg"):
        out[side & (np.abs(z) < 0.12)] = white
        out[y < -0.35] = silver
        out[(y < -0.35) & (y > -0.42)] = dark
        out[ny < -0.7] = silver * 0.5
    return out


def _web(a, b, step=0.33, w=0.025):
    return (np.abs(np.mod(a + 5, step) - step / 2) > step / 2 - w) | (np.abs(np.mod(b + 5, step) - step / 2) > step / 2 - w)


def spider_paint(part, x, y, z, nx, ny, nz, out):
    """Wall-crawler style: red with black web lines, blue sides and legs, red boots (no logo)."""
    red, blue, black = hexc("#C9161E"), hexc("#1C3E9C"), hexc("#111111")
    front, back = nz < -0.7, nz > 0.7
    side = np.abs(nx) > 0.7
    if part == "Torso":
        out[:] = red
        out[side | (np.abs(x) > 0.72)] = blue
        r, ang = np.hypot(x, y - 0.3), np.arctan2(y - 0.3, x)
        web = (np.abs(np.mod(ang * 12 / np.pi + 0.5, 1.0) - 0.5) < 0.045 * (1 + 1 / (r + 0.2))) | \
              (np.abs(np.mod(r, 0.3) - 0.15) > 0.13)
        out[(front | back) & (np.abs(x) <= 0.72) & web] = black
        out[(front | back) & (np.abs(np.abs(x) - 0.72) < 0.03)] = black
    elif part in ("Left Arm", "Right Arm"):
        out[:] = red
        out[(np.abs(nx) > 0.7) | (y > 0.2) & (y < 0.75) & (np.abs(z) < 0.5) & (np.abs(nx) > 0.3)] = blue
        coord = np.where(np.abs(nx) > 0.7, z, x)
        out[_web(coord, y) & ~(np.abs(nx) > 0.7)] = black
        out[y > 0.75] = red
    else:
        out[:] = blue
        out[y < -0.3] = red
        coord = np.where(np.abs(nx) > 0.7, z, x)
        out[(y < -0.3) & _web(coord, y)] = black
        out[(np.abs(y + 0.3) < 0.03)] = black
    return out


def banner_paint(part, x, y, z, nx, ny, nz, out):
    """Normal-form scientist kid: light shirt with rolled sleeves, torn purple trousers."""
    shirt, shirt_d, purple, purple_d, shoe = hexc("#E9EDE4"), hexc("#B9C0B4"), hexc("#6A2C91"), hexc("#3F1A57"), hexc("#3A2A20")
    if part == "Torso":
        out[:] = shirt
        out[(np.abs(x) < 0.05)] = shirt_d
        out[y < -0.8] = purple
    elif part in ("Left Arm", "Right Arm"):
        out[:] = shirt
        out[(y < 0.15) & (y > 0.0)] = shirt_d
        out[y < 0.0] = hexc("#E0B48C")                    # skin below the rolled sleeves (ben's skin)
    else:
        out[:] = purple
        out[np.abs(nx) > 0.7] = purple_d
        out[y < -0.75] = shoe
    return out


def giant_paint(part, x, y, z, nx, ny, nz, out):
    """Big green rage form: no shirt, green muscles, torn purple shorts, bare green feet."""
    g, gd, purple, purple_d = hexc("#4B974B"), hexc("#2F6B30"), hexc("#6A2C91"), hexc("#3F1A57")
    front = nz < -0.7
    out[:] = g
    if part == "Torso":
        out[front & (np.abs(x) < 0.04) & (y < 0.45)] = gd                                       # abs line
        out[front & (np.abs(np.abs(x) - 0.45) < 0.04) & (y > 0.25) & (y < 0.7)] = gd           # chest
        for yy in (-0.05, -0.35):
            out[front & (np.abs(y - yy) < 0.03) & (np.abs(x) < 0.4)] = gd                       # six-pack
        out[y < -0.78] = purple
    elif part in ("Left Arm", "Right Arm"):
        out[np.abs(y - 0.2) < 0.03] = gd
    else:
        jag = -0.1 + 0.1 * np.sign(np.sin((x + z) * 18))
        out[y > jag] = purple
        out[(y > jag) & (np.abs(nx) > 0.7)] = purple_d
    return out


def thor_paint(part, x, y, z, nx, ny, nz, out):
    """Thunder god: dark scale armour with two rows of silver discs, silver bracers, grey trousers, brown boots."""
    dark, dark2, silver, silver_d = hexc("#23262E"), hexc("#30343E"), hexc("#C9CED6"), hexc("#7D848E")
    grey, boot, skin = hexc("#4A4E57"), hexc("#5A3A22"), hexc("#F2CBA8")
    front, back = nz < -0.7, nz > 0.7
    if part == "Torso":
        out[:] = dark
        out[(np.mod(y * 6 + np.where(np.mod(np.floor(x * 6), 2) > 0, 0.5, 0.0), 1.0) < 0.12)] = dark2   # scales
        for cx in (-0.42, 0.42):
            for cy in (0.55, 0.05, -0.45):
                r = np.hypot(x - cx, y - cy)
                out[front & (r < 0.2)] = silver
                out[front & (r < 0.2) & (r > 0.15)] = silver_d
        out[(y < -0.72)] = hexc("#3B2A1E")                                                # belt
    if part in ("Left Arm", "Right Arm"):
        out[:] = dark
        out[y > 0.55] = silver_d                                                          # shoulder plate
        out[(y < -0.1) & (y > -0.75)] = silver                                            # bracers
        out[(y < -0.1) & (y > -0.75) & (np.mod(y * 8, 1.0) < 0.15)] = silver_d
        out[y < -0.75] = skin                                                             # hands
    if part in ("Left Leg", "Right Leg"):
        out[:] = grey
        out[y < -0.3] = boot
        out[(y < -0.3) & (y > -0.38)] = hexc("#3B2A1E")
    return out


def iron_paint(part, x, y, z, nx, ny, nz, out):
    """Armoured suit: hot-rod red with gold forearms, shins and face of the chest plate, a glowing arc reactor."""
    red, red_d, gold, gold_d = hexc("#B3141C"), hexc("#7A0D12"), hexc("#E0B23A"), hexc("#A67C1E")
    front = nz < -0.7
    side = np.abs(nx) > 0.7
    out[:] = np.where(side[..., None], red_d, red)
    out[np.mod(y + 1.0, 0.5) < 0.04] = red_d                                            # plate seams
    if part == "Torso":
        out[front & (np.abs(x) < 0.55) & (y > -0.55) & (y < 0.35)] = gold                # gold ab plate
        out[front & (np.abs(x) < 0.55) & (np.abs(y + 0.1) < 0.03)] = gold_d
        r = np.hypot(x, y - 0.55)
        out[front & (r < 0.3)] = hexc("#9AA3AD")
        out[front & (r < 0.22)] = hexc("#DFFBFF")                                        # arc reactor
        out[front & (r < 0.12)] = hexc("#FFFFFF")
    if part in ("Left Arm", "Right Arm"):
        out[(y < 0.0) & (y > -0.8)] = gold
        out[(y < 0.0) & (y > -0.8) & (np.mod(y * 6, 1.0) < 0.12)] = gold_d
        out[(ny < -0.7)] = hexc("#DFFBFF")                                                # repulsor palms
    if part in ("Left Leg", "Right Leg"):
        out[front & (y < 0.3) & (y > -0.6)] = gold
        out[y < -0.6] = red_d
    return out


def _star_mask(x, y):
    return star(x, y)


def cap_paint(part, x, y, z, nx, ny, nz, out):
    """Star-spangled soldier: navy suit, white star in a ring, red-and-white stripes on the belly, red gloves/boots."""
    base = suit("#1E3A8A", "#142966", "#E9ECF2", emblem=_star_mask, emblem_col="#F4F6FA", boots="#9B1B20",
                gloves="#9B1B20", belt="#6B4A2A")
    base(part, x, y, z, nx, ny, nz, out)
    if part == "Torso":
        front, back = nz < -0.7, nz > 0.7
        band = (y < -0.12) & (y > -0.62)
        stripes = np.where(np.mod(np.floor((x + 1) * 5), 2) > 0, 1, 0).astype(bool)
        out[(front | back) & band & stripes] = hexc("#B3141C")
        out[(front | back) & band & ~stripes] = hexc("#F4F6FA")
    return out


def panther_paint(part, x, y, z, nx, ny, nz, out):
    """Black vibranium suit with silver triangle lines and a silver claw necklace."""
    black, black2, silver, violet = hexc("#141418"), hexc("#1F1F26"), hexc("#C9CED6"), hexc("#8E6BD8")
    front = nz < -0.7
    out[:] = black
    tri = np.abs(np.mod(x * 3 + np.abs(np.mod(y * 3, 2) - 1), 1.0) - 0.5) < 0.04
    out[tri] = black2
    if part == "Torso":
        neck = np.abs(y - (0.95 - 0.55 * (1 - np.abs(x)))) < 0.05
        out[front & neck & (y > 0.3)] = silver
        out[front & neck & (y > 0.3) & (np.mod(x * 8, 1.0) < 0.3)] = violet
        out[front & (np.abs(np.abs(x) - (0.25 + 0.5 * (1 - (y + 1) / 2))) < 0.04) & (y < 0.3)] = silver
    if part in ("Left Arm", "Right Arm"):
        out[(np.abs(nx) > 0.7) & (np.abs(z) < 0.05)] = silver
        out[y < -0.8] = silver * 0.7                                                       # claws
    if part in ("Left Leg", "Right Leg"):
        out[(np.abs(nx) > 0.7) & (np.abs(z) < 0.05)] = silver
    return out


def witch_paint(part, x, y, z, nx, ny, nz, out):
    """Chaos witch: crimson corset with a darker V, long red sleeves, dark trousers and boots."""
    red, red_d, dark, black = hexc("#A3122A"), hexc("#6B0A1B"), hexc("#3A0E18"), hexc("#1C0B10")
    front = nz < -0.7
    out[:] = red
    if part == "Torso":
        out[front & (np.abs(x) < 0.15 + 0.5 * (1 - (y + 1) / 2)) & (y > 0.1)] = red_d
        out[(y < -0.4) & (y > -0.6)] = black
        out[front & (np.abs(x) < 0.02)] = red_d
    if part in ("Left Arm", "Right Arm"):
        out[np.mod(y * 4, 1.0) < 0.08] = red_d
        out[y < -0.7] = hexc("#F2CBA8")
    if part in ("Left Leg", "Right Leg"):
        out[:] = dark
        out[y < -0.3] = black
    return out


def strange_paint(part, x, y, z, nx, ny, nz, out):
    """Sorcerer: deep blue tunic with a gold amulet, brown sash, grey-wrapped forearms, dark trousers."""
    blue, blue_d, gold, brown, wrap = hexc("#1F3E73"), hexc("#132849"), hexc("#E0B23A"), hexc("#7A4A2C"), hexc("#9A9AA2")
    front = nz < -0.7
    out[:] = blue
    if part == "Torso":
        out[front & (np.abs(x - (y - 0.1) * 0.35) < 0.08)] = blue_d                       # wrap fold
        out[(y < -0.35) & (y > -0.65)] = brown
        r = np.hypot(x, y - 0.45)
        out[front & (r < 0.22)] = gold
        out[front & (r < 0.12)] = hexc("#3FD46B")                                         # the green eye
    if part in ("Left Arm", "Right Arm"):
        out[y < -0.1] = wrap
        out[(y < -0.1) & (np.mod(y * 6 + x, 1.0) < 0.2)] = wrap * 0.75
        out[y < -0.85] = hexc("#F2CBA8")
    if part in ("Left Leg", "Right Leg"):
        out[:] = blue_d
        out[y < -0.4] = hexc("#2B1A12")
    return out


def widow_paint(part, x, y, z, nx, ny, nz, out):
    """Spy suit: matte black, grey belt with a red hourglass buckle, silver wrist bands."""
    black, black2, grey, red, silver = hexc("#16161A"), hexc("#24242C"), hexc("#55585F"), hexc("#D11A2A"), hexc("#C9CED6")
    front = nz < -0.7
    out[:] = black
    out[np.abs(nx) > 0.7] = black2
    if part == "Torso":
        b = (y < -0.55) & (y > -0.78)
        out[b] = grey
        hx, hy = x / 0.16, (y + 0.665) / 0.12
        out[front & b & (np.abs(hx) < np.abs(hy) + 0.15) & (np.abs(hy) < 1)] = red
        out[front & (np.abs(x) < 0.03) & (y > 0.2)] = black2                              # zip
    if part in ("Left Arm", "Right Arm"):
        out[(y < -0.45) & (y > -0.6)] = silver
        out[y < -0.8] = black2
    return out


def marvel_paint(part, x, y, z, nx, ny, nz, out):
    """Cosmic flyer: blue suit with a red middle, a gold star on the chest, red sides on the legs, red boots."""
    blue, blue_d, red, gold = hexc("#1C3F94"), hexc("#122B66"), hexc("#C7262C"), hexc("#F2C94C")
    front = nz < -0.7
    out[:] = blue
    out[np.abs(nx) > 0.7] = blue_d
    if part == "Torso":
        out[(y < 0.1) & (y > -1.0)] = red
        out[(y < -0.6) & (y > -0.72)] = gold
        out[front & star(x / 0.4, (y - 0.5) / 0.4)] = gold
        out[front & (np.abs(y - 0.12) < 0.04)] = gold
    if part in ("Left Arm", "Right Arm"):
        out[y < -0.5] = red
        out[(y < -0.5) & (y > -0.56)] = gold
    if part in ("Left Leg", "Right Leg"):
        out[(np.abs(nx) > 0.7)] = red
        out[y < -0.35] = red
        out[(y < -0.35) & (y > -0.41)] = gold
    return out


def scarred_paint(part, x, y, z, nx, ny, nz, out):
    """OVERLAY on the kid's own clothes: metal replaces the burned arms from the elbow down, a riveted metal patch
    on the chest's left side and the left shin (the night the temple burned)."""
    metal, metal_d, metal_l = hexc("#8A9099"), hexc("#596069"), hexc("#B5BCC6")
    front = nz < -0.7
    def plate(m):
        sub = out[m]
        sub[:] = metal
        out[m] = sub
        out[m & (np.mod(y + 1.0, 0.33) < 0.04)] = metal_d
        out[m & (np.hypot(np.mod(x + 1.0, 0.33) - 0.16, np.mod(y + 1.0, 0.33) - 0.1) < 0.035)] = metal_l
    if part in ("Left Arm", "Right Arm"):
        plate((y < 0.05 + 0.1 * np.sin(x * 9 + z * 7)) & np.ones_like(y, bool))
        out[(np.abs(y - 0.05 - 0.1 * np.sin(x * 9 + z * 7)) < 0.04)] = hexc("#3A2A22")      # burned edge
    if part == "Torso":
        m = front & (x > 0.15) & (np.hypot(x - 0.6, y - 0.3) < 0.45 + 0.06 * np.sin(y * 12))
        plate(m)
    if part == "Left Leg":
        plate(front & (y < -0.15) & (y > -0.75))
    return out


scarred_paint.overlay = True


def robert_paint(part, x, y, z, nx, ny, nz, out):
    """Robert, day 0: a stained mustard tee two sizes too small (belly sticking out under it, sweat patches),
    ugly green plaid shorts, hairy legs, odd socks pulled up high and brown sandals."""
    skin, skin_d = hexc("#E8B896"), hexc("#C9946E")
    tee, tee_d, sweat = hexc("#D8B13C"), hexc("#B8932A"), hexc("#9E7B1E")
    stains = [hexc("#8A3A1E"), hexc("#7A5A1E"), hexc("#6E4A2A"), hexc("#A0521E")]
    front, side = nz < -0.7, np.abs(nx) > 0.7
    rng = np.random.default_rng(7 + len(part))
    def blobs(mask, n, r0, r1):
        for _ in range(n):
            cx, cy, r = rng.uniform(-0.8, 0.8), rng.uniform(-0.45, 0.9), rng.uniform(r0, r1)
            col = stains[rng.integers(len(stains))]
            m = np.zeros_like(mask)
            for _k in range(4):                                                    # a splat: overlapping drops
                ox, oy, rr = cx + rng.uniform(-r, r), cy + rng.uniform(-r, r) * 0.7, r * rng.uniform(0.4, 0.9)
                m |= np.hypot(x - ox, y - oy) < rr
            out[mask & m] = col
    if part == "Torso":
        out[:] = tee
        out[np.mod((x + y) * 9, 1.0) < 0.08] = tee_d                                 # crumpled cloth
        out[(nz < -0.7) & (np.abs(y - 0.92) < 0.06) & (np.abs(x) < 0.35)] = tee_d     # stretched collar
        out[side & (y > 0.25)] = sweat                                                 # sweat patches
        blobs(front | (nz > 0.7), 9, 0.07, 0.17)                                     # ketchup, grease, chocolate
        belly = y < -0.55                                                              # tee too short: belly out
        out[belly] = skin
        out[belly & front & (np.hypot(x, y + 0.78) < 0.06)] = skin_d                   # belly button
        out[np.abs(y + 0.55) < 0.03] = tee_d                                           # hem
    if part in ("Left Arm", "Right Arm"):
        out[:] = skin
        out[y > 0.42] = tee
        out[(y > 0.42) & (y < 0.5)] = tee_d
        out[(y > 0.25) & (y < 0.42) & side] = skin_d * 1.02
        for _ in range(5):                                                             # pimples on the arms
            cx, cy = rng.uniform(-0.8, 0.8), rng.uniform(-0.6, 0.3)
            out[np.hypot(x - cx, y - cy) < 0.045] = hexc("#D0574A")
    if part in ("Left Leg", "Right Leg"):
        out[:] = skin
        plaid = y > 0.05                                                               # ugly green plaid shorts
        out[plaid] = hexc("#6E7F35")
        out[plaid & (np.mod(x * 4, 1.0) < 0.18)] = hexc("#B5452E")
        out[plaid & (np.mod(y * 4, 1.0) < 0.18)] = hexc("#B5452E")
        out[plaid & (np.mod(x * 4, 1.0) < 0.18) & (np.mod(y * 4, 1.0) < 0.18)] = hexc("#5A2A1A")
        hair = (~plaid) & (y > -0.45) & (np.mod(x * 23 + y * 7, 1.0) < 0.07) & (np.mod(y * 17, 1.0) < 0.5)
        out[hair] = hexc("#5A3A22")                                                    # hairy legs
        sock = (y <= -0.45) & (y > -0.82)
        out[sock] = hexc("#EDEAE0")
        stripe = hexc("#C8322E") if part == "Left Leg" else hexc("#2E5AC8")         # odd socks
        out[sock & (np.abs(y + 0.53) < 0.035)] = stripe
        out[sock & (np.abs(y + 0.62) < 0.035)] = stripe
        out[sock & (np.mod(x * 3 + y * 5, 1.0) < 0.12)] = hexc("#D8D2BE")              # dirty socks
        out[y <= -0.82] = hexc("#6B4423")                                              # sandals
        out[(y <= -0.82) & front & (np.abs(x) < 0.12)] = hexc("#4A2E16")
    return out


def bella_paint(part, x, y, z, nx, ny, nz, out):
    """OVERLAY on lily: a soft pink dress top with a white collar and a little heart."""
    front = nz < -0.7
    blue = (out[:, 2] > out[:, 0] + 25) & (out[:, 2] > 150)                         # lily's blue top -> pink
    out[blue] = hexc("#F6A9C8")
    if part == "Torso":
        out[:] = hexc("#F6A9C8")
        out[np.mod(x * 10, 1.0) < 0.06] = hexc("#EE93B8")
        out[front & (np.abs(y - 0.85) < 0.1) & (np.abs(x) < 0.45)] = hexc("#FFFFFF")
        hx, hy = x - 0.45, y - 0.35
        out[front & ((hx ** 2 + (hy - 0.6 * np.sqrt(np.abs(hx) + 1e-6) * 0.3) ** 2) < 0.012)] = hexc("#E0245E")
        out[y < -0.7] = hexc("#FFFFFF")
    return out


bella_paint.overlay = True


def robert_gym_paint(part, x, y, z, nx, ny, nz, out):
    """Robert at the gym, day 1: an old grey tee too short for his belly, soaked in sweat, black gym shorts,
    white socks and worn-out sneakers. Belly size comes from the beat's "girth"."""
    skin, skin_d = hexc("#E8B896"), hexc("#C9946E")
    tee, tee_d, wet = hexc("#9CA3AF"), hexc("#868D99"), hexc("#6B7280")
    front, side = nz < -0.7, np.abs(nx) > 0.7
    if part == "Torso":
        out[:] = tee
        out[np.mod((x - y) * 8, 1.0) < 0.07] = tee_d
        out[front & (np.hypot(x * 1.3, y - 0.5) < 0.28) & (np.mod(x * 5 + y * 3, 1.0) < 0.75)] = tee_d   # sweat on the chest
        out[side & (y > 0.1)] = wet                                                 # armpits
        out[(nz > 0.7) & (np.abs(x) < 0.35) & (y > -0.2)] = wet                     # sweaty back
        out[(nz < -0.7) & (np.abs(y - 0.92) < 0.05) & (np.abs(x) < 0.3)] = tee_d    # collar
        belly = y < -0.62
        out[belly] = skin
        out[belly & front & (np.hypot(x, y + 0.82) < 0.05)] = skin_d
        out[np.abs(y + 0.62) < 0.03] = tee_d
    if part in ("Left Arm", "Right Arm"):
        out[:] = skin
        out[y > 0.45] = tee
        out[(y > 0.45) & (y < 0.52)] = tee_d
    if part in ("Left Leg", "Right Leg"):
        out[:] = skin
        out[y > 0.0] = hexc("#1F2937")                                              # black gym shorts
        out[(y > 0.0) & (np.abs(x) > 0.82)] = hexc("#F8FAFC")                        # side stripe
        out[(y <= -0.5) & (y > -0.82)] = hexc("#F1F5F9")                             # socks
        out[y <= -0.82] = hexc("#9A8F7A")                                            # old sneakers
        out[(y <= -0.94)] = hexc("#5B5446")
    return out


def robert_fit_paint(part, x, y, z, nx, ny, nz, out):
    """Robert after 20 days of gym: a tight light-grey tee with the six-pack and chest showing through it, strong
    arms, black gym shorts, new white sneakers."""
    skin, skin_d, skin_h = hexc("#E8B896"), hexc("#C08A63"), hexc("#F6CFB1")
    tee, sh = hexc("#B3BAC5"), hexc("#4B5260")
    lit, dark = hexc("#F4F6F9"), hexc("#7D8594")
    front, side = nz < -0.7, np.abs(nx) > 0.7

    def bulge(mask, cx, cy, rx, ry):
        """A rounded muscle: lit at the top, shaded at the bottom, dark rim (light from above)."""
        u, v = (x - cx) / rx, (y - cy) / ry
        r = np.sqrt(u ** 2 + v ** 2)
        m = mask & (r < 1.0)
        k = np.clip(0.55 + 0.45 * v - 0.25 * r ** 3, 0, 1)[m][:, None]
        out[m] = dark * (1 - k) + lit * k
        out[mask & (r >= 1.0) & (r < 1.18)] = sh
    if part == "Torso":
        out[:] = tee
        out[side] = hexc("#9CA3AF")
        f = front
        out[f & (np.abs(y - 0.93) < 0.04) & (np.abs(x) < 0.3)] = sh                  # collar
        for sx in (-1, 1):
            bulge(f, 0.43 * sx, 0.55, 0.4, 0.26)                                      # chest
        for yy in (0.1, -0.22, -0.54):                                                # six-pack
            for sx in (-1, 1):
                bulge(f, 0.22 * sx, yy, 0.17, 0.13)
        for sx in (-1, 1):
            bulge(f, 0.62 * sx, -0.3, 0.1, 0.45)                                      # obliques
        out[np.abs(y + 0.92) < 0.04] = sh                                             # hem
    if part in ("Left Arm", "Right Arm"):
        out[:] = skin
        out[y > 0.5] = tee
        out[(y > 0.5) & (y < 0.56)] = sh
        bic = (y < 0.48) & (y > -0.05)
        out[bic & front & (np.abs(x) < 0.55)] = skin_h                               # biceps highlight
        out[bic & (np.abs(np.abs(x) - 0.6) < 0.06)] = skin_d                         # biceps edge
        out[(np.abs(y + 0.12) < 0.03)] = skin_d                                      # elbow crease
    if part in ("Left Leg", "Right Leg"):
        out[:] = skin
        out[y > 0.0] = hexc("#111827")
        out[(y > 0.0) & (np.abs(x) > 0.82)] = hexc("#22C55E")                        # green stripe
        out[(y <= -0.5) & (y > -0.82)] = hexc("#FFFFFF")
        out[y <= -0.82] = hexc("#F8FAFC")
        out[(y <= -0.94)] = hexc("#22C55E")
    return out


def tyler_paint(part, x, y, z, nx, ny, nz, out):
    """Tyler, the school's biggest bully: a red varsity jacket with white sleeves and a big T, dark jeans, white
    sneakers."""
    red, red_d, white, cream = hexc("#B91C1C"), hexc("#7F1D1D"), hexc("#F8FAFC"), hexc("#E7E2D3")
    front = nz < -0.7
    if part == "Torso":
        out[:] = red
        out[np.abs(y - 0.95) < 0.06] = cream                                          # knit collar
        out[np.abs(y + 0.9) < 0.07] = cream                                           # knit waistband
        out[np.abs(y + 0.9) < 0.02] = red_d
        out[front & (np.abs(x) < 0.03)] = red_d                                       # snap line
        for yy in (0.6, 0.2, -0.2, -0.6):
            out[front & (np.hypot(x, y - yy) < 0.04)] = white
        T = front & (((np.abs(y - 0.55) < 0.07) & (np.abs(x + 0.5) < 0.28)) |
                     ((np.abs(x + 0.5) < 0.07) & (y < 0.6) & (y > 0.0)))
        out[T] = white                                                                # big letter T
        out[front & (((np.abs(y - 0.55) < 0.1) & (np.abs(x + 0.5) < 0.31)) |
                     ((np.abs(x + 0.5) < 0.1) & (y < 0.63) & (y > -0.03))) & ~T] = cream
    if part in ("Left Arm", "Right Arm"):
        out[:] = white
        out[np.mod(y * 6, 1.0) < 0.04] = cream
        out[(y < -0.72) & (y > -0.86)] = cream                                        # cuffs
        out[(y < -0.76) & (y > -0.8)] = red
        out[y <= -0.86] = hexc("#F1C27D")                                             # hands
    if part in ("Left Leg", "Right Leg"):
        out[:] = hexc("#1E3A5F")
        out[np.mod(x * 3 + y * 9, 1.0) < 0.05] = hexc("#264873")
        out[y <= -0.82] = hexc("#FFFFFF")
        out[y <= -0.94] = hexc("#CBD5E1")
    return out


COSTUMES = {
    "robert": robert_paint,
    "robert_gym": robert_gym_paint,
    "robert_fit": robert_fit_paint,
    "tyler": tyler_paint,
    "bella": bella_paint,
    "thor": thor_paint,
    "jax_hero": quicksilver_paint,
    "mia_hero": spider_paint,
    "ben_hero": banner_paint,
    "ben_tiny": banner_paint,
    "ben_giant": giant_paint,
    "gloom": doom_paint,
    "iron": iron_paint,
    "cap": cap_paint,
    "panther": panther_paint,
    "witch": witch_paint,
    "strange": strange_paint,
    "widow": widow_paint,
    "marvel": marvel_paint,
    "masked": scarred_paint,
    "thor_iw": thor_paint,
}


def paint_avatar(name):
    d = os.path.join(AV, name)
    av = json.load(open(os.path.join(d, "avatar.json")))
    src = os.path.join(d, "body_orig.png")
    if not os.path.exists(src):
        shutil.copyfile(os.path.join(d, "body.png"), src)
    im = np.array(Image.open(src).convert("RGBA")).astype(np.float32)
    H, W = im.shape[:2]
    names, pid, pos, nrm = part_maps(av, W, H)
    fn = COSTUMES[name]
    for k, pname in enumerate(names):
        m = pid == k
        P, N = pos[m], nrm[m]
        out = np.zeros((m.sum(), 3), np.float32)
        if getattr(fn, "overlay", False):
            out[:] = im[m, :3]
        fn(pname, P[:, 0], P[:, 1], P[:, 2], N[:, 0], N[:, 1], N[:, 2], out)
        im[m, :3] = np.clip(out, 0, 255)
        im[m, 3] = 255
    Image.fromarray(im.astype(np.uint8)).save(os.path.join(d, "body.png"))
    print("painted", name)


if __name__ == "__main__":
    for n in sys.argv[1:]:
        paint_avatar(n)
