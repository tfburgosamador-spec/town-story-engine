"""GLOW UP - Día 8: "La barba" (the viewers voted BARBA). One short = one day.

The user asked for MORE jokes, like day 5 (the unibrow), the most watched one. Same recipe: an absurd
exaggeration (the beard pops balloons), home attempts that go wrong (dad's razor explodes, tape + a scream
that scares every bird), the pro fix (barbershop: foam = Santa Claus, zas zas zas), the reveal, Bruno makes a
fool of himself (a bird nests in his beard, a callback to day 5's bird), and Luna's reaction.
"""
import math
import random

from chars import UGLY, bruno, luna, tito
from episodes.ep1 import cam, comment_icon, confetti, face_cam, shake
from episodes.ep2 import vote_bars
from episodes.ep4 import chair_back, chair_front
from episodes.ep5 import bird, hand, salon, sound_waves, wax_strip
from gfx import (screen, INK, W, H, back, circle, clamp, draw_text, ease_in_out, ease_out, ellipse, fs, heart,
                 impact_star, line, poly, rrect, smooth, sparkles, speed_lines, spring, src, star, sticker)
from scenes import FLOOR, burst, calendar, hallway, hearts_rain, street

EP = 8
END_HOLD = 1.8
SPEED = 0.86
GAP = 0.4
MUSIC_GAIN = 0.14
VIGNETTE = 0.30
WARM = 0.03


def look(**kw):
    L = dict(UGLY, belly=0.0, abs=1.0, dirty=0.0, drool=0.0, flies=0, stink=0.0, outfit="tee", pimples=0.0,
             boss=0.0, teeth=0.0, green=0.0, unibrow=0.0, chin=0.0, jaw=1.0, jaw_sq=1.0, beard=1.0)
    L.update(kw)
    return L


BEARD = look()
SMOOTH = look(beard=0.0, stubble=0.0)
HEAD_Y = FLOOR - 520
MOUTH_Y = HEAD_Y + 110


# ---------------------------------------------------------------- props

def balloon(ctx, x, y, s, color="#ff4f86"):
    line(ctx, [(x, y + 110 * s), (x - 10 * s, y + 200 * s), (x + 6 * s, y + 280 * s)], 4, INK)
    ellipse(ctx, x, y, 90 * s, 110 * s)
    fs(ctx, color, 7)
    poly(ctx, [(x - 14 * s, y + 118 * s), (x + 14 * s, y + 118 * s), (x, y + 104 * s)])
    fs(ctx, color, 5)
    ellipse(ctx, x - 35 * s, y - 45 * s, 18 * s, 28 * s)
    src(ctx, "#ffffff", 0.6)
    ctx.fill()


def scraps(ctx, x, y, k, color="#ff4f86", seed=2):
    rnd = random.Random(seed)
    for _ in range(12):
        a = rnd.uniform(0, 2 * math.pi)
        r = 60 + 260 * k
        ctx.save()
        ctx.translate(x + math.cos(a) * r, y + math.sin(a) * r + 200 * k * k)
        ctx.rotate(a + k * 6)
        poly(ctx, [(-18, -8), (20, -4), (8, 12)])
        fs(ctx, color, 4, alpha=1 - k)
        ctx.restore()


def razor(ctx, x, y, s, rot, buzz=0.0, t=0.0):
    ctx.save()
    ctx.translate(x + buzz * 6 * math.sin(t * 90), y + buzz * 4 * math.cos(t * 77))
    ctx.rotate(rot)
    ctx.scale(s, s)
    rrect(ctx, -45, -40, 90, 240, 40)
    fs(ctx, "#4a4f63", 7)
    rrect(ctx, -55, -70, 110, 50, 14)
    fs(ctx, "#c7ccd8", 6)
    for i in range(6):
        line(ctx, [(-44 + i * 17, -62), (-44 + i * 17, -28)], 3, INK, 0.6)
    circle(ctx, 0, 60, 14)
    fs(ctx, "#7CE35B" if buzz < 0.8 else "#ff3b3b", 4)
    ctx.restore()


def sparks(ctx, x, y, t, n=8, seed=0):
    rnd = random.Random(int(t * 20) + seed)
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(20, 120)
        line(ctx, [(x, y), (x + math.cos(a) * r, y + math.sin(a) * r)], 5, "#ffd23f")


def smoke(ctx, x, y, t, n=6):
    for i in range(n):
        k = (t * 0.6 + i / n) % 1
        circle(ctx, x + 60 * math.sin(i * 2.1 + t), y - 300 * k, 40 + 60 * k)
        fs(ctx, "#8a8a96", 4, alpha=0.7 * (1 - k))


