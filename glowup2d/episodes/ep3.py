"""GLOW UP - Día 3: "Los granos" (the viewers voted GRANOS). One short = one day.

Slower narrator than day 2 (the user asked): mostly one shot per sentence, each shot held longer.
Hook = vote result. Beat: 26 pimples and one boss -> two failed tricks (toothpaste, Bruno's ice) -> a real routine ->
pimples vanish one by one -> the boss won't leave -> sneeze -> the boss lands on Bruno's forehead -> Luna smiles.
"""
import math
import random

from chars import UGLY, bruno, luna, tito
from episodes.ep1 import cam, comment_icon, confetti, face_cam, shake
from episodes.ep2 import gym_blur, rain_cloud, vote_bars
from gfx import (screen, INK, W, H, back, circle, clamp, draw_text, ease_in_out, ease_out, ellipse, fs, heart,
                 hstreaks, impact_star, line, rrect, sparkles, speed_lines, spring, src, star, sticker, sweat)
from scenes import FLOOR, bathroom, burst, calendar, gym, hallway, hearts_rain, invitation

EP = 3
END_HOLD = 1.4
SPEED = 1.02
GAP = 0.2
MUSIC_GAIN = 0.15
VIGNETTE = 0.30
WARM = 0.03

N_PIMPLES = 26


def look(p=1.0, boss=1.0, outfit="tee"):
    return dict(UGLY, belly=0.0, abs=1.0, dirty=0.0, drool=0.0, flies=0, stink=0.0, outfit=outfit,
                pimples=p, boss=boss)


CLEAN = look(0.0, 0.0)


def boss_pos(x=540, y=FLOOR, s=1.0):
    return x + 22 * s, y - 484 * s


# ---------------------------------------------------------------- props

def counter_bath(ctx, t):
    """Bathroom with a mirror behind and a sink counter in front (draw counter_front after Tito)."""
    bathroom(ctx, t)
    rrect(ctx, 90, 330, 420, 600, 30)
    fs(ctx, "#d9a35a", 10)
    rrect(ctx, 120, 360, 360, 540, 18)
    src(ctx, "#dff4ff")
    ctx.fill()
    line(ctx, [(170, 420), (260, 380)], 14, "#ffffff", 0.8)
    line(ctx, [(170, 480), (330, 400)], 10, "#ffffff", 0.6)


def counter_front(ctx):
    rrect(ctx, -60, 1240, W + 120, 520, 20)
    fs(ctx, "#ffffff", 9)
    ctx.rectangle(-60, 1240, W + 120, 40)
    src(ctx, "#cfe0ea")
    ctx.fill()
    line(ctx, [(-60, 1280), (W + 60, 1280)], 7)
    rrect(ctx, 880, 1150, 40, 100, 12)
    fs(ctx, "#cfd8e3", 7)
    rrect(ctx, 880, 1130, 120, 36, 14)
    fs(ctx, "#cfd8e3", 7)


