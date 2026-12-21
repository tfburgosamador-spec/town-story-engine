"""GLOW UP - Día 4: "Los dientes" (the viewers voted DIENTES). One short = one day.

Even slower than day 3 (the user asked): slower voice, longer pauses, one idea per shot and at most one sticker.
Beat: green teeth -> a plant dies -> the dentist faints -> cleaning, braces overnight, whitening -> the best smile in
town -> Bruno's teeth look yellow next to it -> Luna drops her books.
"""
import math

import cairo

from chars import UGLY, bruno, luna, stink, tito
from episodes.ep1 import cam, comment_icon, confetti, face_cam, shake
from episodes.ep2 import gym_blur, vote_bars
from episodes.ep3 import counter_bath, counter_front
from gfx import (screen, INK, W, H, back, circle, clamp, draw_text, ease_in_out, ease_out, ellipse, fs, heart,
                 impact_star, line, mix, poly, rrect, smooth, sparkles, speed_lines, spring, src, star, sticker)
from scenes import FLOOR, burst, calendar, gym, hallway, hearts_rain, invitation

EP = 4
END_HOLD = 1.6
SPEED = 0.93
GAP = 0.35
MUSIC_GAIN = 0.14
VIGNETTE = 0.30
WARM = 0.03


def look(green=1.0, teeth=1.0, braces=0, outfit="tee"):
    return dict(UGLY, belly=0.0, abs=1.0, dirty=0.0, drool=0.0, flies=0, stink=0.0, outfit=outfit,
                pimples=0.0, boss=0.0, teeth=teeth, green=green, braces=braces)


GREEN = look()
PERFECT = look(0.0, 0.0)
MOUTH = (540, FLOOR - 520 + 108)  # Tito's mouth when drawn at (540, FLOOR), size 1


# ---------------------------------------------------------------- props and places

def plant(ctx, x, y, s, wilt, t):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    leaf = mix("#4fbf4a", "#8a6a3a", wilt)
    droop = wilt * 1.3
    stem_top = (-40 * wilt, -260 + 120 * wilt)
    line(ctx, [(0, -60), (stem_top[0] * 0.3, -170 + 40 * wilt), stem_top], 12, INK)
    line(ctx, [(0, -60), (stem_top[0] * 0.3, -170 + 40 * wilt), stem_top], 6, leaf)
    for i, (px, py, a) in enumerate(((-10, -120, -0.7), (10, -160, 0.6), (-5, -200, -0.5), (6, -230, 0.5))):
        py += 60 * wilt * (i / 3)
        ctx.save()
        ctx.translate(px - 30 * wilt * (i / 3), py)
        ctx.rotate(a + math.copysign(droop, a) + 0.05 * math.sin(t * 2 + i))
        ellipse(ctx, math.copysign(45, a), 0, 46, 20)
        fs(ctx, leaf, 6)
        ctx.restore()
    circle(ctx, stem_top[0], stem_top[1], 30)  # flower head
    fs(ctx, mix("#ff6aa8", "#7a5a3a", wilt), 6)
    poly(ctx, [(-70, -70), (70, -70), (50, 60), (-50, 60)])
    fs(ctx, "#d9733a", 8)
    ctx.restore()


def dentist_room(ctx, t):
    src(ctx, "#d4f1ec")
    ctx.paint()
    for i in range(12):
        line(ctx, [(0, 200 + i * 120), (W, 200 + i * 120)], 3, "#bfe5df")
    # tooth poster
    rrect(ctx, 650, 260, 330, 420, 20)
    fs(ctx, "#ffffff", 9)
    smooth(ctx, [(735, 360), (815, 340), (895, 360), (900, 450), (870, 590), (835, 590), (815, 500),
                 (795, 590), (760, 590), (730, 450)])
    fs(ctx, "#ffffff", 8)
    for side in (-1, 1):
        circle(ctx, 815 + side * 30, 450, 8)
        src(ctx, INK)
        ctx.fill()
    ctx.arc(815, 480, 22, 0.15 * math.pi, 0.85 * math.pi)
    src(ctx, INK)
    ctx.set_line_width(6)
    ctx.stroke()
    # lamp arm
    line(ctx, [(140, 0), (140, 260), (380, 380)], 22, "#b8c4cc")
    ellipse(ctx, 400, 400, 110, 60)
    fs(ctx, "#eef3f8", 8)
    ellipse(ctx, 400, 420, 80, 30)
    src(ctx, "#fff6c8")
    ctx.fill()
    ctx.rectangle(-100, FLOOR, W + 200, H)
    fs(ctx, "#e9eef2", 6)
    for i in range(-4, 12):
        line(ctx, [(i * 160, FLOOR), (i * 160 - 200, H)], 3, "#c9d3dc")


