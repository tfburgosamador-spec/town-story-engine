"""GLOW UP - Día 6: "La papada" + the hallway conflict (the viewers voted PAPADA). One short = one day.

Same slow pace as day 5. First half: the double chin goes away and his jawline shows. Second half (the user asked):
in the school hallway Bruno trips Tito, his chocolate milk lands on Luna's dress, everyone laughs and Luna tears
up his invitation. A phone in a locker recorded everything. The ending is a DECISION, not a feature vote:
A pedirle perdón, B enfrentar a Bruno, C buscar el video.
"""
import math
import random

from chars import BRUNO_SKIN, UGLY, bruno, luna, tito
from episodes.ep1 import cam, comment_icon, confetti, face_cam, flowers, shake
from episodes.ep2 import broken_heart, rain_cloud, vote_bars
from gfx import (screen, INK, W, H, back, circle, clamp, draw_text, ease_in_out, ease_out, ellipse, fs, heart,
                 impact_star, limb, line, poly, rrect, smooth, sparkles, speed_lines, spring, src, star, sticker, wob)
from scenes import FLOOR, burst, calendar, hallway, hearts_rain, invitation

EP = 6
END_HOLD = 1.8
SPEED = 0.86
GAP = 0.45
MUSIC_GAIN = 0.14
VIGNETTE = 0.30
WARM = 0.03


def look(chin=1.0, **kw):
    L = dict(UGLY, belly=0.0, abs=1.0, dirty=0.0, drool=0.0, flies=0, stink=0.0, outfit="tee", pimples=0.0,
             boss=0.0, teeth=0.0, green=0.0, unibrow=0.0, chin=chin, jaw=1.0 - chin)
    L.update(kw)
    return L


CHIN = look(1.0)
JAW = look(0.0)
HEAD_Y = FLOOR - 520


# ---------------------------------------------------------------- props