def tube(ctx, x, y, s=1.0, rot=0.0, squeeze=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    sq = 1 - 0.35 * squeeze
    ctx.move_to(-60, -150)
    ctx.line_to(60, -150)
    ctx.curve_to(60 * sq, -40, 45, 60, 30, 110)
    ctx.line_to(-30, 110)
    ctx.curve_to(-45, 60, -60 * sq, -40, -60, -150)
    ctx.close_path()
    fs(ctx, "#ffffff", 8)
    ctx.rectangle(-55, -90, 110, 70)
    src(ctx, "#3fa7ff")
    ctx.fill()
    draw_text(ctx, "PASTA", 0, -55, 34, "#ffffff", 5)
    rrect(ctx, -26, 106, 52, 44, 8)
    fs(ctx, "#e5403a", 7)
    ctx.restore()


def cookie(ctx, x, y, r, t):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(0.15 * math.sin(t * 2))
    circle(ctx, 0, 0, r)
    fs(ctx, "#e0a75e", 10)
    rnd = random.Random(7)
    for _ in range(9):
        a, d = rnd.uniform(0, 6.28), rnd.uniform(0, r * 0.75)
        ellipse(ctx, math.cos(a) * d, math.sin(a) * d, r * 0.11, r * 0.09)
        src(ctx, "#4a2a18")
        ctx.fill()
    ctx.restore()


def phone(ctx, x, y, s, lt, text, t):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.rotate(-0.04)
    rrect(ctx, -250, -430, 500, 860, 60)
    fs(ctx, "#26232e", 10)
    rrect(ctx, -220, -380, 440, 760, 30)
    src(ctx, "#eef3f8")
    ctx.fill()
    rrect(ctx, -220, -380, 440, 110, 30)
    src(ctx, "#3b3670")
    ctx.fill()
    circle(ctx, -150, -325, 44)
    fs(ctx, "#ffd23f", 5)
    ctx.save()
    circle(ctx, -150, -325, 42)
    ctx.clip()
    ctx.translate(-150, -320)
    ctx.scale(0.3, 0.3)
    bruno(ctx, 0, 720, 1.0, t, expr="smug", extra={"no_shadow": 1})
    ctx.restore()
    draw_text(ctx, "BRUNO", -20, -325, 52, "#ffffff", 0)
    k = back((lt - 0.2) / 0.3)
    if k > 0:
        ctx.save()
        ctx.translate(-30, -110)
        ctx.scale(k, k)
        rrect(ctx, -170, -80, 360, 170, 30)
        fs(ctx, "#ffffff", 7)
        draw_text(ctx, text[0], 10, -30, 60, "#26232e", 0)
        draw_text(ctx, text[1], 10, 35, 60, "#57a7ff", 0)
        ctx.restore()
    k = back((lt - 0.6) / 0.3)
    if k > 0:
        ctx.save()
        ctx.translate(-80, 70)
        ctx.scale(k, k)
        rrect(ctx, -120, -50, 240, 100, 26)
        fs(ctx, "#ffffff", 7)
        draw_text(ctx, "CONFÍA ;)", 0, 0, 48, "#26232e", 0)
        ctx.restore()
    ctx.restore()


def ice_block(ctx, x, y, w, h, t, k=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, k)
    rrect(ctx, -w / 2, -h, w, h, 40)
    fs(ctx, "#bfeaff", 10, alpha=0.55)
    for i, (a, b) in enumerate(((0.15, 0.55), (0.25, 0.45), (0.7, 0.9))):
        line(ctx, [(-w / 2 + w * a, -h + 60), (-w / 2 + w * b, -h + 260)], 14 - i * 3, "#ffffff", 0.7)
    for i in range(7):  # icicles
        ix = -w / 2 + 50 + i * (w - 100) / 6
        ctx.move_to(ix - 22, 0)
        ctx.line_to(ix + 22, 0)
        ctx.line_to(ix, 50 + 30 * (i % 2))
        ctx.close_path()
        fs(ctx, "#dff6ff", 5)
    ctx.restore()


def snow(ctx, t, n=40, seed=3):
    rnd = random.Random(seed)
    for _ in range(n):
        x0, sp, r = rnd.uniform(0, W), rnd.uniform(120, 260), rnd.uniform(6, 14)
        y = (rnd.uniform(0, H) + t * sp) % H
        circle(ctx, x0 + 30 * math.sin(t * 2 + x0), y, r)
        src(ctx, "#ffffff", 0.85)
        ctx.fill()


def crown(ctx, x, y, s=1.0, rot=0.1):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    ctx.move_to(-40, 0)
    for px, py in ((-40, -45), (-20, -18), (0, -55), (20, -18), (40, -45), (40, 0)):
        ctx.line_to(px, py)
    ctx.close_path()
    fs(ctx, "#ffd23f", 6)
    for px in (-40, 0, 40):
        circle(ctx, px, -48 if px else -58, 7)
        fs(ctx, "#ff4f86", 3)
    ctx.restore()


def pimple_counter(ctx, n, x=540, y=330, lt=1.0):
    k = back(lt / 0.3)
    if k <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    rrect(ctx, -230 + 10, -85 + 12, 460, 170, 40)
    src(ctx, INK)
    ctx.fill()
    rrect(ctx, -230, -85, 460, 170, 40)
    fs(ctx, "#ffffff", 9)
    circle(ctx, -140, 0, 52)
    fs(ctx, "#e5403a", 7)
    circle(ctx, -155, -15, 18)
    src(ctx, "#fff7e8")
    ctx.fill()
    draw_text(ctx, "x%d" % n, 60, 0, 130, "#e5403a", 10)
    ctx.restore()


def speech(ctx, x, y, text, lt, size=90, color="#ffffff"):
    k = back(lt / 0.25)
    if k <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    from gfx import text_width
    w = text_width(text, size) + 80
    rrect(ctx, -w / 2, -size * 0.85, w, size * 1.7, 40)
    fs(ctx, color, 9)
    ctx.move_to(-30, size * 0.8)
    ctx.line_to(-60, size * 1.6)
    ctx.line_to(20, size * 0.8)
    fs(ctx, color, 9)
    ctx.rectangle(-36, size * 0.68, 64, 20)
    src(ctx, color)
    ctx.fill()
    draw_text(ctx, text, 0, 0, size, "#26232e", 0)
    ctx.restore()


# ---------------------------------------------------------------- shots

def s_votes(ctx, lt, d, t):
    vote_bars(ctx, lt * 1.3, t, ["UNICEJA", "GRANOS", "OJERAS"], [0.23, 0.51, 0.26],
              ["#c9a6ff", "#ff9a8a", "#8fd3ff"], win=1)


def s_pimples_win(ctx, lt, d, t):
    burst(ctx, t, "#ffb3a6", "#ff8a7a", spin=0.5)
    speed_lines(ctx, t, W / 2, 1000, 30, 0.3)
    shake(ctx, lt, 16, 0.3)
    face_cam(ctx, lt, d, 2.2, dy=20)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(), expr="shock", extra={"pimple_pop": lt})
    screen(ctx)
    sticker(ctx, "LOS GRANOS", 540, 1300, lt - 0.3, "#ff4f6a", fg="#ffffff", size=130, rot=-0.06)