def chair_back(ctx, x=540, y=1500):
    rrect(ctx, x - 220, y - 900, 440, 720, 120)
    fs(ctx, "#2fb3a3", 9)
    rrect(ctx, x - 160, y - 860, 320, 140, 60)
    fs(ctx, "#3fd0bf", 7)


def chair_front(ctx, x=540, y=1500):
    rrect(ctx, x - 330, y - 280, 660, 220, 60)
    fs(ctx, "#2fb3a3", 9)
    for side in (-1, 1):
        rrect(ctx, x + side * 300 - 50, y - 420, 100, 300, 40)
        fs(ctx, "#27998b", 8)
    rrect(ctx, x - 40, y - 60, 80, 200, 10)
    fs(ctx, "#b8c4cc", 7)
    ellipse(ctx, x, y + 150, 220, 40)
    fs(ctx, "#b8c4cc", 7)


def lamp_light(ctx, x, y, a=0.35):
    g = cairo.RadialGradient(x, y, 30, x, y, 520)
    g.add_color_stop_rgba(0, 1, 0.97, 0.8, a)
    g.add_color_stop_rgba(1, 1, 0.97, 0.8, 0)
    ctx.set_source(g)
    ctx.paint()


def dentist(ctx, x, y, s, t, expr="ok", fall=0.0, tool=True):
    """A dentist with a cap, a mask and round glasses. fall 0..1 tips him over backwards (fainting)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    if fall < 0.05:
        ellipse(ctx, 0, 0, 170, 26)
        src(ctx, "#000000", 0.18)
        ctx.fill()
    ctx.rotate(-1.45 * ease_in_out(fall))
    for side in (-1, 1):  # legs
        rrect(ctx, side * 40 - 30, -300, 60, 300, 20)
        fs(ctx, "#5b7fa6", 8)
        ellipse(ctx, side * 44, -6, 50, 24)
        fs(ctx, "#ffffff", 7)
    # coat
    poly(ctx, [(-150, -700), (150, -700), (175, -250), (-175, -250)])
    fs(ctx, "#ffffff", 9)
    line(ctx, [(0, -690), (0, -260)], 5)
    for side in (-1, 1):  # arms
        hand = (side * 200, -470 + (side > 0) * -80 * (1 if tool else 0))
        line(ctx, [(side * 140, -660), hand], 62, INK)
        line(ctx, [(side * 140, -660), hand], 48, "#ffffff")
        circle(ctx, hand[0], hand[1], 32)
        fs(ctx, "#bfe3ff", 7)
        if tool and side > 0:
            line(ctx, [(hand[0], hand[1]), (hand[0] + 20, hand[1] - 150)], 10, "#8a96a3")
            circle(ctx, hand[0] + 24, hand[1] - 170, 22)
            fs(ctx, "#dfe6ee", 6)
    # head
    hy = -840
    ellipse(ctx, 0, hy, 120, 135)
    fs(ctx, "#f2c29a", 9)
    smooth(ctx, [(-122, hy - 20), (-110, hy - 120), (0, hy - 165), (110, hy - 120), (122, hy - 20), (0, hy - 70)])
    fs(ctx, "#6fc3e8", 8)
    rrect(ctx, -105, hy + 20, 210, 105, 40)  # mask
    fs(ctx, "#bfe8ff", 7)
    for k in range(3):
        line(ctx, [(-80, hy + 48 + k * 22), (80, hy + 48 + k * 22)], 3, "#8fc9e8")
    for side in (-1, 1):
        circle(ctx, side * 46, hy - 10, 38)
        fs(ctx, "#ffffff", 7, alpha=0.9)
        if expr == "faint":
            for a in (0.8, -0.8):
                line(ctx, [(side * 46 - 18 * math.cos(a), hy - 10 - 18 * math.sin(a)),
                           (side * 46 + 18 * math.cos(a), hy - 10 + 18 * math.sin(a))], 6)
        else:
            circle(ctx, side * 46, hy - 6, 12 if expr == "ok" else 8)
            src(ctx, INK)
            ctx.fill()
    line(ctx, [(-8, hy - 10), (8, hy - 10)], 6)
    ctx.restore()


def books(ctx, x, y, lt, s=1.0):
    """Three books falling from Luna's arms to the floor."""
    cols = ["#57c7ff", "#ffd23f", "#7CE35B"]
    for i, c in enumerate(cols):
        u = clamp((lt - i * 0.06) / 0.45)
        yy = y + (FLOOR + 40 - y) * u * u
        ctx.save()
        ctx.translate(x + (i - 1) * 60 * s + 80 * u * (i - 1), yy)
        ctx.rotate((i - 1) * 0.3 + u * (2.5 - i) * 0.9)
        ctx.scale(s, s)
        rrect(ctx, -70, -18, 140, 36, 6)
        fs(ctx, c, 6)
        ctx.rectangle(-60, -8, 110, 6)
        src(ctx, "#ffffff")
        ctx.fill()
        ctx.restore()