def milk(ctx, x, y, s=1.0, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    poly(ctx, [(-40, -60), (40, -60), (40, 70), (-40, 70)])
    fs(ctx, "#ffffff", 6)
    poly(ctx, [(-40, -60), (0, -95), (40, -60)])
    fs(ctx, "#e9e2d6", 6)
    ctx.rectangle(-40, -20, 80, 50)
    src(ctx, "#8a5a3a")
    ctx.fill()
    draw_text(ctx, "CHOCO", 0, 5, 26, "#ffffff", 0)
    line(ctx, [(15, -80), (30, -130)], 7, "#ff6aa8")
    ctx.restore()


def splash(ctx, x, y, k, seed=3):
    rnd = random.Random(seed)
    for _ in range(26):
        a = rnd.uniform(-math.pi, 0)
        sp = rnd.uniform(120, 420)
        circle(ctx, x + math.cos(a) * sp * k, y + math.sin(a) * sp * k + 260 * k * k, rnd.uniform(8, 22) * (1 - 0.5 * k))
        src(ctx, "#7a4a2a", 1 - 0.6 * k)
        ctx.fill()


def flower(ctx, x, y, s, t):
    line(ctx, [(x, y), (x, y + 140 * s)], 8 * s, "#3f9a3a")
    flowers(ctx, t + 1.0, [(x, y)])


def crowd(ctx, t, laugh=0.0, seed=5, y=FLOOR + 20):
    """A row of classmates in the background (simple shapes, no faces needed)."""
    rnd = random.Random(seed)
    cols = ["#57c7ff", "#ffd23f", "#7CE35B", "#ff8a3d", "#c9a6ff", "#ff6aa8"]
    for i in range(8):
        x = -20 + i * 155 + rnd.uniform(-20, 20)
        hgt = rnd.uniform(0.75, 0.95)
        bob = laugh * 10 * abs(math.sin(t * 9 + i))
        rrect(ctx, x - 50, y - 420 * hgt - bob, 100, 420 * hgt, 40)
        fs(ctx, cols[i % len(cols)], 6, alpha=0.9)
        circle(ctx, x, y - 470 * hgt - bob, 52)
        fs(ctx, "#f2c29a" if i % 3 else "#c98a5e", 6, alpha=0.9)
        if laugh > 0:
            ctx.arc(x, y - 460 * hgt - bob, 22, 0.1 * math.pi, 0.9 * math.pi)
            src(ctx, INK)
            ctx.set_line_width(5)
            ctx.stroke()
            for side in (-1, 1):
                ctx.arc(x + side * 18, y - 485 * hgt - bob, 9, 1.15 * math.pi, 1.85 * math.pi)
                ctx.stroke()


def torn_invitation(ctx, x, y, s, k):
    """The invitation ripped in two; k 0..1 pulls the halves apart."""
    for side in (-1, 1):
        ctx.save()
        ctx.translate(x + side * 90 * k, y + 160 * k * k)
        ctx.rotate(side * 0.5 * k)
        ctx.rectangle(-300 if side < 0 else 0, -300, 300, 600)
        ctx.clip()
        invitation(ctx, 0, 0, s, 0.0)
        ctx.restore()
    if k > 0:  # jagged tear line
        pts = [(x + (6 if i % 2 else -6), y - 170 * s + i * 34 * s) for i in range(11)]
        line(ctx, pts, 4, "#ffffff", 0.6 * (1 - k))


def bruno_trip(ctx, x, y, t, s=0.95):
    """Bruno with one leg stuck out to the left (the trip)."""
    limb(ctx, [(x - 20 * s, y - 280 * s), (x - 240 * s, y - 30 * s)], 60 * s, BRUNO_SKIN)
    ellipse(ctx, x - 262 * s, y - 20 * s, 56 * s, 26 * s)
    fs(ctx, "#ffffff", 7)
    bruno(ctx, x, y, s, t, expr="smug", pose="idle", look_at=(-1, 0))


def phone_rec(ctx, x, y, s, t):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rrect(ctx, -70, -120, 140, 240, 20)
    fs(ctx, "#26232e", 8)
    rrect(ctx, -56, -100, 112, 200, 10)
    src(ctx, "#3b4266")
    ctx.fill()
    if (t % 1.0) < 0.6:
        circle(ctx, -24, -76, 10)
        src(ctx, "#ff3b3b")
        ctx.fill()
    draw_text(ctx, "REC", 16, -76, 28, "#ffffff", 0)
    circle(ctx, 0, 30, 34)
    fs(ctx, "#57c7ff", 5)
    ctx.restore()


# ---------------------------------------------------------------- shots: the double chin

def s_votes(ctx, lt, d, t):
    vote_bars(ctx, lt * 1.2, t, ["OJERAS", "PAPADA", "BARBA"], [0.27, 0.46, 0.27],
              ["#8fd3ff", "#ffb27a", "#c8a27a"], win=1)


def s_chin_wins(ctx, lt, d, t):
    burst(ctx, t, "#ffd0a8", "#ffb27a", spin=0.4)
    face_cam(ctx, lt, d, 2.2, dy=140)
    tito(ctx, 540, FLOOR, 1.0, t, look=CHIN, expr="shock", extra={"jiggle": 2.0})
    screen(ctx)
    sticker(ctx, "LA PAPADA", 540, 330, lt - 0.3, "#ff8a3d", fg="#ffffff", size=130, rot=-0.05)


def s_day6(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.25)
    hearts_rain(ctx, t, 8, 5)
    cam(ctx, lt, d, 540, 1000, 1.0)
    luna(ctx, 780, FLOOR + 140, 1.0, t, expr="smile", pose="wave", look_at=(-0.5, 0))
    k = spring(lt / 0.8)
    invitation(ctx, 330, 1050 - 300 * (1 - k), 0.95 * (0.5 + 0.5 * k), -0.1 + 0.3 * (1 - k))
    screen(ctx)
    calendar(ctx, 300, 560, 0.62, 6, lt)
    sticker(ctx, "FALTAN 4 DÍAS", 700, 470, lt - 0.4, "#ff4f86", fg="#ffffff", size=78, rot=0.05)


def s_jelly(ctx, lt, d, t):
    src(ctx, "#3a3458")
    ctx.paint()
    face_cam(ctx, lt, d, 2.6, dy=170, z2=2.8, kick=0.04)
    tito(ctx, 540, FLOOR, 1.0, t, look=CHIN, expr="meh", extra={"jiggle": 4.0})
    screen(ctx)
    if lt > 0.4 * d:
        sticker(ctx, "GELATINA", 540, 330, lt - 0.4 * d, "#ff6aa8", fg="#ffffff", size=130, rot=0.05)


def s_gum(ctx, lt, d, t):
    burst(ctx, t, "#ffd6ec", "#ffb8dc", spin=0.3)
    face_cam(ctx, lt, d, 2.2, dy=120, kick=0.04)
    pop = 0.7 * d
    tito(ctx, 540, FLOOR, 1.0, t, look=look(0.85), expr="happy" if lt < pop else "shock",
         extra={"jiggle": 1.0 if lt < pop else 0})
    mx, my = 540, HEAD_Y + 112
    if lt < pop:
        r = 20 + 150 * ease_in_out(lt / pop)
        circle(ctx, mx, my + r * 0.6, r)
        fs(ctx, "#ff8ac8", 6, alpha=0.9)
        circle(ctx, mx - r * 0.35, my + r * 0.25, r * 0.18)
        src(ctx, "#ffffff", 0.7)
        ctx.fill()
    else:
        for side in (-1, 1):  # gum splat on the cheeks
            ellipse(ctx, mx + side * 90, my - 30, 60, 40)
            fs(ctx, "#ff8ac8", 5)
    screen(ctx)
    if lt > pop:
        sticker(ctx, "¡PLOP!", 540, 330, lt - pop, "#ff6aa8", fg="#ffffff", size=130, rot=-0.05)


def s_neck(ctx, lt, d, t):
    burst(ctx, t, "#c8f0ff", "#a6e3ff", spin=0.3)
    face_cam(ctx, lt, d, 1.6, dy=180, kick=0.04)
    tilt = 0.35 * math.sin(lt * 4)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(0.7), expr="determined", extra={"tilt": tilt, "effort": 0.4})
    screen(ctx)
    draw_text(ctx, "x%d" % (1 + int(lt * 4 / math.pi) * 10), 820, 360, 130, "#ffffff", 12, rot=0.06)