def s_day3(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.3)
    hearts_rain(ctx, t, 10, 5)
    cam(ctx, lt, d, 540, 1000, 1.0)
    luna(ctx, 780, FLOOR + 140, 1.0, t, expr="smile", pose="hair", look_at=(-0.5, 0))
    k = spring(lt / 0.7)
    invitation(ctx, 330, 1050 - 300 * (1 - k), 0.95 * (0.5 + 0.5 * k), -0.1 + 0.3 * (1 - k))
    screen(ctx)
    calendar(ctx, 300, 560, 0.62, 3, lt)
    sticker(ctx, "FALTAN 7 DÍAS", 700, 470, lt - 0.3, "#ff4f86", fg="#ffffff", size=78, rot=0.05)


def s_count(ctx, lt, d, t):
    counter_bath(ctx, t)
    face_cam(ctx, lt, d, 2.0, dy=40, z2=2.3, kick=0.05)
    tito(ctx, 540, FLOOR, 1.0, t, look=dict(look(), boss=0.0), expr="sad", extra={"pimple_pop": lt * 1.5})
    screen(ctx)
    n = min(N_PIMPLES, int(lt * 1.5 / 0.05) + 1)
    pimple_counter(ctx, n, 540, 330, lt)


def s_boss(ctx, lt, d, t):
    src(ctx, "#2a1430")
    ctx.paint()
    speed_lines(ctx, t, W / 2, 960, 36, 0.25, "#ff4f6a")
    bx, by = boss_pos()
    g = back(clamp(lt / 0.5), 2.5)
    cam(ctx, lt, d, bx, by + 60, 3.2, 4.0, kick=0.15)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(1.0, 0.6 + 0.6 * g), expr="shock")
    crown(ctx, bx + 4, by - 36 * (0.6 + 0.6 * g) - 4, 0.55, 0.15)
    screen(ctx)
    sticker(ctx, "EL JEFE", 540, 1330, lt - 0.35, "#ff4f6a", fg="#ffffff", size=150, rot=-0.08)


def s_paste(ctx, lt, d, t):
    counter_bath(ctx, t)
    cam(ctx, lt, d, 540, 1010, 1.45, 1.6, kick=0.05)
    on = lt > 0.55 * d
    tito(ctx, 540, FLOOR, 1.0, t, look=look(), expr="happy" if on else "determined", look_at=(0.5, 0),
         extra={"paste": on})
    counter_front(ctx)
    u = ease_in_out(clamp(lt / (0.5 * d)))
    tube(ctx, 820 - 150 * u, 1200 - 230 * u, 0.85, -0.6 - 0.9 * u, squeeze=clamp((lt - 0.4 * d) / 0.3))
    if on:
        sparkles(ctx, t, [(470, 900), (640, 940)], 26)


def s_cookie(ctx, lt, d, t):
    burst(ctx, t, "#ffe3b0", "#ffcf80", spin=0.3)
    cam(ctx, lt, d, 540, 960, 1.0)
    ctx.save()
    ctx.translate(320, 760)
    ctx.scale(1.45, 1.45)
    ctx.translate(-540, -(FLOOR - 510))
    tito(ctx, 540, FLOOR, 1.0, t, look=look(), expr="meh", extra={"paste": 1})
    ctx.restore()
    k = back((lt - 0.35) / 0.3)
    if k > 0:
        draw_text(ctx, "=", 635, 760, 170, "#ffffff", 14, scale=k)
    k = back((lt - 0.55) / 0.35)
    if k > 0:
        cookie(ctx, 860, 760, 160 * k, t)
    screen(ctx)
    sticker(ctx, "GALLETA", 540, 1150, lt - 0.7, "#e0a75e", fg="#ffffff", size=130, rot=0.05)


