"""GLOW UP - Día 7: "El video" (the viewers chose C: buscar el video). One short = one day.

Tito searches the lockers and finds the phone that recorded day 6. The video shows Bruno's foot; Tito shows it to
Luna, she says sorry and tapes the invitation back together, and now the hallway laughs at Bruno. Then (the user
asked) Tito keeps training his jaw until a super defined jaw appears. Ends with a normal feature vote again.
About 42 s, same slow narrator.
"""
import math
import random

from chars import UGLY, bruno, luna, tito
from episodes.ep1 import cam, comment_icon, confetti, face_cam, shake
from episodes.ep2 import vote_bars
from episodes.ep6 import bruno_trip, crowd, invitation, phone_rec
from gfx import (screen, INK, W, H, back, circle, clamp, draw_text, ease_in_out, ease_out, ellipse, fs, heart,
                 line, poly, rrect, sparkles, speed_lines, spring, src, star, sticker)
from scenes import FLOOR, burst, calendar, hallway, hearts_rain

EP = 7
END_HOLD = 2.4
SPEED = 0.86
GAP = 0.45
MUSIC_GAIN = 0.14
VIGNETTE = 0.30
WARM = 0.03


def look(**kw):
    L = dict(UGLY, belly=0.0, abs=1.0, dirty=0.0, drool=0.0, flies=0, stink=0.0, outfit="tee", pimples=0.0,
             boss=0.0, teeth=0.0, green=0.0, unibrow=0.0, chin=0.0, jaw=1.0, jaw_sq=0.0)
    L.update(kw)
    return L


JAW = look()
SUPER = look(jaw_sq=1.0)
HEAD_Y = FLOOR - 520


# ---------------------------------------------------------------- props

def magnifier(ctx, x, y, s=1.0, rot=0.5):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    line(ctx, [(0, 70), (0, 200)], 26, "#7a4a2a")
    circle(ctx, 0, 0, 80)
    fs(ctx, "#bfe8ff", 10, alpha=0.6)
    ctx.arc(-20, -20, 45, 3.6, 4.6)
    src(ctx, "#ffffff", 0.9)
    ctx.set_line_width(10)
    ctx.stroke()
    ctx.restore()


def taped_invitation(ctx, x, y, s, rot=0.0):
    invitation(ctx, x, y, s, rot)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    pts = [((6 if i % 2 else -6), -170 + i * 34) for i in range(11)]
    line(ctx, pts, 4, INK, 0.5)
    for ty in (-110, 0, 110):  # tape strips over the tear
        ctx.save()
        ctx.translate(0, ty)
        ctx.rotate(0.15 if ty else -0.1)
        rrect(ctx, -70, -18, 140, 36, 4)
        src(ctx, "#fff6c0", 0.85)
        ctx.fill()
        ctx.restore()
    ctx.restore()


def apple(ctx, x, y, s, bites):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    circle(ctx, 0, 0, 80)
    fs(ctx, "#e8323a", 7)
    for i in range(bites):  # bite marks eat the right side
        circle(ctx, 70 - i * 22, -30 + (i % 2) * 50, 38)
        src(ctx, "#fff3d6")
        ctx.fill()
    line(ctx, [(0, -78), (8, -110)], 9, "#6b3a1a")
    ctx.restore()