def scrubber(ctx, x, y, t):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(-0.5)
    rrect(ctx, -12, 0, 24, 260, 10)
    fs(ctx, "#57c7ff", 6)
    circle(ctx, 0, -6, 26)
    fs(ctx, "#ffffff", 6)
    for i in range(6):
        a = t * 30 + i * math.pi / 3
        line(ctx, [(0, -6), (22 * math.cos(a), -6 + 22 * math.sin(a))], 3, "#9fd0de")
    ctx.restore()


def uv_light(ctx, x, y, lt):
    ctx.save()
    ctx.translate(x, y)
    rrect(ctx, -170, -60, 340, 110, 40)
    fs(ctx, "#3b3670", 8)
    ctx.rectangle(-130, 40, 260, 22)
    src(ctx, "#8fe0ff")
    ctx.fill()
    ctx.restore()
    a = 0.25 + 0.1 * math.sin(lt * 20)
    ctx.move_to(x - 130, y + 60)
    ctx.line_to(x + 130, y + 60)
    ctx.line_to(x + 230, y + 480)
    ctx.line_to(x - 230, y + 480)
    ctx.close_path()
    src(ctx, "#8fe0ff", a)
    ctx.fill()


def tito_face(ctx, lt, d, L, expr, z=2.1, dy=60, z2=None, extra=None, look_at=(0, 0)):
    face_cam(ctx, lt, d, z, dy=dy, z2=z2)
    tito(ctx, 540, FLOOR, 1.0, lt, look=L, expr=expr, extra=extra or {}, look_at=look_at)


# ---------------------------------------------------------------- shots

def s_votes(ctx, lt, d, t):
    vote_bars(ctx, lt * 1.2, t, ["UNICEJA", "OJERAS", "DIENTES"], [0.22, 0.25, 0.53],
              ["#c9a6ff", "#8fd3ff", "#ffe066"], win=2)


def s_teeth_win(ctx, lt, d, t):
    burst(ctx, t, "#d4f5b0", "#b5ea86", spin=0.4)
    tito_face(ctx, lt, d, GREEN, "smile", 2.4, 90)
    screen(ctx)
    sticker(ctx, "LOS DIENTES", 540, 330, lt - 0.3, "#7CE35B", size=130, rot=-0.05)


def s_day4(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.25)
    hearts_rain(ctx, t, 8, 5)
    cam(ctx, lt, d, 540, 1000, 1.0)
    luna(ctx, 780, FLOOR + 140, 1.0, t, expr="smile", pose="wave", look_at=(-0.5, 0))
    k = spring(lt / 0.8)
    invitation(ctx, 330, 1050 - 300 * (1 - k), 0.95 * (0.5 + 0.5 * k), -0.1 + 0.3 * (1 - k))
    screen(ctx)
    calendar(ctx, 300, 560, 0.62, 4, lt)
    sticker(ctx, "FALTAN 6 DÍAS", 700, 470, lt - 0.4, "#ff4f86", fg="#ffffff", size=78, rot=0.05)


def s_mirror(ctx, lt, d, t):
    counter_bath(ctx, t)
    cam(ctx, lt, d, 540, 1000, 1.45, 1.65, kick=0.04)
    tito(ctx, 540, FLOOR, 1.0, t, look=GREEN, expr="aah" if lt > 0.35 * d else "meh")
    counter_front(ctx)


def s_yellow(ctx, lt, d, t):
    src(ctx, "#3a3458")
    ctx.paint()
    face_cam(ctx, lt, d, 3.2, dy=108)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(0.0, 1.0), expr="smile")
    screen(ctx)
    sticker(ctx, "¿AMARILLOS?", 540, 330, lt - 0.3, "#ffe066", size=110, rot=-0.05)


def s_green(ctx, lt, d, t):
    burst(ctx, t, "#c8f59a", "#a6e66f", spin=0.3)
    shake(ctx, lt, 14, 0.3)
    g = ease_out(clamp(lt / 0.5))
    face_cam(ctx, lt, d, 3.2, dy=108, kick=0.1)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(g, 1.0), expr="smile")
    stink(ctx, MOUTH[0], MOUTH[1] - 60, t, 3, 160, 0.6 * g)
    screen(ctx)
    sticker(ctx, "VERDES", 540, 330, lt - 0.35, "#4fbf4a", fg="#ffffff", size=150, rot=0.05)