def s_phone(ctx, lt, d, t):
    gym_blur(ctx, 0.25)
    cam(ctx, lt, d, 540, 960, 1.0, 1.08, kick=0.05)
    phone(ctx, 540, 900, 1.25, lt, ("EL HIELO", "FUNCIONA"), t)


def s_frozen(ctx, lt, d, t):
    burst(ctx, t, "#bfe7ff", "#9fd8ff", spin=0.15)
    snow(ctx, t)
    shk = 4 * math.sin(t * 60)
    cam(ctx, lt, d, 540 + shk, 1150, 1.05, 1.2, kick=0.1)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(), expr="shock", extra={"frozen": 1.0, "effort": 0.0})
    ice_block(ctx, 540, FLOOR + 30, 520, 960, t, back(lt / 0.3))
    screen(ctx)
    sticker(ctx, "-20°C", 820, 360, lt - 0.3, "#57c7ff", fg="#ffffff", size=110, rot=0.08)


def s_routine(ctx, lt, d, t):
    counter_bath(ctx, t)
    cam(ctx, lt, d, 540, 1050, 1.25, kick=0.08)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(), expr="determined", pose="fist")
    counter_front(ctx)
    screen(ctx)
    k = back(lt / 0.3)
    ctx.save()
    ctx.translate(800, 470)
    ctx.scale(k, k)
    ctx.rotate(0.06)
    rrect(ctx, -200, -230, 400, 470, 24)
    fs(ctx, "#fff6d6", 9)
    draw_text(ctx, "RUTINA", 0, -165, 80, "#e5403a", 0)
    for i, it in enumerate(("JABÓN", "MASCARILLA", "PEPINOS")):
        kk = back((lt - 0.4 - i * 0.25) / 0.25)
        if kk > 0:
            rrect(ctx, -170, -80 + i * 100, 50, 50, 10)
            fs(ctx, "#ffffff", 6)
            draw_text(ctx, it, 50, -55 + i * 100, 56, "#26232e", 0, scale=kk)
    ctx.restore()


def s_soap(ctx, lt, d, t):
    burst(ctx, t, "#c8f0ff", "#a6e3ff", spin=0.4)
    from chars import bubbles
    face_cam(ctx, lt, d, 1.6, dy=150)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(0.85), expr="happy", pose="soap")
    bubbles(ctx, t, (250, FLOOR - 800, 830, FLOOR - 250), 22)
    screen(ctx)
    sticker(ctx, "1. JABÓN", 540, 330, lt - 0.1, "#57c7ff", fg="#ffffff", size=110, rot=-0.05)


def s_mask(ctx, lt, d, t):
    burst(ctx, t, "#d4f5b0", "#b5ea86", spin=0.4)
    face_cam(ctx, lt, d, 2.0, dy=30)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(0.65), expr="happy", extra={"mask": clamp(lt / 0.5)})
    screen(ctx)
    sticker(ctx, "2. MASCARILLA", 540, 330, lt - 0.1, "#7CE35B", size=100, rot=0.05)


def s_cucumbers(ctx, lt, d, t):
    burst(ctx, t, "#d4f5b0", "#9fe27a", spin=0.5)
    face_cam(ctx, lt, d, 2.1, dy=20)
    on = lt > 0.3
    tito(ctx, 540, FLOOR, 1.0, t, look=look(0.45), expr="happy", extra={"mask": 1.0, "cucumbers": on})
    if not on:
        for side in (-1, 1):
            u = clamp(lt / 0.3)
            circle(ctx, 540 + side * 56, FLOOR - 528 - 500 * (1 - u * u), 46)
            fs(ctx, "#4f9a3a", 6)
    screen(ctx)
    sticker(ctx, "3. PEPINOS", 540, 330, lt - 0.1, "#2fbf71", fg="#ffffff", size=110, rot=-0.05)