def video_screen(ctx, x, y, w, h, t, lt):
    """A big phone screen replaying day 6 (Bruno's foot), with a red circle on the foot."""
    rrect(ctx, x - w / 2 - 30, y - h / 2 - 50, w + 60, h + 100, 50)
    fs(ctx, "#26232e", 10)
    ctx.save()
    rrect(ctx, x - w / 2, y - h / 2, w, h, 16)
    ctx.clip()
    ctx.translate(x - w / 2, y - h / 2)
    sc = w / W * 1.15
    oy = -560  # show the floor and feet, not the sign
    ctx.scale(sc, sc)
    ctx.translate(-80, oy)
    hallway(ctx, t)
    loop = (lt * 0.8) % 1.4
    k = clamp((loop - 0.5) / 0.5)
    ctx.save()
    ctx.translate(260 + 120 * k, FLOOR + 100 - 90 * math.sin(k * math.pi))
    ctx.rotate(1.1 * k)
    tito(ctx, 0, 0, 0.8, t, look=JAW, expr="grin" if k < 0.05 else "shock", extra={"no_shadow": 1})
    ctx.restore()
    bruno_trip(ctx, 760, FLOOR + 60, t)
    ctx.restore()
    # REC + progress bar
    circle(ctx, x - w / 2 + 50, y - h / 2 + 50, 14)
    src(ctx, "#ff3b3b", 1.0 if (lt % 1) < 0.6 else 0.2)
    ctx.fill()
    draw_text(ctx, "REC", x - w / 2 + 110, y - h / 2 + 50, 40, "#ffffff", 0)
    rrect(ctx, x - w / 2 + 30, y + h / 2 - 50, w - 60, 14, 7)
    src(ctx, "#ffffff", 0.4)
    ctx.fill()
    rrect(ctx, x - w / 2 + 30, y + h / 2 - 50, (w - 60) * ((lt * 0.8) % 1.4) / 1.4, 14, 7)
    src(ctx, "#ff3b3b")
    ctx.fill()
    # red circle on the foot
    rk = back((lt - 0.8) / 0.3)
    if rk > 0.02:
        fx, fy = x - w / 2 + (760 - 262 * 0.95 - 80) * sc, y - h / 2 + (FLOOR + 40 + oy) * sc
        ctx.save()
        ctx.translate(fx, fy)
        ctx.scale(rk, rk)
        ellipse(ctx, 0, 0, 120, 70)
        src(ctx, "#ff2b2b")
        ctx.set_line_width(12)
        ctx.stroke()
        ctx.restore()


# ---------------------------------------------------------------- shots

def s_votes(ctx, lt, d, t):
    vote_bars(ctx, lt * 1.2, t, ["PERDÓN", "ENFRENTAR", "VIDEO"], [0.2, 0.23, 0.57],
              ["#ff8ab8", "#ff6a5a", "#57c7ff"], win=2)


def s_day7(ctx, lt, d, t):
    burst(ctx, t, "#c8f0ff", "#a6e3ff", spin=0.25)
    cam(ctx, lt, d, 540, 1050, 1.0, 1.05)
    tito(ctx, 540, FLOOR + 100, 1.0, t, look=JAW, expr="determined", pose="fist", look_at=(0.3, -0.2))
    screen(ctx)
    calendar(ctx, 300, 560, 0.62, 7, lt)
    sticker(ctx, "FALTAN 3 DÍAS", 700, 470, lt - 0.4, "#57c7ff", fg="#ffffff", size=78, rot=0.05)


def s_search(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, 1080, 1.05, 1.12)
    u = ease_in_out(clamp(lt / d))
    x = 200 + 600 * u
    for i, lx in enumerate((260, 480, 700, 920)):  # locker doors pop open as he passes
        k = clamp((x - lx + 120) / 120)
        if k > 0:
            ctx.save()
            ctx.translate(lx - 90, 720)
            ctx.scale(1 - 0.75 * k, 1)
            rrect(ctx, 0, 0, 180, 700, 8)
            fs(ctx, "#3d7ad6", 7)
            ctx.restore()
            rrect(ctx, lx - 90 + 180 * (1 - 0.75 * k), 720, 180 * 0.75 * k, 700, 4)
            src(ctx, "#1d2240")
            ctx.fill()
    tito(ctx, x, FLOOR + 90, 0.85, t * 1.3, look=JAW, expr="determined", pose="walk", look_at=(1, 0))
    magnifier(ctx, x + 150, FLOOR + 90 - 520, 0.9, 0.4)
    screen(ctx)
    for i in range(3):
        k = back((lt - 0.3 - i * 0.35) / 0.3)
        if k > 0.02:
            draw_text(ctx, "?", 240 + i * 300, 480 + 30 * math.sin(t * 3 + i), 150, "#ffd23f", 12, scale=k,
                      rot=0.15 * (i - 1))