def s_deflate(ctx, lt, d, t):
    burst(ctx, t, "#ffe066", "#ffc23d", spin=0.4)
    c = 0.6 * (1 - ease_in_out(clamp(lt / (0.8 * d))))
    face_cam(ctx, lt, d, 2.2, dy=150, kick=0.04)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(c), expr="shock", extra={"jiggle": 1.5})
    for i in range(6):  # air puffs
        k = (lt * 1.4 + i / 6) % 1
        a = -2.4 + i * 0.35
        circle(ctx, 540 + math.cos(a) * (160 + 200 * k), HEAD_Y + 160 + math.sin(a) * -40 + 80 * k, 24 * (1 - k) + 6)
        src(ctx, "#ffffff", 0.6 * (1 - k) * (c > 0.02))
        ctx.fill()
    screen(ctx)
    sticker(ctx, "PSSSS...", 540, 330, lt - 0.2, "#ffffff", size=120, rot=0.05)


def s_jaw(ctx, lt, d, t):
    burst(ctx, t, "#ffe066", "#ffc23d", spin=0.5)
    speed_lines(ctx, t, W / 2, 1000, 30, 0.25)
    face_cam(ctx, lt, d, 2.2, dy=110, z2=2.5, kick=0.1)
    tito(ctx, 540, FLOOR, 1.0, t, look=JAW, expr="grin", extra={"tilt": -0.12 * ease_out(clamp(lt / 0.6))})
    sparkles(ctx, t, [(420, HEAD_Y + 140), (660, HEAD_Y + 140), (540, HEAD_Y + 170)], 30)
    screen(ctx)
    sticker(ctx, "¡MANDÍBULA!", 540, 330, lt - 0.3, "#ffd23f", size=120, rot=-0.04)
    confetti(ctx, lt - 0.3, 30)