def s_vanish(ctx, lt, d, t):
    burst(ctx, t, "#ffe066", "#ffc23d", spin=0.5)
    u = clamp(lt / (d * 0.92))
    n = max(0, round(N_PIMPLES * (1 - u)))
    face_cam(ctx, lt, d, 2.0, dy=30, z2=2.2)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(n / N_PIMPLES), expr="shock" if lt < 0.4 else "happy")
    rnd = random.Random(int(lt * 8))
    pts = [(540 + rnd.uniform(-130, 130), FLOOR - 520 + rnd.uniform(-150, 130)) for _ in range(4)]
    sparkles(ctx, t, pts, 26)
    screen(ctx)
    pimple_counter(ctx, n + 1, 540, 330, lt)


def s_last(ctx, lt, d, t):
    src(ctx, "#1d1430")
    ctx.paint()
    bx, by = boss_pos()
    cam(ctx, lt, d, bx - 10, by + 20, 2.3, 3.0, kick=0)
    tito(ctx, 540, FLOOR, 1.0, t, look=CLEAN | {"boss": 1.1}, expr="meh")
    # spotlight on the boss
    ctx.save()
    import cairo
    g = cairo.RadialGradient(bx, by, 40, bx, by, 380)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.05, 0.02, 0.1, 0.65)
    ctx.set_source(g)
    ctx.rectangle(bx - 2000, by - 2000, 4000, 4000)
    ctx.fill()
    ctx.restore()
    crown(ctx, bx + 4, by - 44, 0.6, 0.15)
    screen(ctx)
    pimple_counter(ctx, 1, 540, 330, lt)
    sticker(ctx, "EL JEFE", 540, 1330, lt - 0.5, "#ff4f6a", fg="#ffffff", size=130, rot=-0.06)


def s_wont_go(ctx, lt, d, t):
    src(ctx, "#3b4266")
    ctx.paint()
    face_cam(ctx, lt, d, 1.7, dy=170, z2=1.85, kick=0)
    g = 1.1 + 0.3 * ease_out(lt / d)
    tito(ctx, 540, FLOOR, 1.0, t, look=CLEAN | {"boss": g}, expr="sad", pose="shrug", extra={"sweaty": 1})
    bx, by = boss_pos()
    crown(ctx, bx + 4, by - 40 * g, 0.6, 0.15)
    speech(ctx, bx + 200, by - 210, "¡NO!", lt - 0.35, 110)
    screen(ctx)
    rain_cloud(ctx, 540, 330, t, 1.1)


def s_sneeze(ctx, lt, d, t):
    burst(ctx, t, "#c8f0ff", "#a6e3ff", spin=0.2)
    hit = 0.62 * d
    after = lt > hit
    shake(ctx, lt - hit, 28, 0.4)
    tilt = -0.25 * ease_in_out(clamp(lt / hit)) if not after else 0.12
    face_cam(ctx, lt, d, 1.9, dy=40, kick=0.05 if not after else 0)
    tito(ctx, 540, FLOOR, 1.0, t, look=CLEAN | {"boss": 1.2 if not after else 0.0},
         expr="sneeze" if after else "shock", extra={"tilt": tilt})
    if after:
        k = clamp((lt - hit) / 0.5)
        for i in range(14):
            a = -0.9 + i * 0.13
            r = 120 + 420 * k
            circle(ctx, 540 + math.cos(a) * r, FLOOR - 430 + math.sin(a) * r * 0.6, 18 * (1 - k) + 4)
            src(ctx, "#bfeaff", 1 - k)
            ctx.fill()
    screen(ctx)
    if not after:
        n = 1 + int(lt / 0.15)
        draw_text(ctx, "A" * min(n, 5) + "...", 540, 360, 120, "#ffffff", 12, rot=-0.05)
    else:
        if lt - hit < 0.4:
            speed_lines(ctx, t, W / 2, 960, 40, 0.5)
        sticker(ctx, "¡ACHÚ!", 540, 350, lt - hit, "#ffd23f", size=170, rot=-0.08)


def flying_boss(ctx, x, y, r, t):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(t * 9)
    circle(ctx, 0, 0, r * 1.4)
    src(ctx, "#f08a7a", 0.5)
    ctx.fill()
    circle(ctx, 0, 0, r)
    fs(ctx, "#e5403a", 9)
    circle(ctx, -r * 0.25, -r * 0.3, r * 0.3)
    src(ctx, "#fff7e8")
    ctx.fill()
    for side in (-1, 1):
        circle(ctx, side * r * 0.32, r * 0.08, r * 0.12)
        src(ctx, INK)
        ctx.fill()
        line(ctx, [(side * r * 0.55, -r * 0.2), (side * r * 0.15, -r * 0.05)], r * 0.1)
    ctx.arc(0, r * 0.6, r * 0.25, 1.15 * math.pi, 1.85 * math.pi)
    src(ctx, INK)
    ctx.set_line_width(r * 0.1)
    ctx.stroke()
    ctx.restore()