def s_plant(ctx, lt, d, t):
    counter_bath(ctx, t)
    cam(ctx, lt, d, 600, 1020, 1.35, kick=0.04)
    smile = lt > 0.25 * d
    tito(ctx, 420, FLOOR, 1.0, t, look=GREEN, expr="smile" if smile else "meh", look_at=(1, 0))
    counter_front(ctx)
    wilt = ease_in_out(clamp((lt - 0.35 * d) / (0.45 * d)))
    if smile:
        stink(ctx, 640, 1060, t, 4, 200, 0.7, "#8fd14f")
    plant(ctx, 860, 1250, 1.0, wilt, t)


def s_go_dentist(ctx, lt, d, t):
    dentist_room(ctx, t)
    cam(ctx, lt, d, 540, 1050, 1.0, 1.08)
    u = ease_out(clamp(lt / (0.7 * d)))
    tito(ctx, -100 + 420 * u, FLOOR + 60, 0.85, t * 1.4, look=GREEN, expr="meh",
         pose="walk" if u < 0.98 else "idle", look_at=(1, 0))
    dentist(ctx, 800, FLOOR + 60, 0.9, t, "ok")
    screen(ctx)
    sticker(ctx, "DENTISTA", 540, 330, lt - 0.3, "#57c7ff", fg="#ffffff", size=120, rot=-0.04)


def s_look_inside(ctx, lt, d, t):
    dentist_room(ctx, t)
    cam(ctx, lt, d, 540, FLOOR - 520 + 220, 1.55, 1.8, kick=0)
    chair_back(ctx, 540, FLOOR + 220)
    tito(ctx, 540, FLOOR + 220, 1.0, t, look=GREEN, expr="aah", extra={"no_shadow": 1})
    chair_front(ctx, 540, FLOOR + 220)
    u = ease_out(clamp(lt / (0.5 * d)))
    dentist(ctx, 1150 - 340 * u, FLOOR + 320, 1.0, t, "ok" if lt < 0.75 * d else "shock")
    screen(ctx)
    lamp_light(ctx, 540, 900, 0.35)


def s_faint(ctx, lt, d, t):
    dentist_room(ctx, t)
    cam(ctx, lt, d, 600, 1100, 1.0)
    chair_back(ctx, 330, FLOOR + 60)
    tito(ctx, 330, FLOOR + 60, 0.85, t, look=GREEN, expr="smile", extra={"no_shadow": 1})
    chair_front(ctx, 330, FLOOR + 60)
    f = ease_in_out(clamp((lt - 0.2) / 0.6))
    if lt > 0.75:
        shake(ctx, lt - 0.75, 18, 0.3)
    dentist(ctx, 820, FLOOR + 60, 0.9, t, "faint" if lt > 0.25 else "shock", fall=f)
    if lt > 0.85:
        from episodes.ep2 import stars_dizzy
        stars_dizzy(ctx, 820 - 700, FLOOR - 40, t, 90)
    screen(ctx)
    if lt > 0.8:
        sticker(ctx, "K.O.", 760, 360, lt - 0.8, "#ff4f6a", fg="#ffffff", size=140, rot=0.08)


def s_cleaning(ctx, lt, d, t):
    dentist_room(ctx, t)
    g = 1 - ease_in_out(clamp((lt - 0.2) / (0.7 * d)))
    face_cam(ctx, lt, d, 3.0, dy=108, kick=0.05)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(g, 1.0), expr="aah")
    sx = MOUTH[0] - 60 + 120 * math.sin(lt * 7)
    scrubber(ctx, sx, MOUTH[1] - 10, t)
    for i in range(6):  # green bits flying off
        k = (lt * 1.6 + i / 6) % 1
        circle(ctx, sx + (i - 2.5) * 30 * k * 3, MOUTH[1] - 20 - 160 * k + 220 * k * k, 9 * (1 - k) + 3)
        src(ctx, "#6fa83a", (1 - k) * g)
        ctx.fill()
    screen(ctx)
    sticker(ctx, "1. LIMPIEZA", 540, 330, lt - 0.1, "#57c7ff", fg="#ffffff", size=110, rot=-0.05)


def s_braces(ctx, lt, d, t):
    burst(ctx, t, "#dfe6ee", "#c9d3dc", spin=0.3)
    on = lt > 0.35
    face_cam(ctx, lt, d, 3.0, dy=108, kick=0.05)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(0.0, 1.0, braces=on), expr="smile")
    if 0.35 < lt < 0.8:
        sparkles(ctx, t, [(470, MOUTH[1] - 20), (610, MOUTH[1] - 10)], 26)
    screen(ctx)
    sticker(ctx, "2. FRENILLOS", 540, 330, lt - 0.1, "#b8c4cc", size=110, rot=0.05)


