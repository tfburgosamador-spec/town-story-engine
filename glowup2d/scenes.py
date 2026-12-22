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


# ---------------------------------------------------------------- episode 2 places

def glow_stroke(ctx, path_fn, color, width=10, glow=5):
    """A neon tube: wide soft passes, then the bright core."""
    for i in range(glow, 0, -1):
        path_fn()
        src(ctx, color, 0.06)
        ctx.set_line_width(width + i * 10)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    path_fn()
    src(ctx, color)
    ctx.set_line_width(width)
    ctx.stroke()
    path_fn()
    src(ctx, "#ffffff", 0.7)
    ctx.set_line_width(width * 0.35)
    ctx.stroke()


def gym(ctx, t, lights=True):
    from gfx import draw_text
    grad(ctx, 0, FLOOR, "#2c2940", "#4a4566")
    # mirror wall panels
    for i in range(4):
        x = 40 + i * 260
        rrect(ctx, x, 560, 240, 900, 6)
        g = cairo.LinearGradient(x, 560, x + 240, 1460)
        g.add_color_stop_rgb(0, *rgb("#7d8fb8"))
        g.add_color_stop_rgb(1, *rgb("#5a6890"))
        ctx.set_source(g)
        ctx.fill_preserve()
        src(ctx, INK)
        ctx.set_line_width(8)
        ctx.stroke()
        for k, w in ((0, 40), (1, 16)):  # shine streaks
            sx = x + 50 + k * 70
            poly(ctx, [(sx, 560), (sx + w, 560), (sx + w - 160, 1460), (sx - 160, 1460)])
            src(ctx, "#ffffff", 0.10)
            ctx.save()
            rrect(ctx, x, 560, 240, 900, 6)
            ctx.clip()
            poly(ctx, [(sx, 560), (sx + w, 560), (sx + w - 160, 1460), (sx - 160, 1460)])
            ctx.fill()
            ctx.restore()
    # neon sign
    def sign():
        rrect(ctx, 250, 250, 580, 210, 40)
    glow_stroke(ctx, sign, "#ff4f86", 9, 4)
    flick = 0.85 + 0.15 * (math.sin(t * 23) > -0.95)
    draw_text(ctx, "GYM", 540, 356, 170, "#ffe3f0", 0, alpha=flick)
    # ceiling light cones
    if lights:
        for lx in (180, 540, 900):
            rrect(ctx, lx - 90, 120, 180, 24, 10)
            src(ctx, "#fff7d6")
            ctx.fill()
            poly(ctx, [(lx - 90, 144), (lx + 90, 144), (lx + 300, FLOOR), (lx - 300, FLOOR)])
            g = cairo.LinearGradient(0, 144, 0, FLOOR)
            g.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.16)
            g.add_color_stop_rgba(1, 1, 0.97, 0.85, 0.0)
            ctx.set_source(g)
            ctx.fill()
    # dumbbell rack
    rrect(ctx, 40, 1300, 1000, 30, 8)
    fs(ctx, "#2a2733", 6)
    cols = ["#e5403a", "#2f7bd6", "#ffd23f", "#7CE35B", "#ff8a3d", "#c084fc"]
    for i in range(11):
        x = 90 + i * 90
        sz = 0.42 + 0.03 * (i % 4)
        ctx.save()
        ctx.translate(x, 1272)
        ctx.scale(sz, sz)
        rrect(ctx, -60, -8, 120, 16, 6)
        fs(ctx, "#9aa3ad", 4)
        for side in (-1, 1):
            rrect(ctx, side * 50 - 20, -40, 40, 80, 10)
            fs(ctx, cols[i % len(cols)], 6)
        ctx.restore()
    ctx.rectangle(40, 1330, 20, 170)
    fs(ctx, "#2a2733", 5)
    ctx.rectangle(1020, 1330, 20, 170)
    fs(ctx, "#2a2733", 5)
    # rubber floor
    ctx.rectangle(-200, FLOOR, W + 400, H)
    fs(ctx, "#2b2933", 6)
    for i in range(-6, 14):
        line(ctx, [(i * 140, FLOOR), (i * 140 + (i * 140 - 540) * 0.9, H)], 3, "#3d3a48")
    for j in range(5):
        y = FLOOR + 50 + j * j * 26
        line(ctx, [(-200, y), (W + 200, y)], 3, "#3d3a48")
    # reflection glow on the floor
    ellipse(ctx, 540, FLOOR + 60, 420, 40)
    src(ctx, "#ff4f86", 0.06)
    ctx.fill()