# ---------------------------------------------------------------- shots: the hallway conflict

def s_to_hall(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, 1080, 1.0, 1.05)
    u = ease_out(clamp(lt / (0.8 * d)))
    tito(ctx, -80 + 360 * u, FLOOR + 80, 0.82, t * 1.4, look=JAW, expr="grin", pose="walk" if u < 0.98 else "idle",
         look_at=(1, 0))
    flower(ctx, -80 + 360 * u + 110, FLOOR + 80 - 400, 1.0, t)
    milk(ctx, -80 + 360 * u - 110, FLOOR + 80 - 330, 0.6, -0.1)
    luna(ctx, 800, FLOOR + 80, 0.92, t, expr="smile", pose="idle", look_at=(-1, 0))


def s_trip(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 470, FLOOR - 300, 1.35, kick=0.03)
    hit = 0.55 * d
    bruno_trip(ctx, 760, FLOOR + 60, t)  # Bruno behind, his foot out on the floor
    u = clamp(lt / hit)
    tx = 140 + 330 * u
    if lt < hit:
        tito(ctx, tx, FLOOR + 110, 0.82, t * 1.6, look=JAW, expr="grin", pose="walk", look_at=(1, 0))
    else:  # trips over the foot and dives forward, in front of Bruno
        k = clamp((lt - hit) / 0.45)
        ctx.save()
        ctx.translate(tx + 60 * k, FLOOR + 110 - 120 * math.sin(k * math.pi))
        ctx.rotate(1.2 * k)
        tito(ctx, 0, 0, 0.82, t, look=JAW, expr="shock", extra={"no_shadow": 1})
        ctx.restore()
    screen(ctx)
    if lt > hit:
        sticker(ctx, "¡ZANCADILLA!", 540, 330, lt - hit, "#ff4f6a", fg="#ffffff", size=110, rot=-0.05)


def s_splash(ctx, lt, d, t):
    hallway(ctx, t)
    shake(ctx, lt - 0.45 * d, 22, 0.35)
    cam(ctx, lt, d, 560, FLOOR - 450, 1.35, kick=0.03)
    hit = 0.45 * d
    st = ease_out(clamp((lt - hit) / 0.4))
    luna(ctx, 780, FLOOR + 80, 0.92, t, expr="shock" if lt > hit else "smile", pose="idle", look_at=(-1, 0),
         extra={"stain": st})
    u = clamp(lt / hit)
    if lt < hit:  # the carton flies in an arc toward Luna
        milk(ctx, 200 + 540 * u, FLOOR - 300 - 380 * math.sin(u * math.pi), 0.7, u * 6)
    else:
        splash(ctx, 780, FLOOR - 360, clamp((lt - hit) / 0.8))
        milk(ctx, 640, FLOOR + 40, 0.6, 1.6)
    # Tito face down on the floor
    ctx.save()
    ctx.translate(260, FLOOR + 60)
    ctx.rotate(1.45)
    tito(ctx, 0, 0, 0.7, t, look=JAW, expr="shock", extra={"no_shadow": 1})
    ctx.restore()
    screen(ctx)
    if lt > hit + 0.2:
        sticker(ctx, "¡SPLASH!", 540, 330, lt - hit - 0.2, "#8a5a3a", fg="#ffffff", size=130, rot=0.05)


def s_laugh(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, 1100, 1.0, 1.08)
    crowd(ctx, t, 1.0)
    luna(ctx, 800, FLOOR + 160, 0.95, t, expr="angry", pose="idle", look_at=(-1, 0.3), extra={"stain": 1.0})
    ctx.save()
    ctx.translate(320, FLOOR + 150)
    ctx.rotate(1.45)
    tito(ctx, 0, 0, 0.8, t, look=JAW, expr="sad", extra={"no_shadow": 1})
    ctx.restore()
    screen(ctx)
    for i in range(3):
        k = back((lt - 0.2 - i * 0.2) / 0.3)
        if k > 0:
            draw_text(ctx, "JA", 220 + i * 320, 420 + 40 * (i % 2) + 12 * math.sin(t * 8 + i), 120, "#ffffff", 12,
                      scale=k, rot=0.15 * (i - 1))


