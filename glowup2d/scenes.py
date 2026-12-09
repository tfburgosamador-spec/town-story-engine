"""Backgrounds. Each one fills the whole 1080x1920 canvas. Floor line is at FLOOR (characters stand on it)."""
import math
import random

import cairo

from gfx import H, INK, W, circle, ellipse, fs, line, poly, rrect, smooth, src, star, rgb, wob, heart

FLOOR = 1500


def grad(ctx, y0, y1, c0, c1):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *rgb(c0))
    g.add_color_stop_rgb(1, *rgb(c1))
    ctx.rectangle(-2000, y0, W + 4000, y1 - y0)
    ctx.set_source(g)
    ctx.fill()


def wood_floor(ctx, y=FLOOR, c="#c99560", c2="#b07e4c"):
    ctx.rectangle(-2000, y, W + 4000, H + 2000 - y)
    fs(ctx, c, 6)
    for i in range(-20, 40):
        x = i * 150 + (y % 75)
        line(ctx, [(x, y), (x - 300, H + 400)], 3, c2)


def city(ctx, x0, y0, w, h, t, night=True):
    """City skyline seen through a window."""
    rnd = random.Random(3)
    grad(ctx, y0, y0 + h, "#2b2457" if night else "#7cc6f2", "#7a5aa8" if night else "#c8ecff")
    if night:
        circle(ctx, x0 + w * 0.78, y0 + h * 0.18, 46)
        src(ctx, "#fff3c4")
        ctx.fill()
        circle(ctx, x0 + w * 0.78 + 22, y0 + h * 0.18 - 12, 42)
        src(ctx, "#2b2457")
        ctx.fill()
    x = x0 - 20
    while x < x0 + w:
        bw = rnd.uniform(90, 170)
        bh = rnd.uniform(h * 0.3, h * 0.75)
        ctx.rectangle(x, y0 + h - bh, bw, bh + 10)
        src(ctx, "#3b3670" if night else "#8aa7c8")
        ctx.fill()
        for wy in range(int(y0 + h - bh + 22), int(y0 + h), 46):
            for wx in range(int(x + 16), int(x + bw - 20), 34):
                if rnd.random() < 0.55:
                    ctx.rectangle(wx, wy, 14, 20)
                    src(ctx, "#ffe48a" if night else "#e8f4ff", 0.9)
                    ctx.fill()
        x += bw + rnd.uniform(4, 20)


def bedroom(ctx, t, messy=True):
    src(ctx, "#5c4f8c")
    ctx.paint()
    # window
    city(ctx, 120, 180, 840, 900, t)
    ctx.rectangle(120, 180, 840, 900)
    fs(ctx, None, 14)
    line(ctx, [(540, 180), (540, 1080)], 12)
    line(ctx, [(120, 630), (960, 630)], 12)
    sp = [(220, 300), (860, 420), (400, 260), (700, 520)]
    from gfx import sparkles
    sparkles(ctx, t, sp, 18)
    wood_floor(ctx)
    # bed
    rrect(ctx, -80, 1260, 520, 150, 24)
    fs(ctx, "#e9e4d8")
    rrect(ctx, -80, 1390, 540, 60, 10)
    fs(ctx, "#6b4b33")
    smooth(ctx, [(-40, 1290), (120, 1250), (300, 1300), (420, 1270), (440, 1360), (200, 1400), (-40, 1380)])
    fs(ctx, "#6f9bd1")
    # desk + computer glow
    rrect(ctx, 700, 1230, 380, 34, 8)
    fs(ctx, "#6b4b33")
    rrect(ctx, 760, 1080, 230, 150, 14)
    fs(ctx, "#25222e")
    rrect(ctx, 776, 1096, 198, 118, 8)
    src(ctx, "#57e3ff", 0.85 + 0.15 * math.sin(t * 9))
    ctx.fill()
    if messy:
        # pizza box + socks + soda cans
        ctx.save()
        ctx.translate(820, 1640)
        ctx.rotate(-0.1)
        rrect(ctx, -110, -40, 220, 70, 8)
        fs(ctx, "#e0b27a")
        ctx.restore()
        for cx, cy, r in ((160, 1700, 0.4), (960, 1560, -0.3)):
            ctx.save()
            ctx.translate(cx, cy)
            ctx.rotate(r)
            rrect(ctx, -24, -40, 48, 80, 12)
            fs(ctx, "#e5403a")
            ctx.restore()
        smooth(ctx, [(300, 1720), (360, 1690), (420, 1710), (410, 1750), (320, 1760)])
        fs(ctx, "#9aa58a")