def party(ctx, t):
    from gfx import draw_text
    grad(ctx, 0, FLOOR, "#1e1238", "#4a2470")
    # bokeh lights (soft circles)
    import random
    rnd = random.Random(11)
    for i in range(26):
        x = rnd.uniform(0, W)
        y = rnd.uniform(150, 1300)
        r = rnd.uniform(30, 90)
        c = rnd.choice(["#ff4f86", "#ffd23f", "#57c7ff", "#c084fc", "#7CE35B"])
        a = 0.10 + 0.08 * math.sin(t * 2 + i)
        circle(ctx, x + 10 * math.sin(t * 0.5 + i), y, r)
        src(ctx, c, a)
        ctx.fill()
    # string lights
    for row, y0 in enumerate((210, 420)):
        pts = []
        for i in range(0, 13):
            x = -40 + i * 100
            y = y0 + 60 * math.sin(i * 0.9 + row)
            pts.append((x, y))
        line(ctx, pts, 4, "#120a20")
        for i, (x, y) in enumerate(pts):
            on = 0.6 + 0.4 * math.sin(t * 5 + i * 1.3 + row)
            c = ["#ffd23f", "#ff4f86", "#57c7ff", "#7CE35B"][(i + row) % 4]
            circle(ctx, x, y + 20, 30)
            src(ctx, c, 0.18 * on)
            ctx.fill()
            ellipse(ctx, x, y + 20, 12, 16)
            fs(ctx, c, 4)
    # disco ball
    line(ctx, [(540, 0), (540, 120)], 5, "#120a20")
    circle(ctx, 540, 200, 90)
    fs(ctx, "#cfd6e6", 7)
    ctx.save()
    circle(ctx, 540, 200, 88)
    ctx.clip()
    for i in range(-5, 6):
        for j in range(-5, 6):
            v = 0.5 + 0.5 * math.sin(t * 4 + i * 1.7 + j * 2.3)
            ctx.rectangle(540 + i * 22 - 10, 200 + j * 22 - 10, 20, 20)
            src(ctx, "#ffffff", 0.15 + 0.6 * v * v)
            ctx.fill()
    ctx.restore()
    # light beams from the ball
    for k in range(5):
        a = t * 0.6 + k * 1.25
        poly(ctx, [(540, 200), (540 + 1600 * math.cos(a), 200 + 1600 * abs(math.sin(a)) + 400),
                   (540 + 1600 * math.cos(a + 0.12), 200 + 1600 * abs(math.sin(a + 0.12)) + 400)])
        src(ctx, ["#ff4f86", "#57c7ff", "#ffd23f", "#c084fc", "#7CE35B"][k], 0.08)
        ctx.fill()
    # banner
    rrect(ctx, 150, 600, 780, 150, 20)
    fs(ctx, "#ff4f86", 8)
    draw_text(ctx, "FIESTA DE LUNA", 540, 675, 100, "#ffffff")
    # balloons
    for i, (bx, by, c) in enumerate(((90, 900, "#ffd23f"), (180, 1000, "#57c7ff"), (990, 880, "#ff4f86"),
                                     (900, 1010, "#7CE35B"))):
        y = by + 15 * math.sin(t * 1.5 + i)
        line(ctx, [(bx, y + 80), (bx + 10, y + 300)], 3, "#ffffff", 0.7)
        ellipse(ctx, bx, y, 62, 78)
        fs(ctx, c, 6)
        ellipse(ctx, bx - 20, y - 30, 12, 20)
        src(ctx, "#ffffff", 0.5)
        ctx.fill()
    # glossy dance floor
    ctx.rectangle(-200, FLOOR, W + 400, H)
    fs(ctx, "#1a1030", 6)
    for i in range(-3, 10):
        for j in range(4):
            x = i * 160 + (j % 2) * 80
            y = FLOOR + 20 + j * 110
            c = ["#ff4f86", "#57c7ff", "#ffd23f", "#c084fc"][(i + j + int(t * 3)) % 4]
            rrect(ctx, x, y, 150, 100, 10)
            src(ctx, c, 0.22)
            ctx.fill()


def kitchen_night(ctx, t):
    grad(ctx, 0, FLOOR, "#23305a", "#3b4a7a")
    ctx.rectangle(640, 260, 340, 380)
    src(ctx, "#152042")
    ctx.fill()
    circle(ctx, 880, 360, 44)
    src(ctx, "#fff3c4")
    ctx.fill()
    ctx.rectangle(640, 260, 340, 380)
    fs(ctx, None, 12)
    line(ctx, [(810, 260), (810, 640)], 10)
    # fridge with light
    rrect(ctx, 40, 560, 300, 940, 24)
    fs(ctx, "#dfe6f0")
    line(ctx, [(40, 880), (340, 880)], 6)
    rrect(ctx, 290, 650, 18, 160, 8)
    fs(ctx, "#9aa3ad", 4)
    # counter
    rrect(ctx, 380, 1220, 760, 60, 10)
    fs(ctx, "#c99560")
    rrect(ctx, 400, 1280, 720, 220, 0)
    fs(ctx, "#8a6a4a")
    ctx.rectangle(-200, FLOOR, W + 400, H)
    fs(ctx, "#5a4a6a", 6)
    for i in range(-3, 12):
        line(ctx, [(i * 130, FLOOR), (i * 130 - 120, H)], 3, "#4a3a5a")
    # moonlight
    poly(ctx, [(640, 640), (980, 640), (1080, 1500), (420, 1500)])
    src(ctx, "#c8d8ff", 0.06)
    ctx.fill()


