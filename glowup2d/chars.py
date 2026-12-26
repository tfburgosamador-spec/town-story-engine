"""The characters: Tito (the glow-up guy, every feature can be switched off) and Luna. Plus flies and stink.

Each draw function takes (ctx, x, y, s, t, ...): x, y = where the feet touch the ground, s = size, t = seconds.
"""
import math

import cairo
import random

from gfx import (INK, LW, back, circle, clamp, ellipse, fs, ground_shadow, heart, ik, limb, line, mix, poly, rrect,
                 shade, smooth, src, star, wob)

# ---------------------------------------------------------------- Tito

TITO_SKIN = "#f2b98c"
TITO_SKIN_D = "#d99a6c"
TITO_HAIR = "#4a2e1f"
TITO_SHIRT = "#c9c7ab"
TITO_SHORTS = "#4d6fb5"

UGLY = dict(pimples=1.0, unibrow=1.0, bags=1.0, chin=1.0, belly=1.0, dirty=1.0, stubble=1.0, teeth=1.0,
            drool=1.0, flies=5, stink=1.0, height=1.0)

_rng = random.Random(7)
PIMPLES = []
while len(PIMPLES) < 26:
    x, y = _rng.uniform(-135, 135), _rng.uniform(-140, 135)
    if (x / 140) ** 2 + (y / 150) ** 2 > 0.85:
        continue
    if abs(y + 5) < 38 and 20 < abs(x) < 95:  # eyes
        continue
    if abs(x) < 70 and 70 < y < 125:  # mouth
        continue
    PIMPLES.append((x, y, _rng.uniform(8, 14)))
STUBBLE = [(_rng.uniform(-120, 120), _rng.uniform(55, 150)) for _ in range(90)]
STUBBLE = [(x, y) for x, y in STUBBLE if (x / 140) ** 2 + (y / 155) ** 2 < 0.92 and not (abs(x) < 62 and 72 < y < 120)]
DIRT = [(-95, 70, 26, 16), (88, -95, 20, 14), (60, 120, 22, 12), (-40, -120, 18, 12)]
STAINS = [(-50, -250, 30, 24, "#d98a3a"), (55, -205, 24, 30, "#c8743a"), (-10, -180, 18, 14, "#8a7a4f"),
          (40, -300, 16, 12, "#d98a3a")]


OUTFITS = {
    # shirt colour, shorts colour, sleeve, legs (None = bare skin), extras
    "shirt": dict(top=TITO_SHIRT, bottom=TITO_SHORTS, legs=None, band=None),
    "gym": dict(top="#e5403a", bottom="#26232e", legs=None, band="#ffffff"),
    "party": dict(top="#7fc4ff", bottom="#2c3e66", legs="#2c3e66", band=None),
    "tee": dict(top="#f4f1ea", bottom="#3a4a6b", legs=None, band=None),
}


def tito(ctx, x, y, s, t, look=None, expr="meh", pose="idle", look_at=(0, 0), extra=None):
    L = dict(UGLY)
    L.setdefault("outfit", "shirt")
    if look:
        L.update(look)
    O = OUTFITS[L.get("outfit", "shirt")]
    extra = extra or {}
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    breathe = wob(t, 0.55, 1.0)
    jump = extra.get("jump", 0.0)
    if not extra.get("no_shadow"):
        ground_shadow(ctx, 0, -4, 190 + 40 * L["belly"], jump)
    walk = pose in ("walk", "run")
    bob = abs(math.sin(t * (9 if pose == "run" else 6))) * (-16 if walk else 0)
    ctx.translate(0, -jump + bob)
    squash = extra.get("squash", 0.0)  # +: flatter, -: taller
    ctx.scale(1 + squash * 0.25, 1 - squash * 0.25)
    hscale = L["height"]
    belly = L["belly"]
    skin = mix(TITO_SKIN, "#ff6a5a", 0.35 * extra.get("effort", 0.0))
    skin = mix(skin, "#8fd8ff", 0.6 * extra.get("frozen", 0.0))

    # legs + shoes
    ph = t * (9 if pose == "run" else 6)
    for side in (-1, 1):
        lift = max(0, math.sin(ph + (0 if side < 0 else math.pi))) * (40 if walk else 0)
        fx = side * 42 + (math.sin(ph + (0 if side < 0 else math.pi)) * 22 if walk else 0)
        legtop = -120 - 60 * (hscale - 1)
        limb(ctx, [(side * 42, legtop), (fx, -30 - lift)], 46, O["legs"] or TITO_SKIN)
        ellipse(ctx, fx + side * 8, -14 - lift, 50, 22)
        fs(ctx, "#5b3b2a" if L["outfit"] != "gym" else "#f4f4f4")
        if L["outfit"] == "gym":
            line(ctx, [(fx + side * 8 - 26, -20 - lift), (fx + side * 8 + 20, -24 - lift)], 5, "#e5403a")
        ellipse(ctx, fx + side * 16, -22 - lift, 18, 7)
        src(ctx, "#ffffff", 0.25)
        ctx.fill()
    ctx.translate(0, -60 * (hscale - 1))

    # shorts / pants top
    def shorts():
        rrect(ctx, -118 - 14 * belly, -185, 236 + 28 * belly, 92, 22)
    shorts()
    fs(ctx, O["bottom"])
    shade(ctx, shorts, "#000000", size=(236, 92), alpha=0.22)
    line(ctx, [(0, -182), (0, -120)], 4, INK)
    if L["outfit"] == "gym":
        for side in (-1, 1):
            line(ctx, [(side * (112 + 12 * belly), -178), (side * (112 + 12 * belly), -100)], 6, "#ffffff")

    # torso with belly
    bw = 118 + 34 * belly
    pts = [(-100, -350), (-bw * 0.92, -290), (-bw, -220), (-bw * 0.9, -165), (0, -150 + 12 * belly),
           (bw * 0.9, -165), (bw, -220), (bw * 0.92, -290), (100, -350), (0, -362)]
    if L["outfit"] == "gym" and belly < 0.5:  # a little V when fit
        k = 1 - belly / 0.5
        pts = [(px * (1 + 0.08 * k) if py < -280 else px * (1 - 0.06 * k), py) for px, py in pts]
    ctx.save()
    ctx.translate(0, -250)
    ctx.scale(1 + breathe * 0.012, 1 + breathe * 0.012)
    ctx.translate(0, 250)

    def torso():
        smooth(ctx, pts)
    torso()
    fs(ctx, O["top"])
    if L["outfit"] == "gym":  # tank top: skin shows at the shoulders
        for side in (-1, 1):
            smooth(ctx, [(side * 100, -352), (side * 70, -340), (side * 92, -290), (side * 118, -300)])
            fs(ctx, skin, 5)
        line(ctx, [(-60, -330), (-40, -175)], 7, "#ffffff", 0.9)
    if L["outfit"] == "party":
        gap = clamp((belly - 0.35) / 0.4)
        for i in range(5):  # buttons (they pop open when the belly is big)
            by = -330 + i * 38
            if gap > 0 and i >= 2:
                ellipse(ctx, 0, by + 10, 10 + 26 * gap, 14 * gap)
                fs(ctx, skin, 4)
            circle(ctx, 0, by, 7)
            fs(ctx, "#ffffff", 3)
        line(ctx, [(0, -350), (0, -160)], 3, INK, 0.5)
    if extra.get("shirt_up"):  # show the belly / abs under a rolled-up top
        ctx.save()
        torso()
        ctx.clip()
        ctx.rectangle(-300, -300, 600, 200)
        src(ctx, skin)
        ctx.fill()
        ab = L.get("abs", 0.0)
        if ab > 0:
            line(ctx, [(0, -290), (0, -160)], 5, INK, 0.55 * ab)
            for row in range(3):
                for side in (-1, 1):
                    rrect(ctx, side * 8 + (0 if side > 0 else -58), -282 + row * 42, 50, 36, 14)
                    src(ctx, "#c98a5e", 0.55 * ab)
                    ctx.fill_preserve()
                    src(ctx, INK, 0.5 * ab)
                    ctx.set_line_width(4)
                    ctx.stroke()
                    ellipse(ctx, side * 33 + (-4 if side > 0 else 4), -272 + row * 42, 10, 5)
                    src(ctx, "#ffffff", 0.35 * ab)
                    ctx.fill()
        else:
            circle(ctx, 0, -200, 8)
            src(ctx, INK, 0.6)
            ctx.fill()
        ctx.restore()
        # rolled-up shirt band
        rrect(ctx, -bw * 0.9, -322, bw * 1.8, 40, 18)
        fs(ctx, O["top"])
    ab = L.get("abs", 0.0)
    if ab > 0 and not extra.get("shirt_up"):  # abs showing through the shirt
        a = ab * extra.get("abs_show", 1.0)
        ctx.save()
        torso()
        ctx.clip()
        for side in (-1, 1):  # pecs
            ctx.move_to(side * 8, -318)
            ctx.curve_to(side * 40, -300, side * 76, -302, side * 92, -320)
            src(ctx, INK, 0.45 * a)
            ctx.set_line_width(5)
            ctx.stroke()
        line(ctx, [(0, -290), (0, -165)], 4, INK, 0.4 * a)
        for row in range(3):
            for side in (-1, 1):
                rrect(ctx, side * 8 + (0 if side > 0 else -54), -282 + row * 40, 46, 34, 14)
                src(ctx, "#000000", 0.12 * a)
                ctx.fill_preserve()
                src(ctx, INK, 0.38 * a)
                ctx.set_line_width(3.5)
                ctx.stroke()
                ellipse(ctx, side * 33 + (-4 if side > 0 else 4), -272 + row * 40, 9, 4)
                src(ctx, "#ffffff", 0.3 * a)
                ctx.fill()
        ctx.restore()
    shade(ctx, torso, "#1d1530", size=(2 * bw, 210), alpha=0.22)
    if belly > 0.3:
        ctx.move_to(-bw * 0.55, -205)
        ctx.curve_to(-bw * 0.2, -175, bw * 0.2, -175, bw * 0.55, -205)
        src(ctx, INK, 0.35)
        ctx.set_line_width(4)
        ctx.stroke()
    if L["dirty"] > 0 and L["outfit"] == "shirt":
        for sx, sy, rx, ry, c in STAINS:
            ellipse(ctx, sx, sy, rx * L["dirty"], ry * L["dirty"])
            src(ctx, c, 0.85)
            ctx.fill()
    if extra.get("sweaty"):
        for sx, sy, r in ((-30, -300, 22), (50, -240, 26), (-60, -200, 18)):
            ellipse(ctx, sx, sy, r, r * 1.2)
            src(ctx, "#000000", 0.12)
            ctx.fill()
    # collar
    if L["outfit"] == "party":
        for side in (-1, 1):
            poly(ctx, [(0, -356), (side * 58, -372), (side * 44, -322)])
            fs(ctx, "#ffffff", 5)
    else:
        ctx.arc(0, -362, 52, 0.15 * math.pi, 0.85 * math.pi)
        src(ctx, INK)
        ctx.set_line_width(5)
        ctx.stroke()
    ctx.restore()

    # arms
    hands = _tito_hands(pose, t, extra)
    hold = extra.get("hold")  # "dumbbell", "pizza", "salad", "soap"
    for side in (-1, 1):
        sh = (side * 108, -318)
        hd = hands[side]
        el = ik(sh, hd, 84, 80, bend=side if pose in ("fist", "wave", "jump", "shrug", "flex", "lift") else -side)
        limb(ctx, [sh, el, hd], 40 + (8 if pose == "flex" and belly < 0.4 else 0), skin)
        if L["outfit"] != "gym":
            ellipse(ctx, side * 104, -318, 40, 36)
            fs(ctx, O["top"])
        circle(ctx, hd[0], hd[1], 27)
        fs(ctx, skin)
        if L["outfit"] == "gym":
            ctx.save()
            ctx.translate(*el)
            rrect(ctx, -22, -14, 44, 28, 10)
            ctx.restore()
            line(ctx, [(hd[0] - 22 * side * 0, hd[1] + 22), (hd[0], hd[1] + 22)], 0.1)
    if extra.get("soap") or hold == "soap":
        hx, hy = hands[1]
        ctx.save()
        ctx.translate(hx - 30, hy - 10)
        ctx.rotate(0.3)
        rrect(ctx, -45, -26, 90, 52, 18)
        fs(ctx, "#ff9ac8")
        ctx.restore()
    if hold == "dumbbell":
        hx, hy = hands[1]
        dumbbell(ctx, hx, hy, extra.get("db_size", 1.0), extra.get("db_rot", 0.0))
    if hold == "barbell":
        (lx, ly), (rx, ry) = hands[-1], hands[1]
        barbell(ctx, (lx + rx) / 2, (ly + ry) / 2, extra.get("db_rot", 0.0))
    if hold == "shake":
        hx, hy = hands[1]
        shake_cup(ctx, hx, hy - 40, 1.0)

    # head
    hx, hy = 0, -520 + breathe * 2
    head(ctx, hx, hy, t, L, expr, look_at, extra)
    if pose == "cry":
        for side in (-1, 1):
            circle(ctx, side * 58, hy + 40, 28)
            fs(ctx, skin)
    ctx.restore()