def s_rip(ctx, lt, d, t):
    burst(ctx, t, "#5a3a6b", "#4a2f5a", spin=0.15)
    cam(ctx, lt, d, 540, FLOOR - 640, 1.4, 1.55, kick=0.03)
    luna(ctx, 540, FLOOR, 1.15, t, expr="angry", pose="idle", look_at=(0, 0.2), extra={"stain": 1.0})
    screen(ctx)
    rip = 0.35 * d
    k = ease_out(clamp((lt - rip) / 0.5))
    torn_invitation(ctx, 540, 1450, 0.9, k)
    if lt > 0.6 * d:
        sticker(ctx, "YA NO ESTÁS INVITADO", 540, 330, lt - 0.6 * d, "#ff4f6a", fg="#ffffff", size=84, rot=-0.04)


def s_tito_broken(ctx, lt, d, t):
    src(ctx, "#3b4266")
    ctx.paint()
    face_cam(ctx, lt, d, 1.7, dy=160, z2=1.85, kick=0)
    tito(ctx, 540, FLOOR, 1.0, t, look=JAW, expr="sad")
    screen(ctx)
    rain_cloud(ctx, 540, 330, t, 1.1)
    broken_heart(ctx, 830, 900, lt, 0.8)


def s_bruno_smile(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, FLOOR - 640, 2.0, 2.2, kick=0.03)
    bruno(ctx, 540, FLOOR, 1.0, t, expr="smug", pose="idle", look_at=(-0.5, 0))


def s_recorded(ctx, lt, d, t):
    hallway(ctx, t)
    ctx.rectangle(0, 0, W, H)
    src(ctx, "#0a0620", 0.55)
    ctx.fill()
    cam(ctx, lt, d, 540, 1000, 1.3, 1.6, kick=0)
    rrect(ctx, 380, 620, 320, 880, 10)  # an open locker, dark inside
    fs(ctx, "#1d2240", 8)
    phone_rec(ctx, 540, 900, 1.2, t)
    screen(ctx)
    if lt > 0.5 * d:
        sticker(ctx, "¿QUIÉN GRABÓ?", 540, 330, lt - 0.5 * d, "#ff3b3b", fg="#ffffff", size=110, rot=-0.04)


def s_you_decide(ctx, lt, d, t):
    burst(ctx, t, "#3b3670", "#2b2457", spin=0.15)
    cam(ctx, lt, d, 540, 1100, 1.0, 1.08)
    tito(ctx, 540, FLOOR + 60, 1.0, t, look=JAW, expr="think", pose="think", look_at=(0.5, -0.6))
    screen(ctx)
    for i in range(3):
        k = back((lt - 0.3 - i * 0.2) / 0.3)
        if k > 0:
            draw_text(ctx, "?", 220 + i * 320, 500 + 30 * math.sin(t * 3 + i), 200, "#ffd23f", 14, scale=k,
                      rot=0.15 * (i - 1))
    sticker(ctx, "USTEDES DECIDEN", 540, 330, lt - 0.1, "#ffd23f", size=110, rot=-0.04)


CHOICES = [("PEDIR PERDÓN", "#ff8ab8"), ("ENFRENTAR A BRUNO", "#ff6a5a"), ("BUSCAR EL VIDEO", "#57c7ff")]