def s_fly(ctx, lt, d, t):
    burst(ctx, t, "#ff8a7a", "#ff6a5a", spin=1.2)
    hstreaks(ctx, t * 2, 0.5)
    u = ease_in_out(clamp(lt / d))
    x = -150 + 1400 * u
    y = 1100 - 420 * math.sin(u * math.pi)
    for i in range(10):  # trail
        uu = max(0.0, u - i * 0.025)
        circle(ctx, -150 + 1400 * uu, 1100 - 420 * math.sin(uu * math.pi), 60 - i * 5)
        src(ctx, "#ffffff", 0.4 - i * 0.035)
        ctx.fill()
    flying_boss(ctx, x, y, 110, t)
    sticker(ctx, "¡FIUUU!", 540, 330, lt - 0.05, "#ffffff", size=120, rot=0.06)


def s_bruno_hit(ctx, lt, d, t):
    gym(ctx, t)
    hit = 0.3
    shake(ctx, lt - hit, 26, 0.35)
    cam(ctx, lt, d, 540, FLOOR - 760, 1.9, 2.1, kick=0.04)
    after = lt > hit
    bruno(ctx, 540, FLOOR, 1.0, t, expr="shock" if after else "smug", pose="flex" if not after else "idle",
          extra={"pimple": back((lt - hit) / 0.3) if after else 0.0})
    fx, fy = 540, FLOOR - 720 - 92
    if not after:
        u = lt / hit
        flying_boss(ctx, fx - 700 * (1 - u), fy - 120 * (1 - u), 60, t)
    else:
        if lt - hit < 0.35:
            impact_star(ctx, fx - 90, fy - 40, 70, lt - hit, "#ffd23f")
    screen(ctx)
    if after:
        sticker(ctx, "¡PLAF!", 540, 330, lt - hit, "#ff4f6a", fg="#ffffff", size=140, rot=-0.06)


def s_next_day(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, 1080, 1.0, 1.08)
    tito(ctx, 300, FLOOR + 80, 0.82, t, look=CLEAN, expr="grin", pose="walk" if lt < 0.6 else "idle",
         look_at=(1, 0))
    luna(ctx, 780, FLOOR + 80, 0.92, t, expr="smile" if lt > 0.5 * d else "shock", pose="idle", look_at=(-1, 0))
    screen(ctx)
    sticker(ctx, "AL OTRO DÍA", 540, 330, lt - 0.1, "#ffd23f", size=100, rot=-0.04)


def s_smile(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.4)
    hearts_rain(ctx, t, 14, 6)
    cam(ctx, lt, d, 540, FLOOR - 690 * 1.2 + 60, 1.9, 2.05)
    luna(ctx, 540, FLOOR, 1.2, t, expr="smile", pose="hair", look_at=(-0.6, 0), extra={"blush": 1})
    screen(ctx)
    for i in range(3):
        k = back((lt - 0.3 - i * 0.15) / 0.3)
        if k > 0:
            heart(ctx, 160 + i * 380, 560 + 20 * math.sin(t * 4 + i), 50 * k)
            fs(ctx, "#ff4f86", 7)
    if lt > 0.5:
        sticker(ctx, "¡LE SONRIÓ!", 540, 330, lt - 0.5, "#ff4f86", fg="#ffffff", size=120, rot=-0.05)


def s_still(ctx, lt, d, t, which):
    src(ctx, "#3a3458")
    ctx.paint()
    dy, z, cy, rx, ry = {"uniceja": (-70, 3.2, 900, 420, 250), "ojeras": (10, 3.4, 900, 420, 250),
                         "dientes": (100, 3.4, 990, 360, 150)}[which]
    face_cam(ctx, lt, d, z, dy=dy, kick=0.1)
    tito(ctx, 540, FLOOR, 1.0, t, look=CLEAN, expr="grin" if which == "dientes" else "meh")
    screen(ctx)
    k = back(lt / 0.2)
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


def s_still_teeth(ctx, lt, d, t):
    s_still(ctx, lt, d, t, "dientes")


OPTIONS = [("UNICEJA", "#c9a6ff", -70, 3.0, "meh"), ("OJERAS", "#8fd3ff", 0, 3.0, "meh"),
           ("DIENTES", "#ffe066", 95, 3.0, "grin")]