def dumbbell(ctx, x, y, size=1.0, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(size, size)
    rrect(ctx, -70, -9, 140, 18, 8)
    fs(ctx, "#9aa3ad", 5)
    for side in (-1, 1):
        rrect(ctx, side * 62 - 22, -46, 44, 92, 12)
        fs(ctx, "#2f2c36", 6)
        rrect(ctx, side * 62 - 14, -38, 8, 76, 4)
        src(ctx, "#ffffff", 0.25)
        ctx.fill()
    ctx.restore()


def barbell(ctx, x, y, rot=0.0, plates=2):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    rrect(ctx, -330, -8, 660, 16, 8)
    fs(ctx, "#b7bec7", 5)
    for side in (-1, 1):
        for k in range(plates):
            px = side * (250 + k * 34)
            rrect(ctx, px - 16, -90 + k * 10, 32, 180 - k * 20, 10)
            fs(ctx, ["#e5403a", "#2f2c36", "#2f7bd6"][k % 3], 6)
    ctx.restore()


def shake_cup(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    poly(ctx, [(-34, -60), (34, -60), (26, 60), (-26, 60)])
    fs(ctx, "#ffffff", 6)
    poly(ctx, [(-30, -20), (30, -20), (26, 60), (-26, 60)])
    fs(ctx, "#c98a5a", 0)
    rrect(ctx, -40, -76, 80, 22, 8)
    fs(ctx, "#57c7ff", 6)
    line(ctx, [(10, -76), (24, -130)], 9, "#ff4f86")
    ctx.restore()


def _tito_hands(pose, t, extra):
    sw = wob(t, 0.5, 6)
    h = {-1: (-165, -190 + sw), 1: (165, -190 - sw)}
    if pose == "wave":
        h[1] = (230 + wob(t, 2.2, 28), -590)
    elif pose == "point":
        h[1] = (60, -330)
    elif pose == "fist":
        h[1] = (175, -650 + wob(t, 2.0, 10))
    elif pose == "shrug":
        h = {-1: (-240, -360 - abs(wob(t, 1.2, 10))), 1: (240, -360 - abs(wob(t, 1.2, 10)))}
    elif pose == "soap":
        a = t * 10
        h = {-1: (-70 + 30 * math.sin(a), -280 + 20 * math.cos(a)), 1: (60 + 30 * math.sin(a + 1), -560 + 30 * math.cos(a))}
    elif pose in ("walk", "run"):
        k = 9 if pose == "run" else 6
        h = {-1: (-155 + 40 * math.sin(t * k), -210), 1: (155 - 40 * math.sin(t * k), -210)}
    elif pose == "jump":
        h = {-1: (-230, -620), 1: (230, -620)}
    elif pose == "hips":
        h = {-1: (-150, -235), 1: (150, -235)}
    elif pose == "cry":
        h = {-1: (-58, -485), 1: (58, -485)}
    elif pose == "think":
        h[1] = (70, -400)
    elif pose == "flex":
        h = {-1: (-175, -455 + wob(t, 1.5, 6)), 1: (175, -455 - wob(t, 1.5, 6))}
    elif pose == "lift":  # arms up holding a bar over the head
        up = extra.get("lift_h", 1.0)
        h = {-1: (-175, -330 - 300 * up), 1: (175, -330 - 300 * up)}
    elif pose == "curl":
        u = 0.5 + 0.5 * math.sin(t * extra.get("curl_speed", 5))
        h[1] = (150, -200 - 220 * u)
    elif pose == "pushup":
        h = {-1: (-170, -40), 1: (170, -40)}
    elif pose == "bye":
        h[1] = (220 + wob(t, 2.5, 30), -520)
    elif pose == "hold":
        h[1] = (150, -330)
    elif pose == "phone":  # holds a phone up to show someone
        h[1] = (230, -520)
    elif pose == "chin_push":  # fist pushing up under the chin (jaw exercise)
        h[1] = (20, -300 - 12 * abs(math.sin(t * 7)))
    return h


def head(ctx, hx, hy, t, L, expr, look_at, extra):
    ctx.save()
    ctx.translate(hx, hy)
    tilt = extra.get("tilt", 0.0)
    ctx.rotate(tilt)
    # double chin (behind head)
    if L["chin"] > 0:
        jig = 1 + 0.08 * math.sin(t * 9) * extra.get("jiggle", 0)
        ellipse(ctx, 0, 135 + 18 * L["chin"], 112 * L["chin"], 46 * L["chin"] * jig)
        fs(ctx, TITO_SKIN)
    # ears
    for side in (-1, 1):
        ellipse(ctx, side * 148, 8, 26, 34)
        fs(ctx, TITO_SKIN)
        ellipse(ctx, side * 150, 8, 10, 16)
        src(ctx, TITO_SKIN_D)
        ctx.fill()
    # face (a square, strong jaw when L["jaw_sq"] > 0)
    q = L.get("jaw_sq", 0.0)

    def face_path():
        if q <= 0:
            ellipse(ctx, 0, 0, 150, 160)
            return
        # slim, chiselled face: the round head tapers into a narrow V jaw with sharp corners
        a0 = math.asin(-10 / 160)
        ctx.new_path()
        for i in range(41):  # top of the head: ellipse arc from the right temple over to the left temple
            a = a0 - i * (math.pi + 2 * a0) / 40
            ctx.line_to(150 * math.cos(a), 160 * math.sin(a))
        # natural slim jaw: cheeks ease inward, softly rounded jaw corners, gentle chin
        cx, cy = 124 - 8 * q, 112 + 6 * q
        ch = 166
        ctx.curve_to(-150, 50, -cx - 8, cy - 26, -cx, cy)
        ctx.curve_to(-cx + 6, cy + 18, -70, ch - 14, -36, ch - 3)
        ctx.curve_to(-18, ch + 1, 18, ch + 1, 36, ch - 3)
        ctx.curve_to(70, ch - 14, cx - 6, cy + 18, cx, cy)
        ctx.curve_to(cx + 8, cy - 26, 150, 50, 150 * math.cos(a0), 160 * math.sin(-a0))
        ctx.close_path()

    face_path()
    fs(ctx, TITO_SKIN)
    shade(ctx, face_path, "#7a3a20", size=(300, 320), alpha=0.18)
    if q > 0:
        cx, cy = 124 - 8 * q, 112 + 6 * q
        ctx.save()
        face_path()
        ctx.clip()
        for side in (-1, 1):  # light cheekbone shadow and a soft line under the jaw
            ctx.move_to(side * 108, 44)
            ctx.curve_to(side * 100, 64, side * 94, 78, side * 86, 92)
            src(ctx, "#c98a5e", 0.3 * q)
            ctx.set_line_width(10)
            ctx.stroke()
            ctx.move_to(side * (cx + 2), cy - 20)
            ctx.curve_to(side * (cx - 4), cy + 16, side * 70, 150, side * 36, 160)
            src(ctx, "#b8754a", 0.35 * q)
            ctx.set_line_width(10)
            ctx.stroke()
        ctx.restore()
        ctx.move_to(0, 136)  # small chin dimple: a short soft line in the middle of the chin
        ctx.curve_to(-3, 142, -3, 148, 0, 153)
        src(ctx, "#8a4a2a", 0.85 * q)
        ctx.set_line_width(5)
        ctx.stroke()
    if extra.get("effort"):
        ellipse(ctx, 0, 10, 140, 150)
        src(ctx, "#ff3b3b", 0.32 * extra["effort"])
        ctx.fill()
    if L["chin"] > 0:
        ctx.move_to(-70, 152)
        ctx.curve_to(-30, 172, 30, 172, 70, 152)
        src(ctx, INK)
        ctx.set_line_width(5)
        ctx.stroke()
    if L.get("jaw") and not L.get("jaw_sq"):  # a defined jawline once the double chin is gone
        ctx.save()
        ellipse(ctx, 0, 0, 150, 160)
        ctx.clip()
        ctx.move_to(-128, 60)
        ctx.curve_to(-100, 140, -40, 158, 0, 158)
        ctx.curve_to(40, 158, 100, 140, 128, 60)
        src(ctx, "#c98a5e", 0.55 * L["jaw"])
        ctx.set_line_width(10)
        ctx.stroke()
        ctx.restore()
    # hair
    hair_pts = [(-150, -10), (-158, -70), (-130, -135), (-80, -170), (-20, -182), (40, -178), (95, -160),
                (140, -118), (156, -60), (150, -10), (128, -70), (90, -105), (40, -98), (-10, -118), (-60, -100),
                (-112, -72)]
    if extra.get("frizz"):
        for i in range(11):
            a = math.pi + 0.15 + i * (math.pi - 0.3) / 10
            r0, r1 = 150, 230 + 30 * (i % 2)
            poly(ctx, [(math.cos(a - 0.12) * r0, math.sin(a - 0.12) * r0 - 10), (math.cos(a) * r1, math.sin(a) * r1 - 10),
                       (math.cos(a + 0.12) * r0, math.sin(a + 0.12) * r0 - 10)])
            fs(ctx, "#2a2320", 6)
    smooth(ctx, hair_pts)
    fs(ctx, TITO_HAIR if not extra.get("frizz") else "#2a2320")
    smooth(ctx, [(-90, -150), (-30, -170), (30, -168), (-20, -155)])
    src(ctx, "#7a5038", 0.9)
    ctx.fill()
    if L.get("outfit") == "gym":  # headband
        ctx.save()
        ellipse(ctx, 0, 0, 152, 162)
        ctx.clip()
        ctx.move_to(-170, -88)
        ctx.curve_to(-60, -118, 60, -118, 170, -88)
        src(ctx, INK)
        ctx.set_line_width(46)
        ctx.stroke()
        ctx.move_to(-170, -88)
        ctx.curve_to(-60, -118, 60, -118, 170, -88)
        src(ctx, "#e5403a")
        ctx.set_line_width(34)
        ctx.stroke()
        ctx.restore()
    # cowlick
    sway = wob(t, 0.9, 0.15)
    ctx.save()
    ctx.translate(-10, -178)
    ctx.rotate(sway)
    smooth(ctx, [(-14, 4), (-10, -40), (18, -62), (8, -30), (14, 4)])
    fs(ctx, TITO_HAIR, 6)
    ctx.restore()
    if L["dirty"] > 0:
        for dx, dy, rx, ry in DIRT:
            ellipse(ctx, dx, dy, rx, ry)
            src(ctx, "#8a6a4a", 0.45 * L["dirty"])
            ctx.fill()
    if extra.get("soot"):  # face blackened by an explosion (eyes are drawn on top later)
        ctx.save()
        ellipse(ctx, 0, 0, 150, 175)
        ctx.clip()
        ellipse(ctx, 0, 10, 160, 180)
        src(ctx, "#2a2320", 0.75 * extra["soot"])
        ctx.fill()
        ctx.restore()
    if L.get("beard", 0) > 0:  # a big scruffy beard: lots of short dark hairs on the lower face
        b = L["beard"]
        rnd = random.Random(11)
        ctx.save()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for _ in range(int(260 * b)):
            y = rnd.uniform(40, 160)
            half = 140 * math.sqrt(max(0.0, 1 - (y / 168) ** 2))
            x = rnd.uniform(-half, half)
            if abs(x) < 58 and 80 < y < 128:  # keep the mouth clear
                continue
            a = rnd.uniform(-0.6, 0.6) + (math.pi / 2 if y > 120 else 0) + x / 300
            ln = rnd.uniform(9, 16) * (0.6 + 0.4 * b)
            ctx.move_to(x, y)
            ctx.line_to(x + math.cos(a) * ln, y + math.sin(a) * ln)
            src(ctx, rnd.choice(("#3b2a20", "#4a3528", "#2a1d15")), 0.95)
            ctx.set_line_width(5)
            ctx.stroke()
        ctx.restore()
    if L["stubble"] > 0:
        src(ctx, "#4a3528", 0.8 * L["stubble"])
        for sx, sy in STUBBLE:
            circle(ctx, sx, sy, 3)
            ctx.fill()
    # pimples
    n = int(round(len(PIMPLES) * L["pimples"]))
    pop = extra.get("pimple_pop")  # seconds since pimples started popping in
    for i, (px, py, r) in enumerate(PIMPLES[:n]):
        k = 1.0 if pop is None else back((pop - i * 0.05) / 0.2, 3)
        if k <= 0:
            continue
        r *= k
        circle(ctx, px, py, r * 1.6)
        src(ctx, "#f08a7a", 0.55)
        ctx.fill()
        circle(ctx, px, py, r)
        fs(ctx, "#e5403a", 3)
        circle(ctx, px - r * 0.2, py - r * 0.2, r * 0.38)
        src(ctx, "#fff7e8")
        ctx.fill()
    if extra.get("paste"):  # toothpaste dots on every pimple
        for px, py, r in PIMPLES[:n]:
            smooth(ctx, [(px - r * 1.5, py + r * 0.6), (px - r * 0.6, py - r * 1.5), (px + r * 0.2, py - r * 0.6),
                         (px + r * 1.4, py - r * 1.1), (px + r * 1.5, py + r * 0.7), (px, py + r * 1.3)])
            fs(ctx, "#ffffff", 3)
            circle(ctx, px - r * 0.3, py - r * 0.4, r * 0.35)
            src(ctx, "#bfe3ff")
            ctx.fill()
    if extra.get("mask"):  # green face mask
        ctx.save()
        ellipse(ctx, 0, 0, 150, 160)
        ctx.clip()
        ellipse(ctx, 0, -10, 140, 150)
        src(ctx, "#8fd36a", 0.95 * extra["mask"])
        ctx.fill()
        for i in range(14):
            circle(ctx, -110 + (i * 53) % 220, -120 + (i * 37) % 240, 6)
            src(ctx, "#6fb34a", 0.8 * extra["mask"])
            ctx.fill()
        ctx.restore()
    eyes(ctx, t, L, expr, look_at)
    if extra.get("cucumbers"):
        for side in (-1, 1):
            circle(ctx, side * 56, -8, 46)
            fs(ctx, "#4f9a3a", 6)
            circle(ctx, side * 56, -8, 36)
            src(ctx, "#c9f0a0")
            ctx.fill()
            for k in range(6):
                a = k * math.pi / 3
                circle(ctx, side * 56 + 16 * math.cos(a), -8 + 16 * math.sin(a), 4)
                src(ctx, "#8fc46a")
                ctx.fill()
    # nose
    ellipse(ctx, 0, 52, 26, 22)
    fs(ctx, "#eaa47a", 5)
    for side in (-1, 1):
        ellipse(ctx, side * 10, 60, 5, 4)
        src(ctx, INK)
        ctx.fill()
    if L.get("boss"):  # the boss pimple: a big angry one on the nose
        bs = L["boss"]
        bx, by = 22, 36
        pulse = 1 + 0.06 * math.sin(t * 8)
        circle(ctx, bx, by, 52 * bs * pulse)
        src(ctx, "#f08a7a", 0.5)
        ctx.fill()
        circle(ctx, bx, by, 36 * bs * pulse)
        fs(ctx, "#e5403a", 5)
        circle(ctx, bx - 8 * bs, by - 10 * bs, 12 * bs)
        src(ctx, "#fff7e8")
        ctx.fill()
        if L.get("boss_face", 1):
            for side in (-1, 1):
                circle(ctx, bx + side * 12 * bs, by + 4 * bs, 4.5 * bs)
                src(ctx, INK)
                ctx.fill()
                line(ctx, [(bx + side * 20 * bs, by - 8 * bs), (bx + side * 5 * bs, by - 2 * bs)], 3.5 * bs)
            ctx.arc(bx, by + 22 * bs, 9 * bs, 1.15 * math.pi, 1.85 * math.pi)
            src(ctx, INK)
            ctx.set_line_width(3.5 * bs)
            ctx.stroke()
    mouth(ctx, t, L, expr)
    if expr == "love" or extra.get("blush"):
        for side in (-1, 1):
            ellipse(ctx, side * 92, 60, 28, 16)
            src(ctx, "#ff7a8a", 0.55)
            ctx.fill()
    ctx.restore()


def eyes(ctx, t, L, expr, look_at):
    blink = (t % 3.7) < 0.12
    lx, ly = look_at
    for side in (-1, 1):
        ex, ey = side * 56, -8
        if L["bags"] > 0:
            for k in (0, 1):
                ctx.arc(ex, ey + 20 + k * 13, 34 - k * 6, 0.15 * math.pi, 0.85 * math.pi)
                src(ctx, "#7b4fa0", 0.75 * L["bags"])
                ctx.set_line_width(7 - k * 2)
                ctx.stroke()
        if expr == "love":
            heart(ctx, ex, ey + 4, 30 + 3 * math.sin(t * 10))
            fs(ctx, "#ff3d6e", 5)
            continue
        if expr == "sneeze":
            line(ctx, [(ex - 24, ey - 10), (ex + 4 * side, ey), (ex - 24, ey + 10)] if side < 0 else
                 [(ex + 24, ey - 10), (ex - 4, ey), (ex + 24, ey + 10)], 7)
            continue
        if expr == "happy" or blink:
            ctx.arc(ex, ey + 10, 26, 1.15 * math.pi, 1.85 * math.pi)
            src(ctx, INK)
            ctx.set_line_width(7)
            ctx.stroke()
            continue
        rx, ry = (36, 36) if expr == "shock" else (34, 27)
        ellipse(ctx, ex, ey, rx, ry)
        fs(ctx, "#ffffff", 5)
        if L["bags"] > 0.5 and expr != "shock":
            for k in range(3):
                a = (k - 1) * 0.5 + (math.pi if side < 0 else 0)
                line(ctx, [(ex + 30 * math.cos(a) * side * -1, ey + 6 + 8 * math.sin(a)),
                           (ex + 16 * math.cos(a) * side * -1, ey + 4)], 2.5, "#e0484a", 0.8)
        pr = 9 if expr == "shock" else 13
        circle(ctx, ex + lx * 10, ey + 4 + ly * 6, pr)
        src(ctx, INK)
        ctx.fill()
        circle(ctx, ex + lx * 10 - 4, ey + ly * 6, 4)
        src(ctx, "#ffffff")
        ctx.fill()
        # heavy tired lid
        if expr in ("meh", "sad", "determined") and L["bags"] > 0.3:
            ctx.save()
            ellipse(ctx, ex, ey, rx + 2, ry + 2)
            ctx.clip()
            lid = ey - ry + ry * (0.95 if expr != "determined" else 0.7)
            ctx.rectangle(ex - 50, ey - 60, 100, lid - (ey - 60))
            src(ctx, TITO_SKIN)
            ctx.fill()
            ctx.restore()
            line(ctx, [(ex - rx + 2, lid + 3), (ex + rx - 2, lid + 3)], 6)
    brows(ctx, t, L, expr)


BROW = "#3a2418"


def nice_brow(ctx, side, by, inner_dy=0.0, raise_=0.0):
    """A soft, kind brow: a gentle arch, the inner end slightly raised, tapering to a thin tail."""
    y0 = by - raise_
    n = 14
    top, bot = [], []
    for i in range(n + 1):
        u = i / n
        x = side * (26 + 86 * u)
        cy = y0 - 15 * math.sin(math.pi * (0.12 + 0.78 * u)) + 5 * u + inner_dy * (1 - u) * 0.35
        half = 9.5 * (1 - u) ** 0.7 + 2.5 * u  # fuller, rounded inner end, thin tail
        top.append((x, cy - half))
        bot.append((x, cy + half))
    poly(ctx, top + bot[::-1])
    src(ctx, "#5b3b28")
    ctx.fill()
    circle(ctx, top[0][0], (top[0][1] + bot[0][1]) / 2, (bot[0][1] - top[0][1]) / 2)  # rounded inner end
    ctx.fill()


def brows(ctx, t, L, expr):
    tilt = {"determined": 18, "sad": -16, "shock": -10}.get(expr, 0)
    lift = -30 if expr == "shock" else 0
    by = -62 + lift
    if L["unibrow"] <= 0 or L.get("nice_brows"):
        for side in (-1, 1):
            r = 20 if (expr == "sly" and side > 0) else 0
            soft = max(-8.0, min(6.0, tilt * 0.4))  # never let the nice brows look angry
            nice_brow(ctx, side, by + 2, inner_dy=soft, raise_=r)
        return
    # one fat, wiggly, hairy brow (a worm)
    wig = L.get("wiggle", 1.0)
    pts = []
    for i in range(13):
        u = i / 12
        x = -112 + 224 * u
        y = by + wob(t, 1.6, 6 * wig, u * 1.5) + 10 * math.sin(u * math.pi) * 0.4 + (abs(x) / 112) * -tilt * 0.6
        pts.append((x, y + (10 if abs(x) < 30 else 0) * (1 if tilt > 0 else 0)))
    w = 26 * L["unibrow"] + 8
    gap = L.get("brow_gap", 0.0)  # waxed middle: 0 none .. 1 fully separated
    cut = L.get("brow_cut", 0)  # 1: the right half was shaved off
    gx = 4 + 30 * gap

    def keep(p):
        return not (gap > 0 and abs(p[0]) < gx) and not (cut and p[0] > 8)
    runs, cur = [], []
    for p in pts:
        if keep(p):
            cur.append(p)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    if cut:  # bare pink shaved patch
        ellipse(ctx, 62, by, 56, 16)
        src(ctx, "#f7a58a", 0.7)
        ctx.fill()
    for run in runs:
        if len(run) < 2:
            continue
        line(ctx, run, w + 4, INK)
        line(ctx, run, w - 6, BROW)
        for x, y in run[::2]:
            line(ctx, [(x, y - w / 2 + 2), (x + 6, y - w / 2 - 8)], 3, INK)
    if L.get("marker"):  # brow drawn back on with a marker: crooked and angry
        line(ctx, [(16, by + 14), (50, by - 6), (90, by - 30), (118, by - 8)], 11, "#111111")


def mouth(ctx, t, L, expr):
    my = 108
    if expr in ("smile", "grin") and max(L["teeth"], L.get("green", 0.0)) < 0.5:
        pretty_smile(ctx, my, L)
        return
    if expr in ("happy", "love", "grin"):
        ctx.move_to(-72, my - 12)
        ctx.curve_to(-50, my + 50, 50, my + 50, 72, my - 12)
        ctx.close_path()
        fs(ctx, "#5a1a22", 6)
        ctx.save()
        ctx.move_to(-72, my - 12)
        ctx.curve_to(-50, my + 50, 50, my + 50, 72, my - 12)
        ctx.close_path()
        ctx.clip()
        teeth(ctx, -62, my - 14, 124, 22, L)
        ctx.restore()
        return
    if expr in ("smile", "aah"):
        wide = 92 if expr == "smile" else 70
        top = my - 22
        bot = my + (40 if expr == "smile" else 78)
        def path():
            ctx.move_to(-wide, top)
            ctx.curve_to(-wide * 0.5, top - 8, wide * 0.5, top - 8, wide, top)
            ctx.curve_to(wide * 0.8, bot, -wide * 0.8, bot, -wide, top)
            ctx.close_path()
        path()
        fs(ctx, "#5a1a22", 6)
        ctx.save()
        path()
        ctx.clip()
        ellipse(ctx, 0, bot - 8, wide * 0.5, 22)
        src(ctx, "#e0606a")
        ctx.fill()
        ctx.rectangle(-wide, top - 20, wide * 2, 26)
        src(ctx, "#f08a9a")
        ctx.fill()
        uh = 34 if expr == "smile" else 30
        teeth(ctx, -wide * 0.82, top + 4, wide * 1.64, uh, L)
        teeth(ctx, -wide * 0.62, bot - 4, wide * 1.24, uh * 0.7, L, lower=True)
        ctx.restore()
        path()
        src(ctx, INK)
        ctx.set_line_width(6)
        ctx.stroke()
        return
    if expr in ("shock", "sneeze"):
        ellipse(ctx, 0, my + 6, 30, 38 + 3 * math.sin(t * 12))
        fs(ctx, "#5a1a22", 6)
        return
    if expr == "sad":
        ctx.move_to(-50, my + 18)
        ctx.curve_to(-25, my - 12, 25, my - 12, 50, my + 18)
        src(ctx, INK)
        ctx.set_line_width(7)
        ctx.stroke()
        return
    if expr == "proud":
        ctx.move_to(-55, my - 4)
        ctx.curve_to(-25, my + 24, 30, my + 24, 58, my - 8)
        src(ctx, INK)
        ctx.set_line_width(7)
        ctx.stroke()
        return
    if expr in ("meh", "determined", "sly") and max(L["teeth"], L.get("green", 0.0)) < 0.5:
        ctx.move_to(-48, my - 2)  # nice teeth now: a calm closed smile
        ctx.curve_to(-22, my + 18, 24, my + 18, 50, my - 4)
        src(ctx, INK)
        ctx.set_line_width(7)
        ctx.stroke()
        return
    # meh / determined: crooked open mouth with bad teeth
    h = 34 if expr == "meh" else 26
    ctx.save()
    ctx.translate(0, my)
    ctx.rotate(-0.06)
    rrect(ctx, -58, -h / 2, 116, h, 10)
    fs(ctx, "#5a1a22", 6)
    rrect(ctx, -58, -h / 2, 116, h, 10)
    ctx.clip()
    teeth(ctx, -54, -h / 2, 108, h * 0.62, L)
    ctx.restore()
    if L["drool"] > 0 and expr == "meh":
        d = (t * 0.6) % 1
        ctx.move_to(40, my + 10)
        ctx.curve_to(44, my + 30, 36, my + 40 + 40 * d, 44, my + 46 + 46 * d)
        src(ctx, "#bfe3ff", 0.9)
        ctx.set_line_width(7)
        ctx.stroke()
        circle(ctx, 44, my + 50 + 46 * d, 7)
        src(ctx, "#bfe3ff", 0.9)
        ctx.fill()


def tooth_color(L, i):
    bad, green = L["teeth"], L.get("green", 0.0)
    c = mix("#ffffff", "#e8d36a", bad * (0.6 + 0.4 * ((i * 37) % 3) / 2))
    c = mix(c, "#8fbf3a", green * (0.75 + 0.25 * ((i * 53) % 3) / 2))
    if bad > 0.5 and green < 0.5 and i == 3:
        c = "#7a5a3a"
    if green > 0.5 and i == 2:
        c = "#4f7a22"
    return c


def _tooth(ctx, cx, top, tw, th, rot, lower=False, rr=0.38):
    """One tooth: flat at the gum, rounded at the biting edge."""
    ctx.save()
    ctx.translate(cx, top)
    ctx.rotate(rot)
    if lower:
        ctx.scale(1, -1)
    r = min(tw * rr, th * 0.9)
    ctx.move_to(-tw / 2, -6)
    ctx.line_to(-tw / 2, th - r)
    ctx.curve_to(-tw / 2, th, -tw / 2 + r * 0.3, th, -tw / 2 + r, th)
    ctx.line_to(tw / 2 - r, th)
    ctx.curve_to(tw / 2 - r * 0.3, th, tw / 2, th, tw / 2, th - r)
    ctx.line_to(tw / 2, -6)
    ctx.close_path()
    ctx.restore()


SMILES = {
    # The user picked C ("tierna") exactly as in the options picture, with a soft grey outline instead of black.
    "c": dict(wide=86, bot=44, lift=16, up=(72, 22), lo=(58, 18), gap=8, rr=0.55, n=8),
}
TOOTH_LINE = "#a89a98"  # soft outline for the nice teeth


def _neat_row(ctx, half, ytop, h, n, lower, lift, rr, L):
    ws = [1.0 + 0.08 * (1 - abs((i + 0.5) / n * 2 - 1)) for i in range(n)]  # middle a touch wider
    tot = sum(ws)
    x = -half
    for i, k in enumerate(ws):
        tw = 2 * half * k / tot
        cx = x + tw / 2
        u = cx / half
        dy = -lift * u * u if not lower else -lift * 0.6 * u * u
        th = h * (1 - 0.12 * u * u)
        _tooth(ctx, cx, ytop + dy, tw - 1.5, th, 0.0, lower, rr)
        fs(ctx, tooth_color(L, i), 2.5, stroke=TOOTH_LINE)
        ctx.save()
        _tooth(ctx, cx, ytop + dy, tw - 1.5, th, 0.0, lower, rr)
        ctx.clip()
        ctx.rectangle(cx - tw / 2, ytop + dy + (th * 0.6 if not lower else -th), tw, th * 0.4)
        src(ctx, "#cfd9e6", 0.6)
        ctx.fill()
        ctx.restore()
        if not lower and abs(u) < 0.3:
            line(ctx, [(cx - tw * 0.18, ytop + dy + th * 0.15), (cx - tw * 0.18, ytop + dy + th * 0.5)], tw * 0.14,
                 "#bfe3ff", 0.9)
        if L.get("braces"):
            yy = ytop + dy + (th * 0.5 if not lower else -th * 0.5)
            rrect(ctx, cx - tw * 0.22, yy - tw * 0.2, tw * 0.44, tw * 0.4, 3)
            fs(ctx, "#c9d3dc", 2.5)
        x += tw


def pretty_smile(ctx, my, L):
    """Wide sweet smile with straight upper AND lower teeth (style C)."""
    S = SMILES["c"]
    wide, lift = S["wide"], S["lift"]
    top, bot = my - 22, my + S["bot"]

    def path():
        ctx.move_to(-wide, top - lift)
        ctx.curve_to(-wide * 0.5, top + lift * 0.5, wide * 0.5, top + lift * 0.5, wide, top - lift)
        ctx.curve_to(wide * 0.8, bot, -wide * 0.8, bot, -wide, top - lift)
        ctx.close_path()
    path()
    fs(ctx, "#5a1a22", 6)
    ctx.save()
    path()
    ctx.clip()
    ellipse(ctx, 0, bot - 6, wide * 0.45, 18)
    src(ctx, "#e0606a")
    ctx.fill()
    uh, lh = S["up"][1], S["lo"][1]
    _neat_row(ctx, S["up"][0], top - 2, uh, S["n"], False, lift, S["rr"], L)
    lo_bottom = top - 2 + uh + S["gap"] + lh
    _neat_row(ctx, S["lo"][0], lo_bottom, lh, S["n"], True, lift, S["rr"], L)
    if L.get("braces"):
        line(ctx, [(-S["up"][0], top - 2 + uh * 0.5), (S["up"][0], top - 2 + uh * 0.5)], 3.5, "#8a96a3")
    ctx.restore()
    path()
    src(ctx, INK)
    ctx.set_line_width(6)
    ctx.stroke()

def teeth(ctx, x, y, w, h, L, lower=False, n=6):
    """A row of teeth from (x, y) w wide, h tall. L['teeth'] yellow, L['green'] green, both = crooked;
    low values = straight, even, white teeth with a shine. L['braces'] adds brackets and a wire."""
    crook = max(L["teeth"], L.get("green", 0.0))
    # widths: big front teeth, smaller to the sides
    neat = crook < 0.5
    if neat:  # straight, even row of smaller teeth (front two only a touch wider)
        ws = [0.9, 0.95, 1.0, 1.08, 1.08, 1.0, 0.95, 0.9]
    else:
        ws = [0.8, 1.0, 1.35, 1.35, 1.0, 0.8][:n] if n == 6 else [1.0] * n
    tot = sum(ws)
    front = (3, 4) if neat else (2, 3)
    cx = x
    for i, k in enumerate(ws):
        tw = w * k / tot
        if neat:
            rot, dy, gap = 0.0, 0.0, 0.0
            th = h * 0.72 * (0.9 if i in (0, len(ws) - 1) else 1.0)
        else:
            jit = ((i * 7919) % 5 - 2) / 2.0
            rot = crook * 0.16 * jit
            dy = crook * h * 0.18 * ((i * 31) % 3 - 1)
            th = h * (1.0 if 1 < i < 4 else 0.86) * (1 - crook * 0.12 * ((i * 13) % 2))
            gap = crook * tw * 0.12
        _tooth(ctx, cx + tw / 2, y + (dy if not lower else -dy), tw - gap - 1, th, rot, lower)
        fs(ctx, tooth_color(L, i), 3)
        if crook < 0.5:  # soft shade at the biting edge gives each tooth its shape
            ctx.save()
            _tooth(ctx, cx + tw / 2, y + (dy if not lower else -dy), tw - gap - 1, th, rot, lower)
            ctx.clip()
            ctx.rectangle(cx, y + (th * 0.62 if not lower else -th), tw, th * 0.4)
            src(ctx, "#cfd9e6", 0.7 * (1 - crook * 2))
            ctx.fill()
            ctx.rectangle(cx + tw * 0.72, y - th, tw * 0.3, th * 2)
            src(ctx, "#dfe6ee", 0.6 * (1 - crook * 2))
            ctx.fill()
            ctx.restore()
        if L.get("green", 0) > 0.4:  # plaque blotches
            for j in range(2):
                circle(ctx, cx + tw * (0.3 + 0.4 * j), y + (th * 0.6 if not lower else -th * 0.6), tw * 0.13)
                src(ctx, "#3f6a1a", 0.8 * L["green"])
                ctx.fill()
        if crook < 0.35 and not lower and i in front:  # shine
            line(ctx, [(cx + tw * 0.3, y + th * 0.15), (cx + tw * 0.3, y + th * 0.5)], tw * 0.14, "#bfe3ff",
                 0.9 * (1 - crook / 0.35))
        if L.get("braces"):
            yy = y + (th * 0.5 if not lower else -th * 0.5)
            rrect(ctx, cx + tw / 2 - tw * 0.22, yy - tw * 0.2, tw * 0.44, tw * 0.4, 3)
            fs(ctx, "#c9d3dc", 2.5)
        cx += tw
    if L.get("braces"):
        yy = y + (h * 0.5 if not lower else -h * 0.5)
        line(ctx, [(x + 2, yy), (x + w - 2, yy)], 3.5, "#8a96a3")


# ---------------------------------------------------------------- Luna

LUNA_SKIN = "#fbd9c0"
LUNA_SKIN_D = "#f0b99a"
LUNA_HAIR = "#7a4424"
LUNA_HAIR_D = "#552d16"
LUNA_HAIR_L = "#a8673a"
LUNA_DRESS = "#e8325f"
LUNA_DRESS_D = "#b81f48"


def luna(ctx, x, y, s, t, expr="smile", pose="idle", look_at=(0, 0), extra=None):
    """Luna: chestnut wavy hair, natural look (soft eyes, freckles, no heavy make-up), red dress."""
    extra = extra or {}
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    run = pose == "run"
    walk = pose == "walk"
    ph = t * (11 if run else 6)
    if not extra.get("no_shadow"):
        ground_shadow(ctx, 0, -4, 170, 26 if run else 0)
    if run:
        ctx.translate(0, -abs(math.sin(ph)) * 26)
        ctx.rotate(extra.get("lean", 0.12))
    elif walk:
        ctx.translate(0, -abs(math.sin(ph)) * 10)
    breathe = wob(t, 0.5, 1.0)
    hy = -720 + breathe * 1.5
    # long wavy hair (behind)
    sway = wob(t, 0.45, 10) + (wob(t, 2.2, 18) if (run or walk) else 0)
    back_pts = [(-118, hy - 80), (-160, hy + 10), (-176 + sway * 0.4, hy + 120), (-196 + sway, hy + 230),
                (-178 + sway, hy + 330), (-200 + sway, hy + 400), (-140 + sway, hy + 430), (-110 + sway, hy + 380),
                (-70, hy + 260), (70, hy + 260), (110 + sway, hy + 380), (140 + sway, hy + 430),
                (200 + sway, hy + 400), (178 + sway, hy + 330), (196 + sway, hy + 230), (176 + sway * 0.4, hy + 120),
                (160, hy + 10), (118, hy - 80), (0, hy - 140)]
    smooth(ctx, back_pts)
    fs(ctx, LUNA_HAIR)
    shade(ctx, lambda: smooth(ctx, back_pts), "#2a1208", size=(380, 520), alpha=0.25)
    for side in (-1, 1):  # wave lines
        for k in range(3):
            ox = side * (130 + k * 18) + sway * 0.6
            ctx.move_to(ox, hy + 60 + k * 30)
            ctx.curve_to(ox + side * 30, hy + 150 + k * 30, ox - side * 25, hy + 230 + k * 30, ox + side * 10,
                         hy + 330 + k * 20)
            src(ctx, LUNA_HAIR_D, 0.8)
            ctx.set_line_width(5)
            ctx.stroke()
    # legs
    for side in (-1, 1):
        sw = math.sin(ph + (0 if side < 0 else math.pi))
        fx = side * 28 + (sw * 70 if run else sw * 25 if walk else 0)
        fy = -max(0, sw) * (60 if run else 18 if walk else 0)
        limb(ctx, [(side * 30, -300), (fx, -30 + fy)], 28, LUNA_SKIN)
        # heels
        smooth(ctx, [(fx - 16, -20 + fy), (fx + side * 30, -26 + fy), (fx + side * 34, -8 + fy), (fx - 14, -6 + fy)])
        fs(ctx, LUNA_DRESS_D, 5)
    # dress
    flare = 158 + (wob(t, 1.5, 10) if (run or walk) else wob(t, 0.4, 3))
    smooth(ctx, [(-60, -575), (-66, -480), (-flare, -250), (-flare * 0.5, -236), (0, -244), (flare * 0.5, -236),
                 (flare, -250), (66, -480), (60, -575), (0, -548)])
    fs(ctx, LUNA_DRESS)
    dress_pts = [(-60, -575), (-66, -480), (-flare, -250), (-flare * 0.5, -236), (0, -244), (flare * 0.5, -236),
                 (flare, -250), (66, -480), (60, -575), (0, -548)]
    shade(ctx, lambda: smooth(ctx, dress_pts), "#4a0a20", size=(2 * flare, 330), alpha=0.25)
    if extra.get("stain"):  # chocolate milk all over the dress
        k = extra["stain"]
        for sx, sy, r in ((-20, -500, 40), (30, -440, 52), (-40, -380, 34), (20, -330, 44), (50, -520, 22),
                          (-10, -280, 26)):
            smooth(ctx, [(sx - r * k, sy), (sx - r * 0.3 * k, sy - r * 0.8 * k), (sx + r * 0.6 * k, sy - r * 0.6 * k),
                         (sx + r * k, sy + r * 0.2 * k), (sx + r * 0.2 * k, sy + r * 0.9 * k), (sx - r * 0.7 * k, sy + r * 0.6 * k)])
            src(ctx, "#7a4a2a", 0.9)
            ctx.fill()
        for i in range(4):  # drips
            dx = -40 + i * 28
            line(ctx, [(dx, -300), (dx, -300 + 40 * k + 15 * (i % 2))], 10, "#7a4a2a", 0.9)
    for fx_ in (-60, 0, 60):  # soft folds
        ctx.move_to(fx_ * 0.4, -470)
        ctx.curve_to(fx_ * 0.8, -400, fx_ * 1.3, -330, fx_ * 1.7, -255)
        src(ctx, "#4a0a20", 0.18)
        ctx.set_line_width(6)
        ctx.stroke()
    for k, (sx, sy) in enumerate([(-80, -330), (40, -300), (100, -380), (-30, -400), (-110, -280), (10, -360)]):
        star(ctx, sx, sy, 9 + 5 * (0.5 + 0.5 * math.sin(t * 5 + k * 1.3)))
        src(ctx, "#ffffff", 0.9)
        ctx.fill()
    ctx.move_to(-66, -480)
    ctx.curve_to(-20, -462, 20, -462, 66, -480)
    src(ctx, LUNA_DRESS_D)
    ctx.set_line_width(8)
    ctx.stroke()
    # arms
    hands = _luna_hands(pose, t, extra)
    for side in (-1, 1):
        sh = (side * 66, -560)
        hd = hands[side]
        bend = side if pose in ("nose", "wave", "hair", "chin") and side > 0 else -side
        el = ik(sh, hd, 118, 108, bend=bend)
        limb(ctx, [sh, el, hd], 22, LUNA_SKIN)
        circle(ctx, hd[0], hd[1], 17)
        fs(ctx, LUNA_SKIN, 5)
    # neck + necklace
    rrect(ctx, -18, hy + 90, 36, 70, 10)
    fs(ctx, LUNA_SKIN, 5)
    ctx.arc(0, hy + 120, 34, 0.2 * math.pi, 0.8 * math.pi)
    src(ctx, "#ffd23f")
    ctx.set_line_width(4)
    ctx.stroke()
    circle(ctx, 0, hy + 154, 7)
    fs(ctx, "#8fe3ff", 3)
    # head
    ctx.save()
    ctx.translate(0, hy)
    ctx.rotate(extra.get("tilt", 0.0))
    for side in (-1, 1):
        ellipse(ctx, side * 92, 14, 16, 24)
        fs(ctx, LUNA_SKIN, 5)
        circle(ctx, side * 94, 48, 9)
        fs(ctx, "#ffd23f", 3)
    green = 0.35 if expr == "disgust" else 0.0
    smooth(ctx, [(-98, -20), (-95, 48), (-70, 100), (-28, 124), (28, 124), (70, 100), (95, 48), (98, -20),
                 (76, -96), (0, -120), (-76, -96)])
    fs(ctx, mix(LUNA_SKIN, "#a8d88a", green))
    shade(ctx, lambda: smooth(ctx, [(-98, -20), (-95, 48), (-70, 100), (-28, 124), (28, 124), (70, 100), (95, 48),
                                    (98, -20), (76, -96), (0, -120), (-76, -96)]), "#a0502a", size=(200, 244),
          alpha=0.14)
    luna_face(ctx, t, expr, look_at, extra)
    # bangs: big side-swept wave
    smooth(ctx, [(-104, 30), (-118, -50), (-84, -120), (-10, -142), (70, -128), (112, -80), (110, 0), (96, -54),
                 (60, -86), (10, -80), (-40, -58), (-78, -20)])
    fs(ctx, LUNA_HAIR)
    smooth(ctx, [(-60, -112), (0, -132), (50, -122), (-4, -112)])
    src(ctx, LUNA_HAIR_L)
    ctx.fill()
    # little red flower clip
    for k in range(5):
        a = k * 2 * math.pi / 5 + t * 0.3
        circle(ctx, 84 + 11 * math.cos(a), -82 + 11 * math.sin(a), 9)
        fs(ctx, "#fff6ea", 3)
    circle(ctx, 84, -82, 6)
    fs(ctx, "#ffd23f", 3)
    ctx.restore()
    ctx.restore()


def _luna_hands(pose, t, extra):
    h = {-1: (-96, -340 + wob(t, 0.5, 4)), 1: (96, -340 - wob(t, 0.5, 4))}
    if pose == "nose":
        h[1] = (8, -682)
        h[-1] = (-108, -340)
    elif pose in ("run", "walk"):
        k = 11 if pose == "run" else 6
        a = 80 if pose == "run" else 35
        h = {-1: (-90 + a * math.sin(t * k), -345), 1: (90 - a * math.sin(t * k), -345)}
    elif pose == "wave":
        h[1] = (190 + wob(t, 2.2, 22), -780)
    elif pose == "hair":
        h[1] = (130, -790 + wob(t, 1.2, 15))
    elif pose == "hips":
        h = {-1: (-112, -470), 1: (112, -470)}
    elif pose == "chin":
        h[1] = (34, -620)
    return h


FRECKLES = [(-58, 40), (-48, 50), (-66, 52), (-40, 42), (58, 40), (48, 50), (66, 52), (40, 42), (-8, 38), (8, 40)]


def almond(ctx, ex, ey, w, up, down, side):
    """Soft almond eye shape (outer corner a little higher)."""
    ctx.move_to(ex - side * w, ey + 4)
    ctx.curve_to(ex - side * w * 0.5, ey - up, ex + side * w * 0.5, ey - up, ex + side * w, ey - 4)
    ctx.curve_to(ex + side * w * 0.5, ey + down, ex - side * w * 0.5, ey + down, ex - side * w, ey + 4)
    ctx.close_path()


def luna_face(ctx, t, expr, look_at, extra):
    blink = (t % 4.3) < 0.12
    lx, ly = look_at
    for side in (-1, 1):
        ex, ey = side * 40, 10
        if expr == "wink" and side < 0:
            ctx.move_to(ex - 26, ey + 2)
            ctx.curve_to(ex - 10, ey - 16, ex + 10, ey - 16, ex + 26, ey + 2)
            src(ctx, INK)
            ctx.set_line_width(6)
            ctx.stroke()
            line(ctx, [(ex - 26, ey + 2), (ex - 34, ey - 4)], 4)
        elif expr == "disgust" or blink:
            ctx.move_to(ex - 24, ey - (6 if expr == "disgust" and side < 0 else 0))
            ctx.curve_to(ex - 10, ey + 9, ex + 10, ey + 9, ex + 24, ey + (6 if expr == "disgust" and side < 0 else 0))
            src(ctx, INK)
            ctx.set_line_width(5)
            ctx.stroke()
        else:
            up, down = (34, 26) if expr == "shock" else ((20, 17) if expr == "angry" else (27, 19))
            almond(ctx, ex, ey, 27, up, down, side)
            src(ctx, "#ffffff")
            ctx.fill()
            ctx.save()
            almond(ctx, ex, ey, 27, up, down, side)
            ctx.clip()
            ix, iy = ex + lx * 6, ey + 2 + ly * 4
            circle(ctx, ix, iy, 17)
            src(ctx, "#6a4426")
            ctx.fill()
            circle(ctx, ix, iy + 4, 11)
            src(ctx, "#9c6a38")
            ctx.fill()
            circle(ctx, ix, iy, 7.5)
            src(ctx, "#1f140c")
            ctx.fill()
            circle(ctx, ix - 6, iy - 6, 5.5)
            src(ctx, "#ffffff")
            ctx.fill()
            circle(ctx, ix + 5, iy + 6, 2.5)
            src(ctx, "#ffffff")
            ctx.fill()
            ctx.restore()
            # soft lid line, tiny natural flick
            ctx.move_to(ex - side * 28, ey + 4)
            ctx.curve_to(ex - side * 14, ey - up, ex + side * 14, ey - up, ex + side * 29, ey - 5)
            src(ctx, INK)
            ctx.set_line_width(5.5)
            ctx.stroke()
            line(ctx, [(ex + side * 27, ey - 6), (ex + side * 35, ey - 11)], 3.5)
            ctx.move_to(ex - side * 22, ey + 10)
            ctx.curve_to(ex - side * 8, ey + down - 2, ex + side * 10, ey + down - 2, ex + side * 22, ey + 6)
            src(ctx, INK, 0.35)
            ctx.set_line_width(2.5)
            ctx.stroke()
        # natural brows
        by = -36 - (10 if expr == "shock" else 0)
        tilt = 8 if expr == "disgust" else 0
        if expr == "angry":  # hurt and angry: inner ends pulled down, a tear in each eye
            ctx.move_to(ex - side * 24, by + 16)
            ctx.curve_to(ex - side * 8, by + 6, ex + side * 8, by - 4, ex + side * 26, by - 6)
            src(ctx, "#5a3420")
            ctx.set_line_width(7)
            ctx.stroke()
            d = (t * 0.8 + (side > 0) * 0.5) % 1
            ellipse(ctx, ex + side * 14, ey + 26 + 40 * d, 6, 9)
            fs(ctx, "#8fd8ff", 2.5, alpha=1 - d)
            continue
        ctx.move_to(ex - side * 24, by + 6 + (tilt if side > 0 else -tilt) * side * side)
        ctx.curve_to(ex - side * 8, by - 4, ex + side * 8, by - 6, ex + side * 26, by + 2 - tilt)
        src(ctx, "#5a3420")
        ctx.set_line_width(7)
        ctx.stroke()
    # soft peach blush + freckles
    for side in (-1, 1):
        ellipse(ctx, side * 58, 54, 22, 12)
        src(ctx, "#ff9b8a", 0.35 if expr not in ("love", "wink") else 0.75)
        ctx.fill()
    src(ctx, "#c98a62", 0.55)
    for fx, fy in FRECKLES:
        circle(ctx, fx, fy, 2.4)
        ctx.fill()
    # small natural nose
    ctx.move_to(4, 30)
    ctx.curve_to(8, 46, 10, 54, 2, 58)
    src(ctx, LUNA_SKIN_D)
    ctx.set_line_width(4)
    ctx.stroke()
    if expr == "disgust":
        ctx.move_to(-24, 86)
        ctx.curve_to(-12, 78, -4, 94, 6, 84)
        ctx.curve_to(14, 78, 20, 90, 26, 84)
        src(ctx, INK)
        ctx.set_line_width(5)
        ctx.stroke()
    elif expr == "shock":
        ellipse(ctx, 0, 88, 13, 16)
        fs(ctx, "#a8434e", 4)
    elif expr == "angry":
        ctx.move_to(-22, 92)
        ctx.curve_to(-10, 80, 10, 80, 22, 92)
        src(ctx, INK)
        ctx.set_line_width(5)
        ctx.stroke()
    else:
        # natural soft smile: thin rosy lips
        ctx.move_to(-24, 80)
        ctx.curve_to(-10, 92, 10, 92, 24, 80)
        ctx.curve_to(12, 100, -12, 100, -24, 80)
        ctx.close_path()
        src(ctx, "#d9827e")
        ctx.fill()
        ctx.move_to(-26, 79)
        ctx.curve_to(-10, 92, 10, 92, 26, 79)
        src(ctx, "#7a3a32")
        ctx.set_line_width(4)
        ctx.stroke()


# ---------------------------------------------------------------- Bruno (the gym show-off)

BRUNO_SKIN = "#d9935f"
BRUNO_HAIR = "#1d1a22"
BRUNO_TOP = "#2f7bd6"


def bruno(ctx, x, y, s, t, expr="smug", pose="idle", look_at=(0, 0), extra=None):
    extra = extra or {}
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    if not extra.get("no_shadow"):
        ground_shadow(ctx, 0, -4, 230)
    laugh = expr == "laugh"
    bounce = abs(math.sin(t * 14)) * 10 if laugh else 0
    ctx.translate(0, -bounce)
    breathe = wob(t, 0.5, 1.2)
    # legs
    for side in (-1, 1):
        limb(ctx, [(side * 58, -280), (side * 64, -34)], 60, BRUNO_SKIN)
        ellipse(ctx, side * 70, -16, 54, 24)
        fs(ctx, "#f4f4f4")
        line(ctx, [(side * 70 - 30, -22), (side * 70 + 24, -26)], 5, BRUNO_TOP)
    # shorts
    def shorts():
        rrect(ctx, -128, -360, 256, 120, 24)
    shorts()
    fs(ctx, "#4a4a55")
    shade(ctx, shorts, "#000000", size=(256, 120), alpha=0.2)
    # V torso
    pts = [(-200, -625), (-182, -520), (-120, -400), (-112, -340), (0, -330), (112, -340), (120, -400), (182, -520),
           (200, -625), (0, -650)]
    ctx.save()
    ctx.translate(0, -480)
    ctx.scale(1 + breathe * 0.015, 1 + breathe * 0.015)
    ctx.translate(0, 480)
    smooth(ctx, pts)
    fs(ctx, BRUNO_SKIN)
    # tank top
    tank = [(-118, -620), (-150, -540), (-118, -400), (-112, -340), (0, -332), (112, -340), (118, -400),
            (150, -540), (118, -620), (60, -600), (0, -560), (-60, -600)]
    smooth(ctx, tank)
    fs(ctx, BRUNO_TOP)
    shade(ctx, lambda: smooth(ctx, tank), "#06203f", size=(300, 290), alpha=0.25)
    for side in (-1, 1):  # pecs + abs hint
        ctx.move_to(side * 10, -520)
        ctx.curve_to(side * 50, -500, side * 90, -505, side * 110, -530)
        src(ctx, INK, 0.45)
        ctx.set_line_width(5)
        ctx.stroke()
    draw_logo = True
    if draw_logo:
        star(ctx, 0, -460, 24)
        fs(ctx, "#ffd23f", 4)
    ctx.restore()
    # arms
    hands = _bruno_hands(pose, t, extra)
    for side in (-1, 1):
        sh = (side * 182, -590)
        hd = hands[side]
        bend = side if pose in ("flex", "point_up") or (pose == "laugh" and side > 0) else -side
        el = ik(sh, hd, 128, 118, bend=bend)
        mx, my = (sh[0] + el[0]) / 2, (sh[1] + el[1]) / 2
        ang = math.atan2(el[1] - sh[1], el[0] - sh[0])
        nx, ny = -math.sin(ang), math.cos(ang)
        if ny > 0:
            nx, ny = -nx, -ny
        bulge = 20 if pose == "flex" else 8
        ctx.save()
        ctx.translate(mx + nx * bulge, my + ny * bulge)
        ctx.rotate(ang)
        ellipse(ctx, 0, 0, 52, 34 if pose != "flex" else 40)
        ctx.restore()
        fs(ctx, BRUNO_SKIN, 6)
        limb(ctx, [sh, el, hd], 60, BRUNO_SKIN)
        ctx.save()
        ctx.translate(mx + nx * bulge, my + ny * bulge)
        ctx.rotate(ang)
        ellipse(ctx, 0, 0, 46, 28 if pose != "flex" else 34)
        ctx.restore()
        src(ctx, BRUNO_SKIN)
        ctx.fill()
        ellipse(ctx, side * 178, -598, 46, 40)
        fs(ctx, BRUNO_SKIN)
        circle(ctx, hd[0], hd[1], 32)
        fs(ctx, BRUNO_SKIN)
    if extra.get("shake"):
        hx, hy = hands[1]
        shake_cup(ctx, hx, hy - 50, 1.1)
    # neck + head
    rrect(ctx, -52, -700, 104, 80, 20)
    fs(ctx, BRUNO_SKIN)
    hy = -770 + breathe
    ctx.save()
    ctx.translate(0, hy)
    ctx.rotate(-0.12 if laugh else extra.get("tilt", 0.0))
    for side in (-1, 1):
        ellipse(ctx, side * 100, 12, 18, 26)
        fs(ctx, BRUNO_SKIN, 6)

    def face():
        smooth(ctx, [(-100, -40), (-100, 50), (-82, 104), (-40, 122), (40, 122), (82, 104), (100, 50), (100, -40),
                     (70, -110), (0, -124), (-70, -110)])
    face()
    fs(ctx, BRUNO_SKIN)
    shade(ctx, face, "#6a3010", size=(200, 246), alpha=0.18)
    # quiff
    smooth(ctx, [(-104, -20), (-110, -90), (-70, -140), (0, -168), (60, -196), (110, -150), (108, -60), (90, -96),
                 (40, -110), (-20, -100), (-70, -80)])
    fs(ctx, BRUNO_HAIR)
    smooth(ctx, [(-20, -150), (40, -178), (80, -160), (30, -150)])
    src(ctx, "#ffffff", 0.35)
    ctx.fill()
    if extra.get("pimple"):
        bs = extra["pimple"]
        circle(ctx, 0, -92, 42 * bs)
        src(ctx, "#f08a7a", 0.5)
        ctx.fill()
        circle(ctx, 0, -92, 29 * bs)
        fs(ctx, "#e5403a", 5)
        circle(ctx, -8 * bs, -101, 9 * bs)
        src(ctx, "#fff7e8")
        ctx.fill()
        for side in (-1, 1):
            circle(ctx, side * 10 * bs, -90, 4 * bs)
            src(ctx, INK)
            ctx.fill()
    # brows (thick, confident)
    for side in (-1, 1):
        up = extra.get("brow_up", 0.0) * 20 if side > 0 else 0.0
        tw = extra.get("twitch", 0.0) * 8 * math.sin(t * 60 + side)
        line(ctx, [(side * 22, -40 + (6 if expr in ("smug", "laugh") else 0) - up + tw), (side * 68, -48 - up * 1.2 - tw)],
             13, BRUNO_HAIR)
    # eyes
    lx, ly = look_at
    for side in (-1, 1):
        ex, ey = side * 44, -8
        if laugh:
            ctx.arc(ex, ey + 8, 18, 1.15 * math.pi, 1.85 * math.pi)
            src(ctx, INK)
            ctx.set_line_width(7)
            ctx.stroke()
            continue
        ry = 22 if expr in ("shock", "spit") else 13
        ellipse(ctx, ex, ey, 22, ry)
        fs(ctx, "#ffffff", 5)
        circle(ctx, ex + lx * 6, ey + ly * 3, 8 if expr not in ("shock", "spit") else 6)
        src(ctx, INK)
        ctx.fill()
        if expr == "smug":
            line(ctx, [(ex - 24, ey - 6), (ex + 24, ey - 6)], 6)
    if extra.get("blind"):  # dazzled: squeezed eyes with little tears (drawn over the open eyes)
        for side in (-1, 1):
            ex, ey = side * 44, -8
            ellipse(ctx, ex, ey, 26, 24)
            src(ctx, BRUNO_SKIN)
            ctx.fill()
            line(ctx, [(ex - 20 * side, ey - 10), (ex + 8 * side, ey), (ex - 20 * side, ey + 10)], 6)
            d = (t * 1.3 + (side > 0) * 0.5) % 1
            ellipse(ctx, ex + side * 26, ey + 22 + 50 * d, 7, 10)
            fs(ctx, "#8fd8ff", 3, alpha=1 - d)
    if extra.get("beard"):  # a bushy beard (a bird can nest in it)
        b = extra["beard"]
        ctx.move_to(-98, 20)
        ctx.curve_to(-110, 120 + 60 * b, -60, 170 + 90 * b, 0, 175 + 100 * b)
        ctx.curve_to(60, 170 + 90 * b, 110, 120 + 60 * b, 98, 20)
        ctx.curve_to(70, 60, 40, 60, 0, 58)
        ctx.curve_to(-40, 60, -70, 60, -98, 20)
        fs(ctx, "#2a1d15", 6)
        rnd = random.Random(4)
        for _ in range(40):
            x, y = rnd.uniform(-80, 80), rnd.uniform(70, 150 + 90 * b)
            line(ctx, [(x, y), (x + rnd.uniform(-6, 6), y + 18)], 3, "#4a3528")
        ellipse(ctx, 0, 92, 40, 16)  # mouth hole
        src(ctx, "#5a1a1a")
        ctx.fill()
    # nose + jaw dimple
    line(ctx, [(0, 10), (-8, 42), (6, 46)], 5)
    line(ctx, [(0, 104), (0, 116)], 4, INK, 0.6)
    # mouth
    if laugh:
        ctx.move_to(-48, 66)
        ctx.curve_to(-30, 120, 30, 120, 48, 66)
        ctx.close_path()
        fs(ctx, "#5a1a22", 6)
        ctx.rectangle(-40, 66, 80, 16)
        fs(ctx, "#ffffff", 3)
    elif expr == "spit":
        ellipse(ctx, 0, 84, 22, 26)
        fs(ctx, "#5a1a22", 6)
    elif expr == "shock":
        ellipse(ctx, 0, 84, 16, 22)
        fs(ctx, "#5a1a22", 6)
    else:  # smug grin with a shining tooth
        ctx.move_to(-46, 70)
        ctx.curve_to(-20, 96, 24, 92, 50, 62)
        ctx.curve_to(20, 80, -20, 82, -46, 70)
        fs(ctx, "#ffffff" if not extra.get("yellow_teeth") else "#e8d36a", 5)
        if not extra.get("yellow_teeth"):
            star(ctx, 30, 70, 14 + 4 * math.sin(t * 8))
        src(ctx, "#ffffff")
        ctx.fill()
    if extra.get("cover_eyes"):
        for side in (-1, 1):
            ex, ey = side * 50, -12
            ellipse(ctx, ex, ey, 46, 40)
            fs(ctx, BRUNO_SKIN, 7)
            for k in range(3):
                line(ctx, [(ex - 30 + k * 22, ey - 30), (ex - 30 + k * 22, ey - 8)], 4, INK, 0.6)
    ctx.restore()
    ctx.restore()


def _bruno_hands(pose, t, extra):
    h = {-1: (-230, -380 + wob(t, 0.5, 4)), 1: (230, -380 - wob(t, 0.5, 4))}
    if pose == "flex":
        h = {-1: (-245, -770 + wob(t, 1.6, 8)), 1: (245, -770 - wob(t, 1.6, 8))}
    elif pose == "laugh":
        h = {-1: (-60, -420), 1: (240, -700 + wob(t, 3, 10))}
    elif pose == "point":
        h[1] = (360, -600)
    elif pose == "drink":
        h[1] = (60, -700)
    elif pose == "hold":
        h[1] = (220, -520)
    elif pose == "eyes":  # hands up to the face (hand pads drawn over the eyes by extra cover_eyes)
        h = {-1: (-150 + wob(t, 4, 8), -820), 1: (150 - wob(t, 4, 8), -820)}
    return h


# ---------------------------------------------------------------- flies + stink + bubbles

def fly(ctx, x, y, s, t, crying=False, flip=1):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * flip, s)
    flap = abs(math.sin(t * 70))
    for side in (-1, 1):
        ctx.save()
        ctx.translate(side * 6, -10)
        ctx.rotate(side * 0.5)
        ellipse(ctx, side * 12, -10, 13, 20 * (0.4 + 0.6 * flap))
        fs(ctx, "#cdeaff", 3, alpha=0.75)
        ctx.restore()
    ellipse(ctx, 0, 0, 18, 14)
    fs(ctx, "#2a2730", 4)
    for side in (-1, 1):
        circle(ctx, 12 + side * 2, -6 + side * 5, 7)
        fs(ctx, "#e5303a", 3)
    if crying:
        d = (t * 2.0) % 1
        circle(ctx, 14, 8 + 20 * d, 5)
        src(ctx, "#6cc6ff", 1 - d)
        ctx.fill()
    ctx.restore()


def fly_swarm(ctx, cx, cy, n, t, r=220, s=1.6, crying=False, seed=0):
    for i in range(n):
        a = t * (2.4 + 0.3 * i) + i * 2.1 + seed
        x = cx + math.cos(a) * r * (0.7 + 0.3 * math.sin(i * 3.3))
        y = cy + math.sin(a * 1.3 + i) * r * 0.55
        fly(ctx, x, y, s, t + i * 0.37, crying, flip=1 if math.cos(a + 0.5) < 0 else -1)


def stink(ctx, cx, cy, t, n=4, spread=180, a=0.8, color="#8fd14f"):
    for i in range(n):
        u = (t * 0.5 + i / n) % 1
        x = cx + (i - (n - 1) / 2) * spread / max(1, n - 1)
        y = cy - u * 220
        pts = [(x + 18 * math.sin(k * 0.9 + t * 4 + i), y - k * 16) for k in range(8)]
        line(ctx, pts, 11, color, a * math.sin(u * math.pi))


def stink_cloud(ctx, cx, cy, r, t, a=0.7):
    for i in range(7):
        ang = i / 7 * 2 * math.pi + t * 0.5
        circle(ctx, cx + math.cos(ang) * r * 0.55, cy + math.sin(ang) * r * 0.35, r * 0.45)
        src(ctx, "#9be05a", a * 0.6)
        ctx.fill()


def bubbles(ctx, t, area, n=24, seed=1):
    x0, y0, x1, y1 = area
    rnd = random.Random(seed)
    for i in range(n):
        bx = rnd.uniform(x0, x1)
        sp = rnd.uniform(60, 160)
        r = rnd.uniform(18, 55)
        ph = rnd.uniform(0, 1)
        y = y1 - ((t * sp / (y1 - y0) + ph) % 1) * (y1 - y0)
        x = bx + 20 * math.sin(t * 2 + i)
        circle(ctx, x, y, r)
        fs(ctx, "#ffffff", 4, stroke="#7fc8f0", alpha=0.55)
        circle(ctx, x - r * 0.35, y - r * 0.35, r * 0.2)
        src(ctx, "#ffffff")
        ctx.fill()