def s_overnight(ctx, lt, d, t):
    src(ctx, "#140c2a")
    ctx.paint()
    for i in range(30):
        circle(ctx, (i * 173) % W, (i * 311) % 900 + 80, 3 + (i % 3))
        src(ctx, "#ffffff", 0.5 + 0.5 * math.sin(t * 2 + i))
        ctx.fill()
    circle(ctx, 860, 300, 90)
    fs(ctx, "#fff6c8", 8)
    straight = 1 - 0.85 * ease_in_out(clamp(lt / (0.85 * d)))
    face_cam(ctx, lt, d, 3.0, dy=108, kick=0)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(0.0, straight, braces=1), expr="smile")
    screen(ctx)
    from episodes.ep1 import clock
    clock(ctx, 200, 330, 110, lt * 3, speed=6)


def s_whitening(ctx, lt, d, t):
    dentist_room(ctx, t)
    w = ease_in_out(clamp((lt - 0.2) / (0.7 * d)))
    face_cam(ctx, lt, d, 2.8, dy=108, kick=0.05)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(0.0, 0.15 * (1 - w), braces=1), expr="aah")
    uv_light(ctx, MOUTH[0], MOUTH[1] - 330, lt)
    screen(ctx)
    sticker(ctx, "3. BLANQUEAMIENTO", 540, 330, lt - 0.1, "#8fe0ff", size=90, rot=-0.04)


def s_reveal(ctx, lt, d, t):
    burst(ctx, t, "#ffe066", "#ffc23d", spin=0.5)
    off = lt > 0.3 * d
    speed_lines(ctx, t, W / 2, 1000, 36, 0.3 if off else 0.0)
    face_cam(ctx, lt, d, 2.4, dy=80, z2=2.7, kick=0.1)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(0.0, 0.0, braces=not off), expr="smile")
    if off:
        k = clamp((lt - 0.3 * d) / 0.4)
        star(ctx, MOUTH[0] + 60, MOUTH[1] - 20, 40 * back(k), 0.22)
        fs(ctx, "#ffffff", 5)
    screen(ctx)
    if off:
        sticker(ctx, "SONRISA PERFECTA", 540, 330, lt - 0.3 * d, "#ffd23f", size=96, rot=-0.04)
        confetti(ctx, lt - 0.3 * d, 30)


def s_bruno_yellow(ctx, lt, d, t):
    gym_blur(ctx, 0.15)
    cam(ctx, lt, d, 560, FLOOR - 560, 1.6, kick=0.04)
    tito(ctx, 330, FLOOR, 1.0, t, look=PERFECT, expr="smile", look_at=(0.5, 0))
    star(ctx, 330 + 60, FLOOR - 520 + 90, 26 + 6 * math.sin(t * 8), 0.22)
    fs(ctx, "#ffffff", 4)
    shocked = lt > 0.55 * d
    bruno(ctx, 790, FLOOR + 230, 0.95, t, expr="shock" if shocked else "smug", pose="idle", look_at=(-1, 0),
          extra={"yellow_teeth": True})
    screen(ctx)
    if shocked:
        sticker(ctx, "¿AMARILLOS?", 760, 330, lt - 0.55 * d, "#ffe066", size=100, rot=0.06)


def shine_rays(ctx, x, y, k, t, n=16):
    """Light rays bursting from (x, y); k 0..1 grows them."""
    for i in range(n):
        a = t * 0.6 + i * 2 * math.pi / n
        w = 0.07 if i % 2 else 0.04
        ctx.move_to(x, y)
        ctx.line_to(x + math.cos(a - w) * 2400 * k, y + math.sin(a - w) * 2400 * k)
        ctx.line_to(x + math.cos(a + w) * 2400 * k, y + math.sin(a + w) * 2400 * k)
        ctx.close_path()
        src(ctx, "#fffbe0", 0.55 * k)
        ctx.fill()


def white(ctx, a):
    if a > 0:
        ctx.rectangle(0, 0, W, H)
        src(ctx, "#ffffff", clamp(a))
        ctx.fill()


def s_bruno_comes(ctx, lt, d, t):
    gym(ctx, t)
    cam(ctx, lt, d, 560, FLOOR - 480, 1.3, 1.4, kick=0.04)
    u = ease_out(clamp(lt / (0.7 * d)))
    tito(ctx, 300, FLOOR, 1.0, t, look=PERFECT, expr="proud", look_at=(1, 0))
    bruno(ctx, 1150 - 330 * u, FLOOR + 140, 0.95, t * (1.5 if u < 0.98 else 1), expr="laugh" if u > 0.9 else "smug",
          pose="laugh" if u > 0.9 else "idle", look_at=(-1, 0))
    screen(ctx)
    if lt > 0.75 * d:
        for i in range(2):
            k = back((lt - 0.75 * d - i * 0.15) / 0.25)
            if k > 0:
                draw_text(ctx, "JA", 700 + i * 140, 420 + i * 60, 110, "#ffffff", 12, scale=k, rot=0.12 * (i - 0.5))