def s_found(ctx, lt, d, t):
    hallway(ctx, t)
    burst(ctx, t, "#ffe066", "#ffc23d", spin=0.5)
    cam(ctx, lt, d, 540, 1000, 1.2, 1.4, kick=0.08)
    phone_rec(ctx, 540, 950, 1.6 * spring(lt / 0.5), t)
    sparkles(ctx, t, [(380, 760), (700, 780), (540, 1180), (720, 1100)], 40)
    screen(ctx)
    sticker(ctx, "¡LO ENCONTRÓ!", 540, 330, lt - 0.2, "#7CE35B", size=120, rot=-0.04)
    confetti(ctx, lt - 0.2, 24)


def s_proof(ctx, lt, d, t):
    burst(ctx, t, "#3b3670", "#2b2457", spin=0.15)
    video_screen(ctx, 540, 1000, 820, 1100, t, lt)
    if lt > 0.9:
        sticker(ctx, "¡EL PIE DE BRUNO!", 540, 330, lt - 0.9, "#ff4f6a", fg="#ffffff", size=100, rot=-0.04)


def s_show_luna(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, 1080, 1.05, 1.15)
    luna(ctx, 790, FLOOR + 100, 0.95, t, expr="shock", pose="idle", look_at=(-1, 0.3))
    tito(ctx, 290, FLOOR + 100, 0.9, t, look=JAW, expr="meh", pose="phone", look_at=(1, 0))
    phone_rec(ctx, 290 + 235 * 0.9, FLOOR + 100 - 560 * 0.9, 0.7, t)


def s_sorry(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.25)
    hearts_rain(ctx, t, 6, 4)
    cam(ctx, lt, d, 540, FLOOR - 640, 1.35, 1.45, kick=0.03)
    luna(ctx, 540, FLOOR, 1.1, t, expr="love", pose="hair", look_at=(0, 0.2))
    screen(ctx)
    k = spring((lt - 0.4 * d) / 0.6)
    if k > 0.02:
        taped_invitation(ctx, 540, 1350 + 200 * (1 - k), 0.85 * k, -0.08)
    sticker(ctx, "PERDÓN, TITO", 540, 330, lt - 0.3, "#ff4f86", fg="#ffffff", size=110, rot=-0.04)


def s_bruno_laughed(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, 1100, 1.0, 1.08)
    crowd(ctx, t, 1.0, seed=9)
    shake(ctx, lt, 6, 10)
    bruno(ctx, 540, FLOOR + 160, 0.95, t, expr="shock", pose="idle", look_at=(0, 0))
    screen(ctx)
    for i in range(3):
        k = back((lt - 0.2 - i * 0.2) / 0.3)
        if k > 0.02:
            draw_text(ctx, "JA", 220 + i * 320, 470 + 40 * (i % 2) + 12 * math.sin(t * 8 + i), 120, "#ffffff", 12,
                      scale=k, rot=0.15 * (i - 1))
    sticker(ctx, "¡AHORA DE BRUNO!", 540, 330, lt - 0.5, "#ffd23f", size=96, rot=0.04)


def s_bruno_red(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, FLOOR - 700, 2.1, 2.3, kick=0.03)
    bruno(ctx, 540, FLOOR, 1.0, t, expr="shock", pose="idle", look_at=(0, 0.3))
    k = clamp(lt / 0.8)
    ellipse(ctx, 540, FLOOR - 775, 112, 128)  # red face of shame
    src(ctx, "#ff2b2b", 0.4 * k)
    ctx.fill()
    for i in range(2):  # sweat drops
        dd = (t * 0.9 + i * 0.5) % 1
        ellipse(ctx, 540 + (-1) ** i * 165, FLOOR - 860 + 120 * dd, 12, 18)
        fs(ctx, "#8fd8ff", 3, alpha=1 - dd)
    screen(ctx)
    sticker(ctx, "¡QUÉ VERGÜENZA!", 540, 330, lt - 0.3, "#ff4f6a", fg="#ffffff", size=104, rot=0.04)