# ---------------------------------------------------------------- props

def treadmill(ctx, x, y, s, t, speed=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    # console post + handle
    poly(ctx, [(330, -40), (360, -40), (300, -560), (270, -560)])
    fs(ctx, "#4a4a55", 6)
    rrect(ctx, 150, -620, 220, 90, 18)
    fs(ctx, "#2f2c36", 6)
    rrect(ctx, 170, -604, 120, 56, 8)
    src(ctx, "#57e3ff", 0.9)
    ctx.fill()
    from gfx import draw_text
    draw_text(ctx, "%d" % (5 + int(speed * 15)), 230, -576, 40, "#0b2a3a")
    line(ctx, [(150, -520), (-150, -470)], 16, "#9aa3ad")
    # deck
    rrect(ctx, -420, -80, 840, 80, 36)
    fs(ctx, "#3d3a48")
    rrect(ctx, -400, -96, 760, 34, 16)
    fs(ctx, "#1d1b24", 5)
    ctx.save()
    rrect(ctx, -400, -96, 760, 34, 16)
    ctx.clip()
    off = (t * 900 * speed) % 80
    for i in range(-2, 14):
        xx = -400 + i * 80 - off
        line(ctx, [(xx, -96), (xx - 14, -62)], 5, "#4a4758")
    ctx.restore()
    ctx.restore()


def scale_prop(ctx, x, y, s, text, t=0.0, color="#57e3ff"):
    from gfx import draw_text
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rrect(ctx, -170, -60, 340, 70, 24)
    fs(ctx, "#f4f4f4")
    rrect(ctx, -90, -48, 180, 44, 10)
    fs(ctx, "#1d1b24", 5)
    draw_text(ctx, text, 0, -26, 38, color)
    ctx.restore()


def pizza_slice(ctx, x, y, s, rot=0.0, cry=False, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    poly(ctx, [(-90, -60), (90, -60), (0, 140)])
    fs(ctx, "#ffcf5a", 7)
    rrect(ctx, -100, -86, 200, 40, 20)
    fs(ctx, "#d98a3a", 7)
    for px, py in ((-30, -20), (30, -10), (0, 50)):
        circle(ctx, px, py, 16)
        fs(ctx, "#e5403a", 4)
    if cry:
        for side in (-1, 1):
            circle(ctx, side * 24, -36, 9)
            src(ctx, INK)
            ctx.fill()
            d = (t * 2 + (0.5 if side > 0 else 0)) % 1
            circle(ctx, side * 24, -20 + 40 * d, 6)
            src(ctx, "#6cc6ff", 1 - d)
            ctx.fill()
        ctx.arc(0, 0, 14, 1.15 * math.pi, 1.85 * math.pi)
        src(ctx, INK)
        ctx.set_line_width(5)
        ctx.stroke()
    ctx.restore()


def salad(ctx, x, y, s, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for i, (lx, ly, c) in enumerate(((-50, -40, "#7CE35B"), (0, -60, "#5cc23e"), (50, -40, "#7CE35B"),
                                     (-20, -30, "#e5403a"), (30, -34, "#ff8a3d"))):
        circle(ctx, lx, ly + 4 * math.sin(t * 3 + i), 34 if i < 3 else 16)
        fs(ctx, c, 5)
    ctx.move_to(-110, -30)
    ctx.curve_to(-100, 60, 100, 60, 110, -30)
    ctx.close_path()
    fs(ctx, "#ffffff", 7)
    ctx.restore()


def invitation(ctx, x, y, s, rot=0.0):
    from gfx import draw_text
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    rrect(ctx, -230 + 12, -160 + 14, 460, 320, 24)
    src(ctx, INK)
    ctx.fill()
    rrect(ctx, -230, -160, 460, 320, 24)
    fs(ctx, "#fff3f7", 8)
    heart(ctx, 0, -70, 44)
    fs(ctx, "#ff4f86", 6)
    draw_text(ctx, "FIESTA DE LUNA", 0, 30, 62, "#e8325f")
    draw_text(ctx, "¡ESTÁS INVITADO!", 0, 100, 48, INK)
    ctx.restore()


def calendar(ctx, x, y, s, day, lt=1.0, color="#e5403a", label="DÍA"):
    """Big calendar page. lt<0.25: the old page flips away."""
    from gfx import back, draw_text
    k = back(lt / 0.25)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * k, s * k)
    ctx.rotate(-0.04)
    rrect(ctx, -190 + 12, -200 + 14, 380, 400, 26)
    src(ctx, INK)
    ctx.fill()
    rrect(ctx, -190, -200, 380, 400, 26)
    fs(ctx, "#ffffff", 9)
    rrect(ctx, -190, -200, 380, 110, 26)
    fs(ctx, color, 9)
    for side in (-1, 1):
        rrect(ctx, side * 90 - 12, -230, 24, 60, 12)
        fs(ctx, "#cfd6e6", 6)
    draw_text(ctx, label, 0, -145, 70, "#ffffff")
    draw_text(ctx, str(day), 0, 60, 230, INK)
    ctx.restore()