def s_just_smile(ctx, lt, d, t):
    gym_blur(ctx, 0.1)
    on = lt > 0.3 * d
    face_cam(ctx, lt, d, 2.6, dy=90, z2=2.9, kick=0.03)
    tito(ctx, 540, FLOOR, 1.0, t, look=PERFECT, expr="smile" if on else "proud")
    if on:
        k = clamp((lt - 0.3 * d) / 0.5)
        star(ctx, MOUTH[0] + 40, MOUTH[1] - 15, 30 * back(k) + 4 * math.sin(t * 9), 0.2)
        fs(ctx, "#ffffff", 4)


def s_flash(ctx, lt, d, t):
    burst(ctx, t, "#fff3b0", "#ffe066", spin=0.8)
    k = ease_in_out(clamp(lt / (0.75 * d)))
    face_cam(ctx, lt, d, 2.4, dy=100, z2=3.4, kick=0)
    tito(ctx, 540, FLOOR, 1.0, t, look=PERFECT, expr="smile")
    shine_rays(ctx, MOUTH[0] + 40, MOUTH[1] - 15, k, t)
    star(ctx, MOUTH[0] + 40, MOUTH[1] - 15, 40 + 260 * k * k, 0.16)
    fs(ctx, "#ffffff", 5)
    screen(ctx)
    white(ctx, (lt - 0.55 * d) / (0.35 * d))
    if lt < 0.6 * d:
        sticker(ctx, "¡TING!", 540, 330, lt - 0.1, "#ffffff", size=130, rot=-0.06)


def s_blind(ctx, lt, d, t):
    gym(ctx, t)
    stumble = math.sin(lt * 5) * 120 * clamp(lt / 0.6)
    bonk = 0.78 * d
    shake(ctx, lt - bonk, 22, 0.35)
    cam(ctx, lt, d, 540, FLOOR - 620, 1.5, kick=0)
    bx = 540 + stumble if lt < bonk else 540 + math.sin(bonk * 5) * 120
    bruno(ctx, bx, FLOOR + 60, 1.0, t, expr="shock", pose="eyes", extra={"blind": 1, "tilt": 0.08 * math.sin(lt * 5)})
    if lt > bonk:
        from episodes.ep2 import stars_dizzy
        stars_dizzy(ctx, bx, FLOOR + 60 - 1000, t, 110)
    screen(ctx)
    white(ctx, 1 - lt / 0.9)
    if lt > 0.5:
        sticker(ctx, "¡MIS OJOS!", 540, 330, lt - 0.5, "#ff4f6a", fg="#ffffff", size=130, rot=-0.05)


def s_hall_smile(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, 1080, 1.0, 1.1)
    tito(ctx, 300, FLOOR + 80, 0.82, t, look=PERFECT, expr="smile" if lt > 0.3 * d else "grin", look_at=(1, 0))
    luna(ctx, 780, FLOOR + 80, 0.92, t, expr="smile", pose="idle", look_at=(-1, 0))
    if lt > 0.3 * d:
        star(ctx, 300 + 50, FLOOR + 80 - 0.82 * 412, 22, 0.22)
        fs(ctx, "#ffffff", 4)


def s_books(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.4)
    hearts_rain(ctx, t, 12, 6)
    cam(ctx, lt, d, 540, FLOOR - 560, 1.5, 1.6)
    luna(ctx, 540, FLOOR, 1.15, t, expr="love" if lt > 0.4 else "shock", pose="idle", look_at=(-0.5, 0))
    books(ctx, 540, FLOOR - 520, lt - 0.15, 1.2)
    screen(ctx)
    if lt > 0.6:
        sticker(ctx, "¡PLOP!", 540, 330, lt - 0.6, "#ff4f86", fg="#ffffff", size=130, rot=-0.05)


def s_still(ctx, lt, d, t, which):
    src(ctx, "#3a3458")
    ctx.paint()
    dy, z, cy, rx, ry = {"uniceja": (-70, 3.2, 900, 420, 250), "ojeras": (10, 3.4, 900, 420, 250),
                         "papada": (190, 2.6, 960, 400, 200)}[which]
    face_cam(ctx, lt, d, z, dy=dy, kick=0.1)
    tito(ctx, 540, FLOOR, 1.0, t, look=PERFECT, expr="meh")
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


def s_still_unibrow(ctx, lt, d, t):
    s_still(ctx, lt, d, t, "uniceja")