def s_apple(ctx, lt, d, t):
    burst(ctx, t, "#c8ffd0", "#a6f0b4", spin=0.3)
    face_cam(ctx, lt, d, 1.9, dy=120, kick=0.04)
    bites = min(6, int(lt * 4))
    chew = abs(math.sin(t * 12))
    tito(ctx, 540, FLOOR, 1.0, t, look=look(jaw_sq=0.15 * lt / d), expr="determined",
         extra={"tilt": 0.03 * math.sin(t * 12)})
    apple(ctx, 760, HEAD_Y + 200 - 10 * chew, 0.9, bites)
    screen(ctx)
    draw_text(ctx, "x%d" % (10 * (1 + bites)), 820, 360, 130, "#ffffff", 12, rot=0.06)


def s_chin_push(ctx, lt, d, t):
    burst(ctx, t, "#ffd0a8", "#ffb27a", spin=0.3)
    face_cam(ctx, lt, d, 1.5, dy=180, kick=0.04)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(jaw_sq=0.15 + 0.2 * lt / d), expr="determined", pose="chin_push",
         extra={"effort": 0.5 + 0.3 * abs(math.sin(t * 7))})
    screen(ctx)
    draw_text(ctx, "x%d" % (100 + int(lt * 40)), 820, 360, 130, "#ffffff", 12, rot=0.06)


def s_super_jaw(ctx, lt, d, t):
    burst(ctx, t, "#ffe066", "#ffc23d", spin=0.6)
    speed_lines(ctx, t, W / 2, 1000, 34, 0.3)
    q = 0.35 + 0.65 * ease_out(clamp((lt - 0.2) / 0.5))
    face_cam(ctx, lt, d, 2.1, dy=150, z2=2.35, kick=0.12)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(jaw_sq=q), expr="sly", extra={"tilt": -0.1 * q})
    jy = HEAD_Y + 150
    sparkles(ctx, t, [(400, jy), (680, jy), (540, jy + 50), (430, jy - 80)], 40)
    screen(ctx)
    sticker(ctx, "MANDÍBULA DE ACERO", 540, 330, lt - 0.5, "#ffd23f", size=96, rot=-0.04)
    confetti(ctx, lt - 0.5, 36)


def s_luna_blush(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.3)
    hearts_rain(ctx, t, 10, 6)
    cam(ctx, lt, d, 540, 1100, 1.0, 1.08)
    tito(ctx, 300, FLOOR + 120, 0.88, t, look=SUPER, expr="sly", look_at=(1, 0))
    luna(ctx, 790, FLOOR + 120, 0.92, t, expr="love", pose="hair", look_at=(-1, 0), extra={"blush": 1})
    for i in range(3):
        k = spring((lt - 0.3 - i * 0.2) / 0.5)
        if k > 0.02:
            heart(ctx, 700 + i * 70, 760 - i * 70 - 40 * lt, 34 * k)
            fs(ctx, "#ff4f86", 5)