def choice_panel(ctx, i, x, y, w, h, t, lt, lit):
    name, col = CHOICES[i]
    k = back((lt - i * 0.15) / 0.35)
    if k <= 0:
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
    if i == 0:  # Tito offering a flower
        tito(ctx, -w / 2 + 130, h / 2 + 70, 0.42, t, look=JAW, expr="sad", pose="hold", look_at=(1, 0))
        flowers(ctx, t + 1, [(-w / 2 + 215, -10)])
    elif i == 1:  # Tito and Bruno face to face
        tito(ctx, -w / 2 + 110, h / 2 + 70, 0.42, t, look=JAW, expr="determined", pose="fist", look_at=(1, 0))
        bruno(ctx, -w / 2 + 270, h / 2 + 90, 0.38, t, expr="smug", look_at=(-1, 0))
    else:  # the phone with the video
        tito(ctx, -w / 2 + 110, h / 2 + 70, 0.42, t, look=JAW, expr="think", pose="think", look_at=(1, -0.5))
        phone_rec(ctx, -w / 2 + 260, 0, 0.75, t)
    ctx.restore()
    draw_text(ctx, "ABC"[i], w * 0.12, -50, 110, "#ffffff", 12)
    draw_text(ctx, name, w * 0.16, 60, 66, "#ffffff", 10)
    if lit:
        rrect(ctx, -w / 2, -h / 2, w, h, 26)
        src(ctx, "#ffffff")
        ctx.set_line_width(14)
        ctx.stroke()
    ctx.restore()


def s_decide(ctx, lt, d, t):
    burst(ctx, t, "#3b3670", "#2b2457", spin=0.12)
    lit = int(lt * 2) % 3
    for i in range(3):
        choice_panel(ctx, i, 90, 300 + i * 340, 900, 300, t, lt, lit == i)
    comment_icon(ctx, 860, 1720, 0.9, lt)


# ---------------------------------------------------------------- the story

def sfx(*ev):
    return list(ev)