def s_still_bags(ctx, lt, d, t):
    s_still(ctx, lt, d, t, "ojeras")


def s_still_chin(ctx, lt, d, t):
    s_still(ctx, lt, d, t, "papada")


OPTIONS = [("UNICEJA", "#c9a6ff", -70, 3.0), ("OJERAS", "#8fd3ff", 0, 3.0), ("PAPADA", "#ffb27a", 170, 2.2)]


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
    tito(ctx, 0, 0, 1.0, t, look=PERFECT, expr="meh")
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
    tito(ctx, 200, 1920, 0.5, t, look=PERFECT, expr="smile", pose="point")


# ---------------------------------------------------------------- the story

def sfx(*ev):
    return list(ev)


SENTENCES = [
    dict(text="Ustedes votaron... y ganaron los dientes.", hl=["votaron", "dientes"], shots=[
        dict(name="votos", draw=s_votes, w=1.2, sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "~riser", 0.25, 0.9),
                                                        (0.9, "ui_confirm_0", 0.6))),
        dict(name="dientes", draw=s_teeth_win, trans="zoom", sfx=sfx((0, "punch_0", 0.5), (0.1, "~boing", 0.5, 0.7)))]),
    dict(text="Día cuatro. Faltan seis días para la fiesta de Luna.", hl=["cuatro", "fiesta"], shots=[
        dict(name="dia4", draw=s_day4, trans="whip", sfx=sfx((0, "~whoosh", 0.4, 0.25), (0.1, "ui_drop_0", 0.5),
                                                             (0.5, "~sparkle", 0.4, 1.0)))]),
    dict(text="Tito abrió la boca frente al espejo.", hl=["boca", "espejo"], shots=[
        dict(name="espejo", draw=s_mirror, trans="whip", sfx=sfx((0, "~whoosh", 0.3, 0.25), (0.8, "~boing", 0.3, 0.5)))]),
    dict(text="Sus dientes no eran amarillos... eran verdes.", hl=["amarillos", "verdes"], shots=[
        dict(name="amarillos", draw=s_yellow, w=1.0, trans="zoom", sfx=sfx((0.2, "ui_question_0", 0.4))),
        dict(name="verdes", draw=s_green, w=1.1, flash=True, sfx=sfx((0, "punch_1", 0.5), (0.05, "~fail", 0.4, 1.2)))]),
    dict(text="Cuando sonrió, hasta la planta del baño se marchitó.", hl=["sonrió", "planta"], shots=[
        dict(name="planta", draw=s_plant, trans="whip", sfx=sfx((0.8, "~fail", 0.35, 1.6), (2.0, "ui_drop_1", 0.3)))]),
    dict(text="Así que fue al dentista.", hl=["dentista"], shots=[
        dict(name="dentista", draw=s_go_dentist, trans="whip",
             sfx=sfx((0, "door_open_0", 0.5), *[(0.2 + i * 0.3, "step_concrete_%d" % (i % 5), 0.3) for i in range(5)]))]),
    dict(text="El dentista le miró la boca... y se desmayó.", hl=["boca", "desmayó"], shots=[
        dict(name="mira", draw=s_look_inside, w=1.2, trans="zoom", sfx=sfx((0.2, "metal_0", 0.3), (1.2, "~ding", 0.3, 0.5))),
        dict(name="desmayo", draw=s_faint, w=1.1, sfx=sfx((0.2, "~whoosh", 0.4, 0.4), (0.75, "bodyfall_0", 0.9),
                                                         (0.85, "~tweet", 0.3, 1.2)))]),
    dict(text="Primero, una limpieza profunda.", hl=["limpieza"], shots=[
        dict(name="limpieza", draw=s_cleaning, trans="drop", sfx=sfx((0, "ui_drop_2", 0.4), (0.1, "~buzz", 0.3, 2.0),
                                                                     (0.3, "~water", 0.3, 1.5)))]),
    dict(text="Después, frenillos.", hl=["frenillos"], shots=[
        dict(name="frenillos", draw=s_braces, trans="drop",
             sfx=sfx((0, "ui_drop_3", 0.4), *[(0.35 + i * 0.07, "metal_%d" % (i % 5), 0.25) for i in range(6)]))]),
    dict(text="Y los frenillos trabajaron toda la noche.", hl=["noche"], shots=[
        dict(name="noche", draw=s_overnight, trans="zoom", sfx=sfx((0, "~tick", 0.3, 0.1), (0.5, "~tick", 0.3, 0.1),
                                                                   (1.0, "~tick", 0.3, 0.1), (1.5, "~tick", 0.3, 0.1),
                                                                   (2.0, "~tick", 0.3, 0.1)))]),
    dict(text="Y al final, blanqueamiento.", hl=["blanqueamiento"], shots=[
        dict(name="blanqueo", draw=s_whitening, trans="drop", sfx=sfx((0, "ui_drop_0", 0.4), (0.2, "~riser", 0.3, 1.6)))]),
    dict(text="Le sacaron los frenillos... y tenía la sonrisa más bonita del pueblo.", hl=["frenillos", "sonrisa"],
         gap=0.45, shots=[
        dict(name="sonrisa", draw=s_reveal, flash=True, sfx=sfx((0.1, "metal_2", 0.4), (0.9, "~sparkle", 0.7, 1.6),
                                                                (0.95, "~ding", 0.5, 1.0), (1.0, "ui_confirm_1", 0.4)))]),
    dict(text="En el gimnasio, Bruno se acercó a burlarse de él...", hl=["Bruno", "burlarse"], shots=[
        dict(name="bruno_viene", draw=s_bruno_comes, trans="whip",
             sfx=sfx((0, "~whoosh", 0.4, 0.25), *[(0.2 + i * 0.32, "step_concrete_%d" % i, 0.3) for i in range(4)],
                     (1.7, "ui_scratch_0", 0.3)))]),
    dict(text="...pero Tito solo le sonrió.", hl=["sonrió"], shots=[
        dict(name="solo_sonrie", draw=s_just_smile, trans="zoom", sfx=sfx((0.5, "~ding", 0.4, 0.8)))]),
    dict(text="Y la sonrisa brilló tanto... que Bruno quedó ciego por un segundo.", hl=["brilló", "ciego"],
         gap=0.4, shots=[
        dict(name="brillo", draw=s_flash, w=1.1, sfx=sfx((0, "~riser", 0.45, 1.4), (0.1, "~sparkle", 0.6, 1.6),
                                                        (1.2, "~ding", 0.7, 1.2))),
        dict(name="ciego", draw=s_blind, w=1.3, sfx=sfx((0, "~fail", 0.35, 1.4), (0.3, "~tweet", 0.3, 1.6),
                                                        (2.0, "metal_heavy_2", 0.7), (2.0, "bodyfall_2", 0.6)))]),
    dict(text="En el pasillo, Tito le sonrió a Luna...", hl=["pasillo", "Luna"], shots=[
        dict(name="pasillo", draw=s_hall_smile, trans="whip",
             sfx=sfx((0, "~whoosh", 0.4, 0.25), (1.0, "~sparkle", 0.4, 0.8)))]),
    dict(text="...y a Luna se le cayeron los libros.", hl=["libros"], shots=[
        dict(name="libros", draw=s_books, trans="zoom", sfx=sfx((0.35, "bodyfall_1", 0.4), (0.42, "plate_0", 0.25),
                                                                (0.6, "~sparkle", 0.5, 1.2)))]),
    dict(text="Pero todavía le quedan la uniceja, las ojeras y la papada.", hl=["uniceja", "ojeras", "papada"], shots=[
        dict(name="falta1", draw=s_still_unibrow, w=1.5, sfx=sfx((0, "ui_error_0", 0.35))),
        dict(name="falta2", draw=s_still_bags, w=1.0, sfx=sfx((0, "ui_error_1", 0.35))),
        dict(name="falta3", draw=s_still_chin, w=1.2, sfx=sfx((0, "ui_error_2", 0.35)))]),
    dict(text="¿Qué le cambiamos mañana? Comenta: A, B o C.", hl=["mañana", "comenta"], shots=[
        dict(name="voto", draw=s_vote, trans="zoom", sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "ui_pop_1", 0.5),
                                                           (0.2, "ui_pop_2", 0.5), (0.35, "ui_pop_3", 0.5)))]),
]


def hud_at(t, shots):
    """DÍA 4. GLOW UP 40 -> 55 % at the perfect smile; LUNA 12 -> 22 % when she drops her books."""
    start = {s["name"]: s["start"] for s in shots}
    out = dict(ep=4, glow=40, love=12, label="DÍA")
    if t >= start["sonrisa"] + 0.8:
        out.update(glow=55, glow_from=40, glow_t=(t - start["sonrisa"] - 0.8) / 1.0)
    if t >= start["libros"]:
        out.update(love=22, love_from=12, love_t=(t - start["libros"]) / 1.0)
    return out


def music_sections(shots):
    st = {s["name"]: s["start"] for s in shots}
    return [(0, "hype"), (st["planta"], "calm"), (st["limpieza"], "build"), (st["sonrisa"], "stop"),
            (st["sonrisa"] + 0.9, "drop"), (st["brillo"], "build"), (st["ciego"], "hype"), (st["falta1"], "calm"), (st["voto"], "hype")]
