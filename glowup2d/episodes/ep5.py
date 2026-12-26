"""GLOW UP - Día 5: "La uniceja" (the viewers voted UNICEJA). One short = one day.

Slower again than day 4 (the user asked): slower voice, longer pauses, one idea per shot, at most one sticker.
Beat: the unibrow is a worm -> a bird tries to eat it -> one plucked hair makes him scream across town ->
a brow expert: hot wax (ZAS!), then hair by hair -> two perfect brows -> eyebrow duel with Bruno (Bruno gets a
cramp) -> Tito raises one brow at Luna and she turns red as a tomato.
"""
import math

from chars import UGLY, bruno, luna, tito
from episodes.ep1 import cam, comment_icon, confetti, face_cam, shake
from episodes.ep2 import gym_blur, vote_bars
from episodes.ep3 import counter_bath, counter_front
from episodes.ep4 import chair_back, chair_front
from gfx import (screen, INK, W, H, back, circle, clamp, draw_text, ease_in_out, ease_out, ellipse, fs, heart,
                 impact_star, line, poly, rrect, smooth, sparkles, speed_lines, spring, src, star, sticker, wob)
from scenes import FLOOR, burst, calendar, gym, hallway, hearts_rain, invitation, street

EP = 5
END_HOLD = 1.8
SPEED = 0.86
GAP = 0.45
MUSIC_GAIN = 0.14
VIGNETTE = 0.30
WARM = 0.03


def look(**kw):
    L = dict(UGLY, belly=0.0, abs=1.0, dirty=0.0, drool=0.0, flies=0, stink=0.0, outfit="tee", pimples=0.0,
             boss=0.0, teeth=0.0, green=0.0)
    L.update(kw)
    return L


UNI = look()
NICE = look(unibrow=0.0)
BROW_Y = FLOOR - 520 - 62  # Tito's brow line when drawn at (540, FLOOR), size 1


# ---------------------------------------------------------------- props