OPTIONS = [("OJERAS", "#8fd3ff", 0, 3.0), ("BARBA", "#c8a27a", 90, 2.6), ("ROPA", "#c9a6ff", 330, 1.3)]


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
    tito(ctx, 0, 0, 1.0, t, look=SUPER, expr="meh")
    ctx.restore()
    draw_text(ctx, "ABC"[i], w * 0.14, -40, 110, "#ffffff", 12)
    draw_text(ctx, name, w * 0.22, 60, 90, "#ffffff", 12)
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
    dict(text="Ustedes eligieron... buscar el video.", hl=["eligieron", "video"], shots=[
        dict(name="votos", draw=s_votes, sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "~riser", 0.25, 0.8),
                                                 (0.8, "ui_confirm_0", 0.6)))]),
    dict(text="Día siete. Faltan tres días para la fiesta.", hl=["siete", "fiesta"], shots=[
        dict(name="dia7", draw=s_day7, trans="whip", sfx=sfx((0, "~whoosh", 0.4, 0.25), (0.1, "ui_drop_0", 0.5)))]),
    dict(text="Tito revisó casillero por casillero...", hl=["casillero"], shots=[
        dict(name="busca", draw=s_search, trans="whip",
             sfx=sfx(*[(0.3 + i * 0.45, "door_open_%d" % (i % 2), 0.35) for i in range(4)]))]),
    dict(text="¡y encontró el celular!", hl=["celular"], shots=[
        dict(name="encontro", draw=s_found, trans="zoom", flash=True,
             sfx=sfx((0, "~sparkle", 0.6, 1.0), (0.05, "ui_confirm_1", 0.5)))]),
    dict(text="El video lo mostraba todo: el pie de Bruno.", hl=["video", "pie"], shots=[
        dict(name="prueba", draw=s_proof, trans="zoom", sfx=sfx((0.6, "bodyfall_1", 0.4), (0.9, "~ding", 0.5, 0.6)))]),
    dict(text="Tito se lo mostró a Luna...", hl=["Luna"], shots=[
        dict(name="a_luna", draw=s_show_luna, trans="whip", sfx=sfx((0.3, "~whoosh", 0.3, 0.3)))]),
    dict(text="y ella le pidió perdón... y pegó la invitación.", hl=["perdón", "invitación"], shots=[
        dict(name="perdon", draw=s_sorry, trans="zoom", sfx=sfx((0.2, "~sparkle", 0.4, 1.2), (1.4, "ui_pop_1", 0.5)))]),
    dict(text="Ahora todo el pasillo se rió... de Bruno.", hl=["rió", "Bruno"], shots=[
        dict(name="risa_bruno", draw=s_bruno_laughed, trans="zoom",
             sfx=sfx((0.1, "ui_scratch_1", 0.3), (0.3, "~boing", 0.3, 0.5)))]),
    dict(text="Bruno se puso rojo de vergüenza.", hl=["rojo", "vergüenza"], shots=[
        dict(name="bruno_rojo", draw=s_bruno_red, trans="zoom", sfx=sfx((0.2, "~fail", 0.4, 1.2)))]),
    dict(text="Feliz, Tito siguió entrenando la mandíbula...", hl=["entrenando", "mandíbula"], shots=[
        dict(name="manzana", draw=s_apple, w=1.0, trans="whip",
             sfx=sfx(*[(0.25 + i * 0.25, "plate_%d" % (i % 5), 0.2) for i in range(6)])),
        dict(name="empuja", draw=s_chin_push, w=1.0, trans="drop",
             sfx=sfx(*[(0.2 + i * 0.45, "cloth_%d" % (i % 5), 0.3) for i in range(4)]))]),
    dict(text="hasta que le apareció... ¡una mandíbula súper marcada!", hl=["súper", "marcada"], gap=0.5, shots=[
        dict(name="super_mandibula", draw=s_super_jaw, flash=True,
             sfx=sfx((0.2, "metal_heavy_1", 0.5), (0.25, "~sparkle", 0.7, 1.6), (0.3, "ui_confirm_1", 0.4)))]),
    dict(text="Y Luna... se sonrojó.", hl=["Luna", "sonrojó"], shots=[
        dict(name="sonrojo", draw=s_luna_blush, trans="whip", sfx=sfx((0.3, "~sparkle", 0.4, 1.0)))]),
    dict(text="¿Qué arregla mañana? ¿Ojeras, barba o ropa? Comenta: A, B o C.", hl=["ojeras", "barba", "ropa"],
         shots=[
        dict(name="voto", draw=s_vote, trans="zoom", sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "ui_pop_1", 0.5),
                                                             (0.2, "ui_pop_2", 0.5), (0.35, "ui_pop_3", 0.5)))]),
]


def hud_at(t, shots):
    """DÍA 7. LUNA 0 -> 45 % when she says sorry; GLOW UP 80 -> 90 % at the super jaw."""
    start = {s["name"]: s["start"] for s in shots}
    out = dict(ep=7, glow=80, love=0, label="DÍA")
    if t >= start["perdon"] + 0.6:
        out.update(love=45, love_from=0, love_t=(t - start["perdon"] - 0.6) / 1.2)
    if t >= start["super_mandibula"] + 0.3:
        out.update(glow=90, glow_from=80, glow_t=(t - start["super_mandibula"] - 0.3) / 1.0)
    return out


def music_sections(shots):
    st = {s["name"]: s["start"] for s in shots}
    return [(0, "hype"), (st["busca"], "build"), (st["encontro"], "drop"), (st["a_luna"], "calm"),
            (st["risa_bruno"], "hype"), (st["manzana"], "build"), (st["super_mandibula"], "drop"),
            (st["voto"], "hype")]