def foam(ctx, cx, cy, k=1.0, cut=0.0):
    """Shaving foam over Tito's lower face; cut (0..1) is how much the razor has already removed (left to right)."""
    rnd = random.Random(8)
    ctx.save()
    if cut > 0:
        ctx.rectangle(cx - 220 + 440 * cut, cy - 200, 600, 600)
        ctx.clip()
    for _ in range(34):
        x = rnd.uniform(-150, 150)
        y = rnd.uniform(-50, 120)
        if abs(x) < 50 and -10 < y < 30:
            continue  # mouth hole
        circle(ctx, cx + x, cy + y, rnd.uniform(34, 56) * k)
        fs(ctx, "#ffffff", 4)
    ctx.restore()


def santa_hat(ctx, x, y, s=1.0, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    smooth(ctx, [(-150, 0), (-60, -170), (60, -260), (170, -170), (110, -80), (150, 0)])
    fs(ctx, "#e5403a", 8)
    rrect(ctx, -170, -30, 340, 70, 35)
    fs(ctx, "#ffffff", 7)
    circle(ctx, 175 + 8 * math.sin(t * 4), -170, 40)
    fs(ctx, "#ffffff", 7)
    ctx.restore()


def blade(ctx, x, y, s, rot):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    rrect(ctx, -20, 0, 40, 200, 14)
    fs(ctx, "#6b3a1a", 7)
    poly(ctx, [(-24, 0), (24, 0), (34, -170), (-10, -190)])
    fs(ctx, "#dfe6f2", 7)
    line(ctx, [(28, -20), (34, -165)], 4, "#ffffff")
    ctx.restore()


def nest(ctx, x, y, s, t):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ellipse(ctx, 0, 0, 110, 45)
    fs(ctx, "#a8743a", 7)
    rnd = random.Random(3)
    for _ in range(18):
        a = rnd.uniform(0, math.pi)
        line(ctx, [(math.cos(a) * 100, -math.sin(a) * 10), (math.cos(a + 0.8) * 110, math.sin(a) * 30)], 4,
             "#6b4a22")
    for ex in (-30, 10, 45):
        ellipse(ctx, ex, -20, 22, 28)
        fs(ctx, "#eef6ff", 5)
    ctx.restore()


# ---------------------------------------------------------------- shots

def s_votes(ctx, lt, d, t):
    vote_bars(ctx, lt * 1.2, t, ["OJERAS", "BARBA", "ROPA"], [0.24, 0.51, 0.25],
              ["#8fd3ff", "#c8a27a", "#c9a6ff"], win=1)


def s_beard_wins(ctx, lt, d, t):
    burst(ctx, t, "#e0c8a8", "#c8a27a", spin=0.4)
    face_cam(ctx, lt, d, 2.3, dy=130)
    tito(ctx, 540, FLOOR, 1.0, t, look=BEARD, expr="shock")
    screen(ctx)
    sticker(ctx, "LA BARBA", 540, 330, lt - 0.3, "#8a5a3a", fg="#ffffff", size=130, rot=-0.05)


def s_day8(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.25)
    cam(ctx, lt, d, 540, 1050, 1.0, 1.05)
    tito(ctx, 540, FLOOR + 100, 1.0, t, look=BEARD, expr="determined", pose="fist", look_at=(0.3, -0.2))
    screen(ctx)
    calendar(ctx, 300, 560, 0.62, 8, lt)
    sticker(ctx, "FALTAN 2 DÍAS", 700, 470, lt - 0.4, "#ff4f86", fg="#ffffff", size=78, rot=0.05)


def s_balloon(ctx, lt, d, t):
    burst(ctx, t, "#c8f0ff", "#a6e3ff", spin=0.3)
    pop = 0.55 * d
    shake(ctx, lt - pop, 14, 0.25)
    face_cam(ctx, lt, d, 1.8, dy=120, kick=0.04)
    tito(ctx, 540, FLOOR, 1.0, t, look=BEARD, expr="happy" if lt < pop else "shock")
    if lt < pop:
        u = ease_in_out(clamp(lt / pop))
        balloon(ctx, 980 - 300 * u, MOUTH_Y - 20 * u, 1.0)
    else:
        k = clamp((lt - pop) / 0.6)
        scraps(ctx, 680, MOUTH_Y, k)
        impact_star(ctx, 680, MOUTH_Y, 90 * (1 - k) + 20, t)
    screen(ctx)
    if lt > pop:
        sticker(ctx, "¡PUM!", 540, 330, lt - pop, "#ff4f86", fg="#ffffff", size=150, rot=-0.06)


def s_razor(ctx, lt, d, t):
    burst(ctx, t, "#d8dbe8", "#c0c4d6", spin=0.3)
    face_cam(ctx, lt, d, 2.0, dy=120, z2=2.2, kick=0.04)
    buzz = clamp(lt / d) * 1.2
    tito(ctx, 540, FLOOR, 1.0, t, look=BEARD, expr="determined", extra={"effort": 0.3 * buzz})
    razor(ctx, 640, MOUTH_Y + 120, 1.0, -0.4, buzz, t)
    sparks(ctx, 610, MOUTH_Y + 70, t, int(4 + 8 * buzz))
    screen(ctx)
    draw_text(ctx, "BZZZZ", 540, 360, 120, "#ffd23f", 12, rot=0.04 * math.sin(t * 30))


def s_boom(ctx, lt, d, t):
    burst(ctx, t, "#ffb347", "#ff7b3d", spin=0.6)
    shake(ctx, lt, 30, 0.5)
    face_cam(ctx, lt, d, 1.9, dy=60, kick=0.1)
    tito(ctx, 540, FLOOR, 1.0, t, look=BEARD, expr="shock", extra={"soot": 1.0, "frizz": 1})
    smoke(ctx, 540, HEAD_Y - 150, t)
    for i in range(3):  # pieces of the razor flying away
        k = clamp(lt / 0.8)
        ctx.save()
        ctx.translate(540 + (i - 1) * 380 * k, MOUTH_Y + 100 - 400 * k + 500 * k * k)
        ctx.rotate(k * 8 * (i - 1 + 0.5))
        rrect(ctx, -30, -20, 60, 40, 8)
        fs(ctx, "#4a4f63", 5)
        ctx.restore()
    screen(ctx)
    sticker(ctx, "¡BOOM!", 540, 330, lt - 0.05, "#ff3b3b", fg="#ffffff", size=160, rot=0.06)


def s_tape(ctx, lt, d, t):
    burst(ctx, t, "#fff1b8", "#ffe066", spin=0.3)
    rip = 0.6 * d
    after = lt > rip
    shake(ctx, lt - rip, 26, 0.4)
    face_cam(ctx, lt, d, 2.2, dy=150, kick=0.05)
    tito(ctx, 540, FLOOR, 1.0, t, look=BEARD, expr="shock" if after else "sad",
         extra={"effort": 0.9 if after else 0})
    if not after:
        wax_strip(ctx, 625, MOUTH_Y + 5, 1.15)
    else:
        k = clamp((lt - rip) / 0.5)
        wax_strip(ctx, 625 + 380 * k, MOUTH_Y + 5 - 300 * k, 1.15 - 1.8 * k, hairs=True)
        sound_waves(ctx, 540, MOUTH_Y, lt - rip, 4)
    screen(ctx)
    if after:
        sticker(ctx, "¡AUCH!", 540, 330, lt - rip, "#ff4f6a", fg="#ffffff", size=160, rot=-0.08)


def s_birds_flee(ctx, lt, d, t):
    street(ctx, t)
    cam(ctx, lt, d, 540, 1000, 1.0, 1.06)
    sound_waves(ctx, 540, 1300, lt, 5)
    for i in range(7):  # every bird in town flies away in panic
        k = clamp((lt - i * 0.1) / 2.4)
        x = 140 + i * 135 + 260 * k * (1 if i % 2 else -1)
        y = 1350 - 700 * k - 70 * (i % 3)
        bird(ctx, x, y, 1.3, t + i, flap=True)
    screen(ctx)
    sticker(ctx, "¡HASTA LOS PÁJAROS!", 540, 330, lt - 0.4, "#57c7ff", fg="#ffffff", size=90, rot=0.04)


def s_barber(ctx, lt, d, t):
    salon(ctx, t, "BARBERÍA", "#3d7ad6")
    cam(ctx, lt, d, 540, FLOOR - 400, 1.3, 1.45, kick=0.04)
    chair_back(ctx, 540, FLOOR + 220)
    tito(ctx, 540, FLOOR + 220, 1.0, t, look=BEARD, expr="sad", extra={"no_shadow": 1})
    chair_front(ctx, 540, FLOOR + 220)
    screen(ctx)
    u = ease_out(clamp((lt - 0.4) / 0.6))
    hand(ctx, 1250 - 330 * u, 1000, 1.2, -0.5)
    blade(ctx, 1170 - 330 * u, 930, 0.9, 0.5)


def s_santa(ctx, lt, d, t):
    salon(ctx, t, "BARBERÍA", "#3d7ad6")
    face_cam(ctx, lt, d, 1.8, dy=60, kick=0.05)
    tito(ctx, 540, FLOOR, 1.0, t, look=BEARD, expr="happy")
    foam(ctx, 540, MOUTH_Y + 30, spring(lt / 0.5))
    hk = spring((lt - 0.5) / 0.5)
    if hk > 0.02:
        santa_hat(ctx, 540, HEAD_Y - 175 - 200 * (1 - hk), 1.0, t)
    screen(ctx)
    if lt > 0.6:
        sticker(ctx, "¡JO JO JO!", 540, 330, lt - 0.6, "#e5403a", fg="#ffffff", size=140, rot=-0.05)


def s_zas(ctx, lt, d, t):
    salon(ctx, t, "BARBERÍA", "#3d7ad6")
    face_cam(ctx, lt, d, 2.0, dy=110, kick=0.06)
    cut = clamp(lt / (0.8 * d))
    L = look(beard=1.0, stubble=1.0)
    tito(ctx, 540, FLOOR, 1.0, t, look=L if cut < 0.5 else SMOOTH, expr="shock")
    foam(ctx, 540, MOUTH_Y + 30, 1.0, cut)
    sw = (lt * 3) % 1
    blade(ctx, 360 + 440 * cut, MOUTH_Y + 60 + 60 * math.sin(sw * math.pi), 0.9, 1.2)
    speed_lines(ctx, t, W / 2, 900, 30, 0.3)
    screen(ctx)
    for i in range(3):
        k = back((lt - i * 0.35) / 0.25)
        if k > 0.02:
            draw_text(ctx, "¡ZAS!", 220 + i * 320, 420 + 50 * (i % 2), 110, "#ffffff", 12, scale=k,
                      rot=0.15 * (i - 1))


def s_reveal(ctx, lt, d, t):
    burst(ctx, t, "#ffe066", "#ffc23d", spin=0.5)
    speed_lines(ctx, t, W / 2, 1000, 30, 0.25)
    face_cam(ctx, lt, d, 2.1, dy=120, z2=2.3, kick=0.1)
    tito(ctx, 540, FLOOR, 1.0, t, look=SMOOTH, expr="grin", extra={"tilt": -0.08})
    sparkles(ctx, t, [(420, MOUTH_Y + 40), (660, MOUTH_Y + 40), (540, MOUTH_Y + 70), (450, HEAD_Y + 30)], 38)
    screen(ctx)
    sticker(ctx, "SUAVECITO", 540, 330, lt - 0.3, "#7CE35B", size=130, rot=-0.04)
    confetti(ctx, lt - 0.3, 30)


def s_bruno_beard(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, FLOOR - 700, 1.7, 1.85, kick=0.03)
    bruno(ctx, 540, FLOOR, 1.0, t, expr="smug", pose="flex", look_at=(-0.4, 0), extra={"beard": 1.0})
    screen(ctx)
    sticker(ctx, "BARBA DE VERDAD", 540, 330, lt - 0.3, "#2a1d15", fg="#ffffff", size=96, rot=0.04)


def s_nest(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, FLOOR - 720, 2.0, 2.15, kick=0.03)
    land = 0.45 * d
    bruno(ctx, 540, FLOOR, 1.0, t, expr="smug" if lt < land else "shock", pose="idle", look_at=(0, 0.4),
          extra={"beard": 1.0})
    by = FLOOR - 770 + 200
    nk = spring((lt - land) / 0.4)
    if nk > 0.02:
        nest(ctx, 540, by, 0.9 * nk, t)
    u = clamp(lt / land)
    bird(ctx, 980 - 440 * u, by - 260 * (1 - u) - 60 - 40 * math.sin(u * math.pi), 1.0, t,
         peck=0.0 if lt < land else abs(math.sin(t * 6)), flap=lt < land)
    screen(ctx)
    if lt > land:
        sticker(ctx, "¡UN NIDO!", 540, 330, lt - land, "#a8743a", fg="#ffffff", size=130, rot=-0.05)
        for i in range(2):
            k = back((lt - land - 0.3 - i * 0.3) / 0.3)
            if k > 0.02:
                draw_text(ctx, "PÍO", 300 + i * 480, 560 + 40 * i, 80, "#ffd23f", 10, scale=k, rot=0.2 * (i - 0.5))


def s_luna_touch(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.3)
    hearts_rain(ctx, t, 10, 6)
    cam(ctx, lt, d, 560, 1050, 1.15, 1.25)
    tito(ctx, 420, FLOOR + 120, 0.9, t, look=SMOOTH, expr="love" if lt > 0.5 * d else "sly", look_at=(1, 0))
    luna(ctx, 700, FLOOR + 120, 0.92, t, expr="love", pose="wave", look_at=(-1, 0), extra={"blush": 1})
    if lt > 0.5 * d:
        sparkles(ctx, t, [(470, 1140), (440, 1180)], 30)
    screen(ctx)
    if lt > 0.5 * d:
        sticker(ctx, "¡QUÉ SUAVE!", 540, 330, lt - 0.5 * d, "#ff4f86", fg="#ffffff", size=120, rot=0.04)


OPTIONS = [("OJERAS", "#8fd3ff", 0, 3.0), ("ROPA", "#c9a6ff", 330, 1.3), ("PEINADO", "#ffd23f", -120, 2.4)]


def option_panel(ctx, i, x, y, w, h, t, lt, lit):
    name, col, dy, z = OPTIONS[i]
    k = back((lt - i * 0.15) / 0.35)
    if k <= 0.02:
        return
    ctx.save()
    ctx.translate(x + w / 2, y + h / 2)
    s = k * (1.06 if lit else 1.0)
    ctx.scale(s, s)
    ctx.rotate((i - 1) * 0.03)
    rrect(ctx, -w / 2 + 10, -h / 2 + 12, w, h, 26)
    src(ctx, INK)
    ctx.fill()
    rrect(ctx, -w / 2, -h / 2, w, h, 26)
    fs(ctx, col, 9)
    rrect(ctx, -w / 2, -h / 2, w, h, 26)
    ctx.save()
    ctx.clip()
    zz = z * 0.42
    ctx.translate(-w * 0.18, 0)
    ctx.scale(zz, zz)
    ctx.translate(0, 520 - dy)
    tito(ctx, 0, 0, 1.0, t, look=SMOOTH, expr="meh")
    ctx.restore()
    draw_text(ctx, "ABC"[i], w * 0.14, -40, 110, "#ffffff", 12)
    draw_text(ctx, name, w * 0.22, 60, 86, "#ffffff", 12)
    if lit:
        rrect(ctx, -w / 2, -h / 2, w, h, 26)
        src(ctx, "#ffffff")
        ctx.set_line_width(14)
        ctx.stroke()
    ctx.restore()


def s_vote(ctx, lt, d, t):
    burst(ctx, t, "#3b3670", "#2b2457", spin=0.12)
    lit = int(lt * 2) % 3
    for i in range(3):
        option_panel(ctx, i, 90, 300 + i * 340, 900, 300, t, lt, lit == i)
    comment_icon(ctx, 860, 1720, 0.9, lt)


# ---------------------------------------------------------------- the story

def sfx(*ev):
    return list(ev)


SENTENCES = [
    dict(text="Ustedes votaron... y ganó la barba.", hl=["votaron", "barba"], shots=[
        dict(name="votos", draw=s_votes, w=1.2, sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "~riser", 0.25, 0.9),
                                                        (0.9, "ui_confirm_0", 0.6))),
        dict(name="barba", draw=s_beard_wins, trans="zoom", sfx=sfx((0, "punch_0", 0.5), (0.1, "~boing", 0.5, 0.7)))]),
    dict(text="Día ocho. Faltan dos días para la fiesta.", hl=["ocho", "fiesta"], shots=[
        dict(name="dia8", draw=s_day8, trans="whip", sfx=sfx((0, "~whoosh", 0.4, 0.25), (0.1, "ui_drop_0", 0.5)))]),
    dict(text="La barba de Tito era tan dura... que reventaba globos.", hl=["dura", "globos"], shots=[
        dict(name="globo", draw=s_balloon, trans="zoom", sfx=sfx((1.2, "~pop", 1.0, 0.2), (1.2, "punch_1", 0.5)))]),
    dict(text="Primero probó la máquina de afeitar de su papá...", hl=["máquina", "papá"], shots=[
        dict(name="maquina", draw=s_razor, trans="whip", sfx=sfx((0.1, "~buzz", 0.5, 2.0), (0.6, "metal_1", 0.3)))]),
    dict(text="...y la máquina explotó.", hl=["explotó"], shots=[
        dict(name="boom", draw=s_boom, flash=True, sfx=sfx((0, "punch_4", 0.9), (0, "metal_heavy_2", 0.7),
                                                           (0.05, "~whoosh", 0.5, 0.5)))]),
    dict(text="Después probó con cinta adhesiva...", hl=["cinta"], shots=[
        dict(name="cinta", draw=s_tape, trans="zoom", sfx=sfx((1.3, "cloth_4", 0.9), (1.35, "~fail", 0.5, 1.2)))]),
    dict(text="...y su grito asustó a todos los pájaros del pueblo.", hl=["grito", "pájaros"], shots=[
        dict(name="pajaros", draw=s_birds_flee, trans="whip",
             sfx=sfx(*[(0.1 + i * 0.25, "bird_%d" % (i % 4), 0.4) for i in range(6)]))]),
    dict(text="Así que fue a la barbería.", hl=["barbería"], shots=[
        dict(name="barberia", draw=s_barber, trans="whip", sfx=sfx((0, "door_open_0", 0.4), (0.6, "metal_0", 0.4)))]),
    dict(text="Con tanta espuma... parecía Santa Claus.", hl=["espuma", "Santa"], shots=[
        dict(name="santa", draw=s_santa, trans="zoom", sfx=sfx((0.1, "~spray", 0.6, 0.6), (0.6, "~ding", 0.5, 0.8)))]),
    dict(text="Y con la navaja: ¡zas, zas, zas!", hl=["navaja", "zas"], shots=[
        dict(name="zas", draw=s_zas, trans="drop",
             sfx=sfx(*[(0.05 + i * 0.35, "~whoosh", 0.6, 0.2) for i in range(3)]))]),
    dict(text="Y quedó con la cara más suave del pueblo.", hl=["suave"], gap=0.5, shots=[
        dict(name="suave", draw=s_reveal, flash=True,
             sfx=sfx((0.2, "~sparkle", 0.7, 1.6), (0.25, "~ding", 0.5, 1.0), (0.3, "ui_confirm_1", 0.4)))]),
    dict(text="Bruno se burló: él sí tenía barba de verdad...", hl=["Bruno", "verdad"], shots=[
        dict(name="bruno_barba", draw=s_bruno_beard, trans="whip", sfx=sfx((0.3, "~boing", 0.3, 0.5)))]),
    dict(text="...hasta que un pájaro hizo un nido en ella.", hl=["pájaro", "nido"], shots=[
        dict(name="nido", draw=s_nest, trans="zoom",
             sfx=sfx((0.1, "bird_1", 0.5), (1.0, "bird_2", 0.6), (1.4, "bird_3", 0.5), (1.6, "~fail", 0.3, 1.0)))]),
    dict(text="Y cuando Luna le tocó la cara a Tito... dijo: ¡qué suave!", hl=["Luna", "suave"], shots=[
        dict(name="luna_toca", draw=s_luna_touch, trans="whip", sfx=sfx((1.4, "~sparkle", 0.5, 1.2)))]),
    dict(text="Faltan dos días. ¿Ojeras, ropa o peinado? Comenta: A, B o C.", hl=["ojeras", "ropa", "peinado"],
         shots=[
        dict(name="voto", draw=s_vote, trans="zoom", sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "ui_pop_1", 0.5),
                                                             (0.2, "ui_pop_2", 0.5), (0.35, "ui_pop_3", 0.5)))]),
]


def hud_at(t, shots):
    """DÍA 8. GLOW UP 90 -> 95 % when the face is smooth; LUNA 45 -> 60 % when she touches his face."""
    start = {s["name"]: s["start"] for s in shots}
    out = dict(ep=8, glow=90, love=45, label="DÍA")
    if t >= start["suave"] + 0.3:
        out.update(glow=95, glow_from=90, glow_t=(t - start["suave"] - 0.3) / 1.0)
    if t >= start["luna_toca"] + 1.4:
        out.update(love=60, love_from=45, love_t=(t - start["luna_toca"] - 1.4) / 1.2)
    return out


def music_sections(shots):
    st = {s["name"]: s["start"] for s in shots}
    return [(0, "hype"), (st["maquina"], "build"), (st["boom"], "drop"), (st["barberia"], "calm"),
            (st["zas"], "build"), (st["suave"], "drop"), (st["bruno_barba"], "hype"), (st["luna_toca"], "calm"),
            (st["voto"], "hype")]