def option_panel(ctx, i, x, y, w, h, t, lt, lit):
    name, col, dy, z, expr = OPTIONS[i]
    k = back((lt - i * 0.1) / 0.3)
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
    tito(ctx, 0, 0, 1.0, t, look=CLEAN, expr=expr)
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
    burst(ctx, t, "#3b3670", "#2b2457", spin=0.15)
    lit = int(lt * 2.5) % 3
    for i in range(3):
        option_panel(ctx, i, 90, 300 + i * 340, 900, 300, t, lt, lit == i)
    comment_icon(ctx, 860, 1720, 0.9, lt)
    tito(ctx, 200, 1920, 0.5, t, look=CLEAN, expr="grin", pose="point")


# ---------------------------------------------------------------- the story

def sfx(*ev):
    return list(ev)


SENTENCES = [
    dict(text="Ustedes votaron... y ganaron los granos.", hl=["votaron", "granos"], shots=[
        dict(name="votos", draw=s_votes, w=1.2, sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "~riser", 0.25, 0.8),
                                                        (0.8, "ui_confirm_0", 0.6))),
        dict(name="granos", draw=s_pimples_win, trans="zoom",
             sfx=sfx((0, "punch_0", 0.5), *[(0.05 + i * 0.1, "~pop", 0.25, 0.08) for i in range(8)]))]),
    dict(text="Día tres. Faltan siete días para la fiesta de Luna.", hl=["tres", "fiesta"], shots=[
        dict(name="dia3", draw=s_day3, trans="whip", sfx=sfx((0, "~whoosh", 0.4, 0.25), (0.1, "ui_drop_0", 0.5),
                                                             (0.45, "~sparkle", 0.4, 1.0)))]),
    dict(text="Tito tenía veintiséis granos. Y uno de ellos... era el jefe.", hl=["veintiséis", "jefe"], shots=[
        dict(name="cuenta", draw=s_count, w=1.3, trans="drop",
             sfx=sfx(*[(0.03 + i * 0.034, "~pop", 0.16, 0.06) for i in range(26)])),
        dict(name="jefe", draw=s_boss, w=1.0, flash=True, sfx=sfx((0, "~boing", 0.6, 0.9), (0.05, "punch_1", 0.5),
                                                                  (0.35, "ui_scratch_0", 0.3)))]),
    dict(text="Primero probó con pasta de dientes.", hl=["pasta"], shots=[
        dict(name="pasta", draw=s_paste, trans="whip", sfx=sfx((0, "~whoosh", 0.35, 0.25), (0.9, "~spray", 0.35, 0.4),
                                                               (1.2, "~pop", 0.3, 0.1)))]),
    dict(text="Quedó como galleta con chispas.", hl=["galleta"], shots=[
        dict(name="galleta", draw=s_cookie, trans="zoom", sfx=sfx((0.35, "ui_pop_1", 0.5), (0.55, "~boing", 0.5, 0.6),
                                                                  (0.8, "ui_error_0", 0.3)))]),
    dict(text="Bruno le dijo que el hielo funcionaba.", hl=["Bruno", "hielo"], shots=[
        dict(name="celular", draw=s_phone, trans="drop", sfx=sfx((0.2, "~ding", 0.5, 0.5), (0.6, "~ding", 0.4, 0.5)))]),
    dict(text="Tito se congeló entero.", hl=["congeló"], shots=[
        dict(name="hielo", draw=s_frozen, trans="zoom", sfx=sfx((0, "metal_2", 0.5), (0.05, "~snap", 0.5, 0.2),
                                                                (0.3, "~tweet", 0.2, 1.0)))]),
    dict(text="Así que siguió una rutina de verdad.", hl=["rutina"], shots=[
        dict(name="rutina", draw=s_routine, trans="whip", sfx=sfx((0, "~whoosh", 0.4, 0.25), (0.4, "~tick", 0.4, 0.1),
                                                                  (0.65, "~tick", 0.4, 0.1), (0.9, "~tick", 0.4, 0.1)))]),
    dict(text="Jabón. Mascarilla. Pepinos en los ojos.", hl=["jabón", "mascarilla", "pepinos"], shots=[
        dict(name="jabon", draw=s_soap, trans="drop", sfx=sfx((0, "ui_drop_1", 0.4), (0.1, "~water", 0.4, 1.0))),
        dict(name="mascarilla", draw=s_mask, trans="drop", sfx=sfx((0, "ui_drop_2", 0.4), (0.1, "cloth_1", 0.5))),
        dict(name="pepinos", draw=s_cucumbers, w=1.2, trans="drop",
             sfx=sfx((0, "ui_drop_3", 0.4), (0.3, "~pop", 0.5, 0.1), (0.32, "~pop", 0.5, 0.1)))]),
    dict(text="Y los granos empezaron a desaparecer, uno por uno.", hl=["desaparecer", "uno"], shots=[
        dict(name="desaparecen", draw=s_vanish, flash=True,
             sfx=sfx((0, "~sparkle", 0.5, 1.5), *[(0.1 + i * 0.12, "~pop", 0.22, 0.07) for i in range(22)]))]),
    dict(text="Hasta que quedó uno solo: el jefe.", hl=["solo", "jefe"], gap=0.3, shots=[
        dict(name="solo_jefe", draw=s_last, sfx=sfx((0, "~ding", 0.5, 1.2), (0.5, "punch_2", 0.4)))]),
    dict(text="No se quería ir.", hl=["no"], shots=[
        dict(name="no_se_va", draw=s_wont_go, sfx=sfx((0, "~fail", 0.4, 1.4), (0.35, "~boing", 0.4, 0.5)))]),
    dict(text="Tito estornudó...", hl=["estornudó"], shots=[
        dict(name="estornudo", draw=s_sneeze, trans="zoom", sfx=sfx((0, "~riser", 0.35, 0.9), (0.95, "~whoosh", 0.8, 0.4),
                                                                    (0.95, "punch_3", 0.6)))]),
    dict(text="...y el grano salió volando directo a la frente de Bruno.", hl=["volando", "Bruno"], shots=[
        dict(name="vuela", draw=s_fly, w=1.0, trans="whip", sfx=sfx((0, "~whoosh", 0.7, 0.6))),
        dict(name="bruno_grano", draw=s_bruno_hit, w=1.2, trans="whip",
             sfx=sfx((0.3, "punch_4", 0.8), (0.32, "~boing", 0.6, 0.7), (0.6, "ui_scratch_1", 0.4)))]),
    dict(text="Al otro día, Luna lo miró en el pasillo... y le sonrió.", hl=["Luna", "sonrió"], shots=[
        dict(name="pasillo", draw=s_next_day, w=1.3, trans="whip",
             sfx=sfx((0, "~whoosh", 0.4, 0.25), *[(0.1 + i * 0.28, "step_concrete_%d" % i, 0.3) for i in range(3)])),
        dict(name="sonrie", draw=s_smile, trans="zoom", sfx=sfx((0, "~sparkle", 0.6, 1.4), (0.3, "ui_confirm_1", 0.4)))]),
    dict(text="Pero todavía le quedan la uniceja, las ojeras y los dientes amarillos.",
         hl=["uniceja", "ojeras", "dientes"], shots=[
        dict(name="falta1", draw=s_still_unibrow, w=1.5, sfx=sfx((0, "ui_error_0", 0.35))),
        dict(name="falta2", draw=s_still_bags, w=0.9, sfx=sfx((0, "ui_error_1", 0.35))),
        dict(name="falta3", draw=s_still_teeth, w=1.3, sfx=sfx((0, "ui_error_2", 0.35)))]),
    dict(text="¿Qué le cambiamos mañana? Comenta: A, B o C.", hl=["mañana", "comenta"], shots=[
        dict(name="voto", draw=s_vote, trans="zoom", sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "ui_pop_1", 0.5),
                                                           (0.15, "ui_pop_2", 0.5), (0.25, "ui_pop_3", 0.5)))]),
]


def hud_at(t, shots):
    """DÍA 3. GLOW UP 25 -> 40 % when the boss pimple is gone; LUNA 5 -> 12 % when she smiles."""
    start = {s["name"]: s["start"] for s in shots}
    out = dict(ep=3, glow=25, love=5, label="DÍA")
    if t >= start["bruno_grano"]:
        out.update(glow=40, glow_from=25, glow_t=(t - start["bruno_grano"]) / 1.0)
    if t >= start["sonrie"]:
        out.update(love=12, love_from=5, love_t=(t - start["sonrie"]) / 1.0)
    return out


def music_sections(shots):
    st = {s["name"]: s["start"] for s in shots}
    return [(0, "hype"), (st["rutina"], "build"), (st["desaparecen"], "drop"), (st["solo_jefe"], "stop"),
            (st["estornudo"], "hype"), (st["falta1"], "calm"), (st["voto"], "hype")]