def street(ctx, t, scroll=0.0, day=True):
    grad(ctx, 0, FLOOR, "#69c3ff" if day else "#2b2457", "#c9f0ff" if day else "#7a5aa8")
    circle(ctx, 880, 300, 90)
    fs(ctx, "#ffd23f", 0)
    for i in range(3):  # clouds
        cx = (i * 420 + t * 30 - scroll * 0.2) % 1500 - 200
        for dx, dy, r in ((0, 0, 60), (60, -20, 70), (120, 0, 55)):
            circle(ctx, cx + dx, 420 + i * 120 + dy, r)
        src(ctx, "#ffffff")
        ctx.fill()
    # houses
    cols = ["#ff8a65", "#ffd166", "#8ecae6", "#b5e48c", "#cdb4db"]
    for i in range(-2, 8):
        x = i * 360 - (scroll * 0.6) % 360
        c = cols[(i + int(scroll * 0.6 // 360)) % len(cols)]
        rrect(ctx, x + 20, 900, 300, 520, 6)
        fs(ctx, c)
        poly(ctx, [(x, 910), (x + 170, 740), (x + 340, 910)])
        fs(ctx, "#8b4b3a")
        for wx in (x + 60, x + 200):
            ctx.rectangle(wx, 1000, 80, 90)
            fs(ctx, "#fff3c4", 6)
        rrect(ctx, x + 130, 1220, 80, 200, 8)
        fs(ctx, "#6b4b33")
    # sidewalk + road
    ctx.rectangle(-100, 1420, W + 200, 200)
    fs(ctx, "#cfcfcf", 6)
    for i in range(-2, 12):
        x = i * 160 - scroll % 160
        line(ctx, [(x, 1420), (x - 30, 1620)], 4, "#a8a8a8")
    ctx.rectangle(-100, 1620, W + 200, 400)
    fs(ctx, "#4a4a55", 6)
    for i in range(-2, 8):
        x = i * 260 - (scroll * 1.0) % 260
        rrect(ctx, x, 1760, 140, 20, 8)
        src(ctx, "#ffffff")
        ctx.fill()


def hallway(ctx, t):
    src(ctx, "#f2e2b8")
    ctx.paint()
    ctx.rectangle(-100, 0, W + 200, 160)
    fs(ctx, "#e7d39e", 0)
    # lockers
    for i in range(-1, 9):
        x = i * 150 + 10
        rrect(ctx, x, 620, 140, 880, 6)
        fs(ctx, "#4f86c6")
        for k in range(4):
            line(ctx, [(x + 40 + k * 18, 680), (x + 100, 680 + k * 0)], 0.1)
            ctx.rectangle(x + 30, 680 + k * 16, 80, 6)
            src(ctx, INK, 0.6)
            ctx.fill()
        rrect(ctx, x + 106, 1020, 14, 60, 6)
        fs(ctx, "#cfd8e3", 4)
    # banner
    rrect(ctx, 140, 260, 800, 170, 14)
    fs(ctx, "#e5403a", 8)
    from gfx import draw_text
    draw_text(ctx, "ESCUELA", 540, 345, 120, "#ffffff")
    # floor tiles
    ctx.rectangle(-100, FLOOR, W + 200, H)
    fs(ctx, "#dfe4ea", 6)
    for i in range(-4, 12):
        line(ctx, [(i * 160, FLOOR), (i * 160 - 200, H)], 3, "#b9c2cc")
    for j in range(5):
        y = FLOOR + 60 + j * 90
        line(ctx, [(-100, y), (W + 100, y)], 3, "#b9c2cc")


def bathroom(ctx, t, water_dark=0.0):
    src(ctx, "#bfe7f2")
    ctx.paint()
    for i in range(0, 12):
        line(ctx, [(i * 110, 0), (i * 110, FLOOR)], 3, "#9fd0de")
    for j in range(0, 16):
        line(ctx, [(0, j * 110), (W, j * 110)], 3, "#9fd0de")
    # window
    ctx.rectangle(640, 260, 340, 340)
    src(ctx, "#7cc6f2")
    ctx.fill()
    circle(ctx, 900, 330, 40)
    src(ctx, "#ffd23f")
    ctx.fill()
    ctx.rectangle(640, 260, 340, 340)
    fs(ctx, None, 12)
    line(ctx, [(810, 260), (810, 600)], 10)
    # floor
    ctx.rectangle(-100, FLOOR, W + 200, H)
    fs(ctx, "#ffffff", 6)
    for i in range(-2, 12):
        line(ctx, [(i * 130, FLOOR), (i * 130 - 120, H)], 3, "#c9d6dc")
    # shower head
    line(ctx, [(120, 0), (120, 300), (250, 300)], 18, "#b8c4cc")
    ellipse(ctx, 270, 320, 60, 22)
    fs(ctx, "#cfd8e3")


def bathtub_front(ctx, t, water_dark=0.0):
    """The front of the tub (draw after the character so it hides the legs)."""
    from gfx import mix
    rrect(ctx, -40, 1330, 960, 250, 60)
    fs(ctx, "#ffffff", 8)
    ctx.rectangle(-30, 1340, 940, 36)
    src(ctx, mix("#8fd3ff", "#3a3028", water_dark), 0.9)
    ctx.fill()
    for fx in (80, 820):
        rrect(ctx, fx, 1550, 60, 60, 14)
        fs(ctx, "#ffd23f", 6)


def sunset(ctx, t):
    grad(ctx, 0, 1300, "#ff6f9c", "#ffc46b")
    circle(ctx, 540, 1150, 260)
    src(ctx, "#fff1a8")
    ctx.fill()
    rnd = random.Random(9)
    x = -40
    while x < W + 40:
        bw = rnd.uniform(120, 220)
        bh = rnd.uniform(200, 520)
        ctx.rectangle(x, 1300 - bh, bw, bh + 10)
        src(ctx, "#5a2d6e")
        ctx.fill()
        x += bw
    ctx.rectangle(-100, 1280, W + 200, H)
    fs(ctx, "#3a1f4a", 6)
    line(ctx, [(-100, FLOOR - 20), (W + 100, FLOOR - 20)], 10, "#2a1536")


def burst(ctx, t, c1="#ffd23f", c2="#ffb12b", cx=W / 2, cy=H * 0.45, n=18, spin=0.25):
    """Rotating sunburst rays: the 'look at this!' background."""
    src(ctx, c2)
    ctx.paint()
    a0 = t * spin
    for i in range(n):
        a = a0 + i * 2 * math.pi / n
        b = a + math.pi / n
        ctx.move_to(cx, cy)
        ctx.line_to(cx + 3000 * math.cos(a), cy + 3000 * math.sin(a))
        ctx.line_to(cx + 3000 * math.cos(b), cy + 3000 * math.sin(b))
        ctx.close_path()
        src(ctx, c1)
        ctx.fill()


def hearts_rain(ctx, t, n=14, seed=4):
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(40, W - 40)
        sp = rnd.uniform(120, 260)
        y = ((t * sp + rnd.uniform(0, H)) % (H + 200)) - 100
        heart(ctx, x + 20 * math.sin(t * 2 + i), y, rnd.uniform(22, 44))
        fs(ctx, "#ff4f86", 5)