SENTENCES = [
    dict(text="Ustedes votaron... y ganó la papada.", hl=["votaron", "papada"], shots=[
        dict(name="votos", draw=s_votes, w=1.2, sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "~riser", 0.25, 0.9),
                                                        (0.9, "ui_confirm_0", 0.6))),
        dict(name="papada", draw=s_chin_wins, trans="zoom", sfx=sfx((0, "punch_0", 0.5), (0.1, "~boing", 0.6, 0.9)))]),
    dict(text="Día seis. Faltan cuatro días para la fiesta de Luna.", hl=["seis", "fiesta"], shots=[
        dict(name="dia6", draw=s_day6, trans="whip", sfx=sfx((0, "~whoosh", 0.4, 0.25), (0.1, "ui_drop_0", 0.5),
                                                             (0.5, "~sparkle", 0.4, 1.0)))]),
    dict(text="La papada de Tito temblaba como gelatina.", hl=["papada", "gelatina"], shots=[
        dict(name="gelatina", draw=s_jelly, trans="zoom", sfx=sfx((0.1, "~boing", 0.5, 0.8), (1.0, "~boing", 0.4, 0.8)))]),
    dict(text="Así que masticó chicle... e hizo ejercicios de cuello toda la mañana.", hl=["chicle", "cuello"], shots=[
        dict(name="chicle", draw=s_gum, w=1.0, trans="whip", sfx=sfx((0.1, "~riser", 0.2, 1.2), (1.45, "~pop", 0.8, 0.2))),
        dict(name="cuello", draw=s_neck, w=1.1, trans="drop",
             sfx=sfx(*[(0.2 + i * 0.4, "cloth_%d" % (i % 5), 0.3) for i in range(6)]))]),
    dict(text="Y al mediodía, la papada se desinfló como un globo.", hl=["desinfló", "globo"], shots=[
        dict(name="desinfla", draw=s_deflate, trans="zoom", sfx=sfx((0.1, "~spray", 0.5, 2.0), (2.0, "~pop", 0.4, 0.1)))]),
    dict(text="Y por primera vez... se le notó la mandíbula.", hl=["primera", "mandíbula"], gap=0.5, shots=[
        dict(name="mandibula", draw=s_jaw, flash=True, sfx=sfx((0.2, "~sparkle", 0.7, 1.6), (0.25, "~ding", 0.5, 1.0),
                                                               (0.3, "ui_confirm_1", 0.4)))]),
    dict(text="Feliz, fue al pasillo a darle una flor a Luna.", hl=["pasillo", "flor"], shots=[
        dict(name="al_pasillo", draw=s_to_hall, trans="whip",
             sfx=sfx((0, "~whoosh", 0.4, 0.25), *[(0.2 + i * 0.3, "step_concrete_%d" % (i % 5), 0.3) for i in range(6)]))]),
    dict(text="Pero Bruno le puso el pie.", hl=["Bruno", "pie"], shots=[
        dict(name="zancadilla", draw=s_trip, trans="zoom", sfx=sfx((0, "step_concrete_0", 0.3), (0.3, "step_concrete_1", 0.3),
                                                                   (1.0, "~whoosh", 0.6, 0.4), (1.05, "ui_scratch_0", 0.5)))]),
    dict(text="Tito salió volando... y su leche con chocolate cayó encima del vestido de Luna.",
         hl=["volando", "vestido"], shots=[
        dict(name="leche", draw=s_splash, sfx=sfx((0, "~whoosh", 0.5, 0.6), (0.3, "bodyfall_1", 0.7),
                                                  (2.2, "~spray", 0.8, 0.8), (2.2, "punch_2", 0.4)))]),
    dict(text="Todo el pasillo se rió.", hl=["rió"], shots=[
        dict(name="risas", draw=s_laugh, trans="zoom", sfx=sfx((0.2, "ui_scratch_1", 0.3), (0.3, "~boing", 0.3, 0.5)))]),
    dict(text="Luna rompió la invitación... y le dijo: ya no estás invitado.", hl=["rompió", "invitado"], gap=0.5,
         shots=[
        dict(name="rompe", draw=s_rip, trans="zoom", sfx=sfx((1.0, "cloth_4", 0.9), (1.05, "punch_3", 0.4),
                                                             (2.0, "~fail", 0.45, 1.6)))]),
    dict(text="A Tito se le rompió el corazón.", hl=["corazón"], shots=[
        dict(name="corazon", draw=s_tito_broken, sfx=sfx((0.2, "~sob", 0.35, 1.6), (0.4, "ui_glitch_0", 0.3)))]),
    dict(text="Y Bruno... sonrió.", hl=["Bruno", "sonrió"], shots=[
        dict(name="bruno_sonrie", draw=s_bruno_smile, trans="whip", sfx=sfx((0.6, "~ding", 0.4, 0.6)))]),
    dict(text="Pero nadie se dio cuenta... de que alguien lo grabó todo.", hl=["nadie", "grabó"], shots=[
        dict(name="grabado", draw=s_recorded, sfx=sfx((0.2, "~riser", 0.3, 1.8), (1.6, "ui_question_0", 0.5)))]),
    dict(text="Ahora ustedes deciden qué hace Tito.", hl=["ustedes", "deciden"], shots=[
        dict(name="deciden", draw=s_you_decide, trans="zoom", sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.3, "ui_pop_1", 0.4)))]),
    dict(text="¿Pedirle perdón, enfrentar a Bruno, o buscar el video? Comenta: A, B o C.",
         hl=["perdón", "Bruno", "video"], shots=[
        dict(name="voto", draw=s_decide, trans="zoom", sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "ui_pop_1", 0.5),
                                                             (0.2, "ui_pop_2", 0.5), (0.35, "ui_pop_3", 0.5)))]),
]


def hud_at(t, shots):
    """DÍA 6. GLOW UP 70 -> 80 % at the jawline; LUNA 32 -> 0 % when she tears up the invitation."""
    start = {s["name"]: s["start"] for s in shots}
    out = dict(ep=6, glow=70, love=32, label="DÍA")
    if t >= start["mandibula"]:
        out.update(glow=80, glow_from=70, glow_t=(t - start["mandibula"]) / 1.0)
    rip = start["rompe"] + 1.0
    if t >= rip:
        out.update(love=0, love_from=32, love_t=(t - rip) / 1.2)
    return out


def music_sections(shots):
    st = {s["name"]: s["start"] for s in shots}
    return [(0, "hype"), (st["chicle"], "build"), (st["mandibula"], "drop"), (st["al_pasillo"], "calm"),
            (st["zancadilla"], "stop"), (st["leche"], "hype"), (st["rompe"], "stop"), (st["corazon"], "sad"),
            (st["grabado"], "build"), (st["voto"], "hype")]