def bird(ctx, x, y, s, t, peck=0.0, flap=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.rotate(0.5 * peck)
    ellipse(ctx, 0, 0, 60, 48)
    fs(ctx, "#57c7ff", 7)
    ellipse(ctx, 10, 14, 36, 26)
    src(ctx, "#bfeaff")
    ctx.fill()
    a = math.sin(t * 30) * 0.7 if flap else 0.2
    ctx.save()
    ctx.translate(15, -10)
    ctx.rotate(-0.4 + a)
    ellipse(ctx, 28, 0, 40, 18)
    fs(ctx, "#3fa7e8", 6)
    ctx.restore()
    poly(ctx, [(-52, -8), (-96, 4), (-52, 14)])
    fs(ctx, "#ffb12b", 5)
    circle(ctx, -28, -14, 10)
    fs(ctx, "#ffffff", 4)
    circle(ctx, -31, -14, 5)
    src(ctx, INK)
    ctx.fill()
    for lx in (-8, 14):
        line(ctx, [(lx, 44), (lx, 70)], 5, "#ffb12b")
    ctx.restore()


def tweezers(ctx, x, y, s=1.0, rot=0.0, open_=0.3):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    for side in (-1, 1):
        poly(ctx, [(0, 0), (side * (10 + 14 * open_), 170), (side * (2 + 14 * open_), 175), (side * -4, 0)])
        fs(ctx, "#cfd8e3", 5)
    ctx.restore()


def hand(ctx, x, y, s=1.0, rot=0.0):
    """The expert's hand, with pink nails."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    rrect(ctx, -60, 0, 120, 260, 50)
    fs(ctx, "#f2c29a", 8)
    for i in range(3):
        rrect(ctx, -54 + i * 38, -70, 34, 100, 16)
        fs(ctx, "#f2c29a", 7)
        rrect(ctx, -50 + i * 38, -66, 26, 26, 10)
        fs(ctx, "#ff6aa8", 4)
    ctx.restore()


def wax_strip(ctx, x, y, rot, hairs=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    rrect(ctx, -90, -30, 180, 60, 10)
    fs(ctx, "#ffe9b8", 6)
    if hairs:
        for i in range(9):
            hx = -70 + i * 17
            line(ctx, [(hx, 26), (hx + 4, 10)], 5, "#3a2418")
    ctx.restore()


def salon(ctx, t, sign="CEJAS", sign_color="#ff6aa8"):
    src(ctx, "#ffd9e8")
    ctx.paint()
    for i in range(8):
        line(ctx, [(i * 150 + 40, 0), (i * 150 + 40, FLOOR)], 6, "#ffc8dd")
    rrect(ctx, 610, 260, 380, 520, 30)  # mirror with bulbs
    fs(ctx, "#f2d06b", 10)
    rrect(ctx, 650, 300, 300, 440, 16)
    src(ctx, "#e8f6ff")
    ctx.fill()
    for i in range(6):
        for x in (630, 970):
            circle(ctx, x, 300 + i * 85, 16)
            fs(ctx, "#fff6c8", 4)
    rrect(ctx, 120, 240, 380, 140, 20)
    fs(ctx, sign_color, 8)
    draw_text(ctx, sign, 310, 310, 100 if len(sign) <= 6 else 70, "#ffffff", 0)
    ctx.rectangle(-100, FLOOR, W + 200, H)
    fs(ctx, "#f4e3ea", 6)
    for i in range(-4, 12):
        line(ctx, [(i * 160, FLOOR), (i * 160 - 200, H)], 3, "#e3c9d4")


def worm_face(ctx, t):
    """Tiny eyes at the left end of the unibrow: it looks alive."""
    x, y = 540 - 104, BROW_Y + wob(t, 1.6, 18, 0)
    blink = (t % 2.5) < 0.12
    for dx in (-8, 10):
        ellipse(ctx, x + dx, y - 2, 8, 2 if blink else 9)
        fs(ctx, "#ffffff", 2.5)
        if not blink:
            circle(ctx, x + dx + 2, y, 3.5)
            src(ctx, INK)
            ctx.fill()


def sound_waves(ctx, x, y, lt, n=4, color="#ffffff"):
    for i in range(n):
        k = (lt * 1.4 + i / n) % 1
        ctx.arc(x, y, 80 + 520 * k, -0.6, 0.6)
        src(ctx, color, 1 - k)
        ctx.set_line_width(14 * (1 - k) + 2)
        ctx.stroke()
        ctx.arc(x, y, 80 + 520 * k, math.pi - 0.6, math.pi + 0.6)
        ctx.stroke()


# ---------------------------------------------------------------- shots

def s_votes(ctx, lt, d, t):
    vote_bars(ctx, lt * 1.2, t, ["UNICEJA", "OJERAS", "PAPADA"], [0.48, 0.29, 0.23],
              ["#c9a6ff", "#8fd3ff", "#ffb27a"], win=0)


def s_uni_wins(ctx, lt, d, t):
    burst(ctx, t, "#d9c2ff", "#c9a6ff", spin=0.35)
    face_cam(ctx, lt, d, 2.6, dy=-60)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(wiggle=2.0), expr="shock")
    screen(ctx)
    sticker(ctx, "LA UNICEJA", 540, 330, lt - 0.3, "#9b6bff", fg="#ffffff", size=130, rot=-0.05)


def s_day5(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.25)
    hearts_rain(ctx, t, 8, 5)
    cam(ctx, lt, d, 540, 1000, 1.0)
    luna(ctx, 780, FLOOR + 140, 1.0, t, expr="smile", pose="hair", look_at=(-0.5, 0))
    k = spring(lt / 0.8)
    invitation(ctx, 330, 1050 - 300 * (1 - k), 0.95 * (0.5 + 0.5 * k), -0.1 + 0.3 * (1 - k))
    screen(ctx)
    calendar(ctx, 300, 560, 0.62, 5, lt)
    sticker(ctx, "FALTAN 5 DÍAS", 700, 470, lt - 0.4, "#ff4f86", fg="#ffffff", size=78, rot=0.05)


def s_worm(ctx, lt, d, t):
    src(ctx, "#3a3458")
    ctx.paint()
    face_cam(ctx, lt, d, 3.0, dy=-70, z2=3.3, kick=0.05)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(wiggle=3.0), expr="meh")
    if lt > 0.4 * d:
        worm_face(ctx, t)
    screen(ctx)
    if lt > 0.5 * d:
        sticker(ctx, "¿UN GUSANO?", 540, 1350, lt - 0.5 * d, "#7CE35B", size=110, rot=0.05)


def s_bird(ctx, lt, d, t):
    street(ctx, t)
    cam(ctx, lt, d, 540, FLOOR - 560, 1.6, kick=0.04)
    land = 0.4 * d
    tito(ctx, 540, FLOOR, 1.0, t, look=look(wiggle=2.5), expr="shock" if lt > land else "meh", look_at=(0, -1))
    if lt < land:
        u = ease_out(lt / land)
        bird(ctx, 1200 - 560 * u, 300 + (BROW_Y - 120 - 300) * u, 1.0, t)
    else:
        peck = abs(math.sin((lt - land) * 9))
        bird(ctx, 640, BROW_Y - 120, 1.0, t, peck=peck, flap=False)
    screen(ctx)
    if lt > land + 0.3:
        sticker(ctx, "¡ÑAM!", 760, 360, lt - land - 0.3, "#57c7ff", fg="#ffffff", size=130, rot=0.06)


def s_tweezers_try(ctx, lt, d, t):
    counter_bath(ctx, t)
    cam(ctx, lt, d, 540, 1000, 1.5, 1.7, kick=0.04)
    tito(ctx, 540, FLOOR, 1.0, t, look=UNI, expr="determined")
    counter_front(ctx)
    u = ease_in_out(clamp(lt / (0.6 * d)))
    tweezers(ctx, 820 - 220 * u, 1150 - 290 * u, 0.9, 0.6 - 0.2 * u, 0.4 * (1 - u))


def s_scream(ctx, lt, d, t):
    burst(ctx, t, "#ff8a7a", "#ff6a5a", spin=0.8)
    shake(ctx, lt, 20, 1.2)
    face_cam(ctx, lt, d, 2.2, dy=40, kick=0.12)
    tito(ctx, 540, FLOOR, 1.0, t, look=UNI, expr="shock", extra={"effort": 0.8})
    screen(ctx)
    sound_waves(ctx, 540, 1150, lt)
    sticker(ctx, "¡AAAAY!", 540, 330, lt - 0.05, "#ffd23f", size=150, rot=-0.06)


def s_town(ctx, lt, d, t):
    street(ctx, t)
    cam(ctx, lt, d, 540, 900, 1.0, 1.1)
    shake(ctx, lt, 10, d)
    for i in range(6):  # birds flying away scared
        u = clamp((lt - i * 0.08) / 1.2)
        bird(ctx, 200 + i * 130 + 300 * u, 700 - 120 * (i % 2) - 600 * u, 0.6, t + i)
    screen(ctx)
    sound_waves(ctx, 540, 1100, lt * 0.8, 4, "#ffd23f")


def s_expert(ctx, lt, d, t):
    salon(ctx, t)
    cam(ctx, lt, d, 540, FLOOR - 400, 1.3, 1.45, kick=0.04)
    chair_back(ctx, 540, FLOOR + 220)
    tito(ctx, 540, FLOOR + 220, 1.0, t, look=UNI, expr="sad", extra={"no_shadow": 1})
    chair_front(ctx, 540, FLOOR + 220)
    screen(ctx)
    u = ease_out(clamp((lt - 0.4) / 0.6))
    hand(ctx, 1250 - 330 * u, 980, 1.2, -0.5)
    tweezers(ctx, 1180 - 330 * u, 900, 1.0, -0.9, 0.2)


def s_wax(ctx, lt, d, t):
    salon(ctx, t)
    rip = 0.55 * d
    after = lt > rip
    shake(ctx, lt - rip, 26, 0.4)
    face_cam(ctx, lt, d, 2.6, dy=-30, kick=0.05)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(brow_gap=1.0 if after else 0.0),
         expr="shock" if after else "sad", extra={"effort": 0.9 if after else 0})
    if not after:
        wax_strip(ctx, 540, BROW_Y, 0.0)
    else:
        k = clamp((lt - rip) / 0.5)
        wax_strip(ctx, 540 + 420 * k, BROW_Y - 300 * k, -1.2 * k, hairs=True)
    screen(ctx)
    if after:
        speed_lines(ctx, t, W / 2, 900, 34, 0.4 * (1 - clamp((lt - rip) / 0.8)))
        sticker(ctx, "¡ZAS!", 540, 330, lt - rip, "#ff4f6a", fg="#ffffff", size=170, rot=-0.08)


def s_pluck(ctx, lt, d, t):
    salon(ctx, t)
    u = clamp(lt / (0.85 * d))
    face_cam(ctx, lt, d, 3.0, dy=-60, kick=0.03)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(brow_gap=1.0, unibrow=1.0 - 0.6 * u, wiggle=0.3), expr="sad")
    pk = (lt * 3) % 1
    side = 1 if int(lt * 3) % 2 else -1
    tx = 540 + side * 80
    tweezers(ctx, tx + 40, BROW_Y - 178 - 60 * pk, 0.9, 0.25, 0.4 * (1 - pk))
    if pk > 0.3:
        line(ctx, [(tx + 40, BROW_Y - 60 - 120 * pk), (tx + 44, BROW_Y - 80 - 120 * pk)], 4, "#3a2418")
    screen(ctx)
    draw_text(ctx, "x%d" % (1 + int(lt * 3)), 860, 360, 130, "#ffffff", 12, rot=0.06)


def s_reveal(ctx, lt, d, t):
    burst(ctx, t, "#ffe066", "#ffc23d", spin=0.5)
    on = lt > 0.35 * d
    if on:
        speed_lines(ctx, t, W / 2, 1000, 30, 0.25)
    face_cam(ctx, lt, d, 2.4, dy=-10, z2=2.7, kick=0.1)
    tito(ctx, 540, FLOOR, 1.0, t, look=NICE if on else look(brow_gap=1.0, unibrow=0.4), expr="grin" if on else "meh")
    if on:
        sparkles(ctx, t, [(430, BROW_Y - 20), (660, BROW_Y - 30)], 30)
    screen(ctx)
    if on:
        sticker(ctx, "CEJAS PERFECTAS", 540, 330, lt - 0.35 * d, "#ffd23f", size=96, rot=-0.04)
        confetti(ctx, lt - 0.35 * d, 30)


def s_duel(ctx, lt, d, t):
    gym(ctx, t)
    cam(ctx, lt, d, 560, FLOOR - 540, 1.5, kick=0.04)
    tito(ctx, 320, FLOOR, 1.0, t, look=NICE, expr="meh", look_at=(1, 0))
    up = ease_out(clamp((lt - 0.3 * d) / 0.4))
    bruno(ctx, 790, FLOOR + 230, 0.95, t, expr="smug", pose="idle", look_at=(-1, 0), extra={"brow_up": up})


def s_tito_brow(ctx, lt, d, t):
    gym_blur(ctx, 0.1)
    face_cam(ctx, lt, d, 2.6, dy=-20, z2=2.8, kick=0.03)
    on = lt > 0.3 * d
    tito(ctx, 540, FLOOR, 1.0, t, look=NICE, expr="sly" if on else "meh", look_at=(0.6, 0))
    if on:
        k = clamp((lt - 0.3 * d) / 0.4)
        star(ctx, 540 + 80, BROW_Y - 40, 26 * back(k) + 4 * math.sin(t * 9), 0.22)
        fs(ctx, "#ffffff", 4)


def s_cramp(ctx, lt, d, t):
    gym_blur(ctx, 0.1)
    shake(ctx, lt - 0.4 * d, 14, 1.0)
    cam(ctx, lt, d, 540, FLOOR - 760 + 40, 2.2, 2.4, kick=0.03)
    up = 1.0 + 0.5 * ease_out(clamp(lt / (0.4 * d)))
    cr = lt > 0.4 * d
    bruno(ctx, 540, FLOOR, 1.0, t, expr="shock" if cr else "smug", look_at=(-0.5, 0),
          extra={"brow_up": up, "twitch": 1.0 if cr else 0.0})
    screen(ctx)
    if cr:
        sticker(ctx, "¡CALAMBRE!", 540, 330, lt - 0.4 * d, "#ff4f6a", fg="#ffffff", size=130, rot=-0.05)


def s_hall_brow(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, 1080, 1.0, 1.1)
    on = lt > 0.4 * d
    tito(ctx, 300, FLOOR + 80, 0.82, t, look=NICE, expr="sly" if on else "meh", look_at=(1, 0))
    luna(ctx, 780, FLOOR + 80, 0.92, t, expr="smile", pose="idle", look_at=(-1, 0))
    if on:
        star(ctx, 300 + 70 * 0.82, FLOOR + 80 - 0.82 * 600, 20, 0.22)
        fs(ctx, "#ffffff", 4)


def s_tomato(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.35)
    hearts_rain(ctx, t, 12, 6)
    s = 1.2
    cam(ctx, lt, d, 540, FLOOR - 690 * s + 60, 1.9, 2.05)
    luna(ctx, 540, FLOOR, s, t, expr="love" if lt > 0.3 else "shock", pose="hair", look_at=(-0.5, 0))
    red = ease_in_out(clamp((lt - 0.2) / 0.6))
    hy = FLOOR - 720 * s
    for side in (-1, 1):
        ellipse(ctx, 540 + side * 62 * s, hy + 46 * s, 40 * s, 24 * s)
        src(ctx, "#ff3b3b", 0.55 * red)
        ctx.fill()
    for i in range(3):  # steam
        k = (lt * 1.2 + i / 3) % 1
        circle(ctx, 540 + (i - 1) * 90 * s, hy - 170 * s - 160 * k, 30 * (1 - k) + 10)
        src(ctx, "#ffffff", 0.7 * (1 - k) * red)
        ctx.fill()
    screen(ctx)
    if lt > 0.6:
        sticker(ctx, "TOMATE", 540, 330, lt - 0.6, "#ff3b3b", fg="#ffffff", size=140, rot=-0.05)


def s_still(ctx, lt, d, t, which):
    src(ctx, "#3a3458")
    ctx.paint()
    dy, z, cy, rx, ry = {"ojeras": (10, 3.4, 900, 420, 250), "papada": (190, 2.6, 960, 400, 200),
                         "barba": (110, 2.8, 1000, 380, 230)}[which]
    face_cam(ctx, lt, d, z, dy=dy, kick=0.1)
    tito(ctx, 540, FLOOR, 1.0, t, look=NICE, expr="meh")
    screen(ctx)
    k = back(lt / 0.25)
    ctx.save()
    ctx.translate(540, cy)
    ctx.scale(k, k)
    ellipse(ctx, 0, 0, rx, ry)
    src(ctx, "#e5403a")
    ctx.set_line_width(16)
    ctx.stroke()
    ctx.restore()


def s_still_bags(ctx, lt, d, t):
    s_still(ctx, lt, d, t, "ojeras")


def s_still_chin(ctx, lt, d, t):
    s_still(ctx, lt, d, t, "papada")


def s_still_beard(ctx, lt, d, t):
    s_still(ctx, lt, d, t, "barba")


OPTIONS = [("OJERAS", "#8fd3ff", 0, 3.0), ("PAPADA", "#ffb27a", 170, 2.2), ("BARBA", "#c8a27a", 90, 2.6)]


def option_panel(ctx, i, x, y, w, h, t, lt, lit):
    name, col, dy, z = OPTIONS[i]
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
    zz = z * 0.42
    ctx.translate(-w * 0.18, 0)
    ctx.scale(zz, zz)
    ctx.translate(0, 520 - dy)
    tito(ctx, 0, 0, 1.0, t, look=NICE, expr="meh")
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
    tito(ctx, 200, 1920, 0.5, t, look=NICE, expr="smile", pose="point")


# ---------------------------------------------------------------- the story

def sfx(*ev):
    return list(ev)


SENTENCES = [
    dict(text="Ustedes votaron... y ganó la uniceja.", hl=["votaron", "uniceja"], shots=[
        dict(name="votos", draw=s_votes, w=1.2, sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "~riser", 0.25, 0.9),
                                                        (0.9, "ui_confirm_0", 0.6))),
        dict(name="uniceja", draw=s_uni_wins, trans="zoom", sfx=sfx((0, "punch_0", 0.5), (0.1, "~boing", 0.5, 0.7)))]),
    dict(text="Día cinco. Faltan cinco días para la fiesta de Luna.", hl=["cinco", "fiesta"], shots=[
        dict(name="dia5", draw=s_day5, trans="whip", sfx=sfx((0, "~whoosh", 0.4, 0.25), (0.1, "ui_drop_0", 0.5),
                                                             (0.5, "~sparkle", 0.4, 1.0)))]),
    dict(text="La uniceja de Tito era tan peluda... que parecía un gusano.", hl=["peluda", "gusano"], shots=[
        dict(name="gusano", draw=s_worm, trans="zoom", sfx=sfx((0.2, "~boing", 0.3, 0.6), (1.6, "ui_question_0", 0.4)))]),
    dict(text="Hasta un pájaro intentó comérsela.", hl=["pájaro"], shots=[
        dict(name="pajaro", draw=s_bird, trans="whip", sfx=sfx((0, "bird_0", 0.5), (0.3, "~whoosh", 0.3, 0.4),
                                                               (1.0, "bird_1", 0.5),
                                                               *[(1.0 + i * 0.12, "~tick", 0.35, 0.05) for i in range(6)]))]),
    dict(text="Primero intentó sacarse un pelo con una pinza.", hl=["pelo", "pinza"], shots=[
        dict(name="pinza", draw=s_tweezers_try, trans="whip", sfx=sfx((0, "~whoosh", 0.3, 0.25), (1.2, "metal_0", 0.3)))]),
    dict(text="Y gritó tan fuerte... que se escuchó en todo el pueblo.", hl=["gritó", "pueblo"], shots=[
        dict(name="grito", draw=s_scream, w=1.0, flash=True, sfx=sfx((0, "punch_1", 0.5), (0, "~fail", 0.5, 1.4))),
        dict(name="pueblo", draw=s_town, w=1.1, trans="zoom",
             sfx=sfx((0, "bird_2", 0.5), (0.2, "bird_3", 0.5), (0.4, "bird_0", 0.4)))]),
    dict(text="Así que fue donde una experta en cejas.", hl=["experta", "cejas"], shots=[
        dict(name="experta", draw=s_expert, trans="whip", sfx=sfx((0, "door_open_0", 0.4), (0.6, "~sparkle", 0.3, 0.8)))]),
    dict(text="Cera caliente... y, ¡zas!", hl=["cera", "zas"], gap=0.3, shots=[
        dict(name="cera", draw=s_wax, trans="zoom", sfx=sfx((0.2, "cloth_0", 0.4), (1.25, "cloth_3", 0.9),
                                                            (1.25, "punch_2", 0.5), (1.3, "~whoosh", 0.6, 0.3)))]),
    dict(text="Después, pelo por pelo, le dio forma.", hl=["pelo", "forma"], shots=[
        dict(name="forma", draw=s_pluck, trans="drop",
             sfx=sfx(*[(0.33 * i + 0.1, "~pop", 0.25, 0.06) for i in range(9)]))]),
    dict(text="Y cuando se miró al espejo... tenía dos cejas perfectas.", hl=["espejo", "perfectas"], gap=0.5, shots=[
        dict(name="cejas", draw=s_reveal, flash=True, sfx=sfx((0.2, "~riser", 0.3, 1.0), (1.1, "~sparkle", 0.7, 1.6),
                                                              (1.15, "~ding", 0.5, 1.0), (1.2, "ui_confirm_1", 0.4)))]),
    dict(text="En el gimnasio, Bruno le levantó una ceja para burlarse...", hl=["Bruno", "ceja"], shots=[
        dict(name="duelo", draw=s_duel, trans="whip", sfx=sfx((0, "~whoosh", 0.4, 0.25), (1.3, "~boing", 0.3, 0.4)))]),
    dict(text="...pero Tito levantó la suya mucho mejor.", hl=["mejor"], shots=[
        dict(name="tito_ceja", draw=s_tito_brow, trans="zoom", sfx=sfx((0.6, "~ding", 0.4, 0.8), (0.65, "~sparkle", 0.3, 0.6)))]),
    dict(text="Bruno lo intentó otra vez... y le dio un calambre en la cara.", hl=["intentó", "calambre"], shots=[
        dict(name="calambre", draw=s_cramp, trans="zoom", sfx=sfx((0.2, "~strain", 0.4, 1.2), (1.5, "~buzz", 0.35, 1.0),
                                                                  (1.5, "ui_glitch_0", 0.4)))]),
    dict(text="En el pasillo, Tito le levantó una ceja a Luna...", hl=["pasillo", "Luna"], shots=[
        dict(name="pasillo", draw=s_hall_brow, trans="whip", sfx=sfx((0, "~whoosh", 0.4, 0.25), (1.2, "~ding", 0.4, 0.6)))]),
    dict(text="...y Luna se puso roja como un tomate.", hl=["roja", "tomate"], shots=[
        dict(name="tomate", draw=s_tomato, trans="zoom", sfx=sfx((0.2, "~sparkle", 0.5, 1.4), (0.6, "ui_pop_1", 0.4)))]),
    dict(text="Pero todavía le quedan las ojeras, la papada y la barba.", hl=["ojeras", "papada", "barba"], shots=[
        dict(name="falta1", draw=s_still_bags, w=1.3, sfx=sfx((0, "ui_error_0", 0.35))),
        dict(name="falta2", draw=s_still_chin, w=1.1, sfx=sfx((0, "ui_error_1", 0.35))),
        dict(name="falta3", draw=s_still_beard, w=1.2, sfx=sfx((0, "ui_error_2", 0.35)))]),
    dict(text="¿Qué le cambiamos mañana? Comenta: A, B o C.", hl=["mañana", "comenta"], shots=[
        dict(name="voto", draw=s_vote, trans="zoom", sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "ui_pop_1", 0.5),
                                                           (0.2, "ui_pop_2", 0.5), (0.35, "ui_pop_3", 0.5)))]),
]


def hud_at(t, shots):
    """DÍA 5. GLOW UP 55 -> 70 % at the perfect brows; LUNA 22 -> 32 % when she turns red."""
    start = {s["name"]: s["start"] for s in shots}
    out = dict(ep=5, glow=55, love=22, label="DÍA")
    if t >= start["cejas"] + 1.0:
        out.update(glow=70, glow_from=55, glow_t=(t - start["cejas"] - 1.0) / 1.0)
    if t >= start["tomate"]:
        out.update(love=32, love_from=22, love_t=(t - start["tomate"]) / 1.0)
    return out


def music_sections(shots):
    st = {s["name"]: s["start"] for s in shots}
    return [(0, "hype"), (st["pinza"], "calm"), (st["experta"], "build"), (st["cejas"], "stop"),
            (st["cejas"] + 1.0, "drop"), (st["calambre"], "hype"), (st["falta1"], "calm"), (st["voto"], "hype")]
