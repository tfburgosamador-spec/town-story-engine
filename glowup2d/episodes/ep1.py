"""GLOW UP - Episodio 1: "El más feo del pueblo".

Tito is introduced (ugly), meets Luna, promises to win her, takes a bath (first change), then the viewers vote.
Each sentence has 1-3 shots; a shot is a draw(ctx, lt, d, t) function (lt = seconds into the shot, d = its length).
"""
import math

from chars import UGLY, bubbles, fly, fly_swarm, luna, stink, stink_cloud, tito
from gfx import (INK, W, H, back, circle, clamp, draw_text, ease_in_out, ease_out, ellipse, fs, heart, line, rrect,
                 sparkles, spring, src, sticker, star, wob)
from scenes import FLOOR, bathroom, bathtub_front, bedroom, burst, hallway, hearts_rain, street, sunset

EP = 1
END_HOLD = 1.4
CLEAN = dict(UGLY, dirty=0.0, flies=0, stink=0.0, drool=0.0)


# ---------------------------------------------------------------- helpers

def cam(ctx, lt, d, cx=540, cy=960, z=1.0, z2=None, kick=0.07):
    zz = z if z2 is None else z + (z2 - z) * ease_in_out(lt / max(d, 0.01))
    if z2 is None:
        zz *= 1 + 0.035 * lt / max(d, 0.01)  # slow push-in keeps every shot alive
    zz *= 1 + kick * (1 - ease_out(lt / 0.22))
    ctx.translate(W / 2, H / 2)
    ctx.scale(zz, zz)
    ctx.translate(-cx, -cy)


def face_cam(ctx, lt, d, z=2.3, dy=0, dx=0, x=540, z2=None, kick=0.07):
    """Close-up on Tito drawn at (x, FLOOR) size 1."""
    cam(ctx, lt, d, x + dx, FLOOR - 520 + dy, z, z2, kick)


def shake(ctx, lt, amt=14, dur=0.25):
    if lt < dur:
        k = (1 - lt / dur) * amt
        ctx.translate(k * math.sin(lt * 90), k * math.cos(lt * 70))


def clock(ctx, x, y, r, t, speed=8):
    circle(ctx, x, y, r)
    fs(ctx, "#ffffff", 10)
    for i in range(12):
        a = i * math.pi / 6
        line(ctx, [(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8),
                   (x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9)], 6)
    a1 = t * speed
    a2 = t * speed / 12
    line(ctx, [(x, y), (x + math.sin(a1) * r * 0.75, y - math.cos(a1) * r * 0.75)], 9)
    line(ctx, [(x, y), (x + math.sin(a2) * r * 0.5, y - math.cos(a2) * r * 0.5)], 12)
    circle(ctx, x, y, 12)
    fs(ctx, "#e5403a", 4)


def confetti(ctx, t, n=60, seed=2):
    import random
    rnd = random.Random(seed)
    cols = ["#ffd23f", "#ff4f86", "#7CE35B", "#57c7ff", "#ff8a3d"]
    for i in range(n):
        x0 = rnd.uniform(0, W)
        sp = rnd.uniform(500, 900)
        y = -50 + t * sp - rnd.uniform(0, 600)
        if y < -60 or y > H:
            continue
        ctx.save()
        ctx.translate(x0 + 40 * math.sin(t * 3 + i), y)
        ctx.rotate(t * 6 + i)
        ctx.rectangle(-12, -7, 24, 14)
        src(ctx, cols[i % len(cols)])
        ctx.fill()
        ctx.restore()


def flowers(ctx, t, pts):
    for i, (x, y) in enumerate(pts):
        k = back((t - i * 0.06) / 0.3)
        if k <= 0:
            continue
        r = 26 * k
        for p in range(5):
            a = p * 2 * math.pi / 5 + t
            circle(ctx, x + r * math.cos(a), y + r * math.sin(a), r * 0.7)
            fs(ctx, ["#ff8ac0", "#ffffff", "#ffd23f"][i % 3], 4)
        circle(ctx, x, y, r * 0.55)
        fs(ctx, "#ffb12b", 4)


def thought(ctx, x, y, lt, r=210):
    k = back(lt / 0.35)
    for i, (dx, dy, rr) in enumerate(((-150, 300, 22), (-110, 230, 34))):
        if lt > i * 0.08:
            circle(ctx, x + dx, y + dy, rr)
            fs(ctx, "#ffffff", 7)
    if k <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    for a in range(10):
        ang = a * 2 * math.pi / 10
        circle(ctx, math.cos(ang) * r * 0.8, math.sin(ang) * r * 0.6, r * 0.38)
    fs(ctx, "#ffffff", 7)
    for a in range(10):
        ang = a * 2 * math.pi / 10
        circle(ctx, math.cos(ang) * r * 0.8, math.sin(ang) * r * 0.6, r * 0.38 - 7)
    src(ctx, "#ffffff")
    ctx.fill()
    ellipse(ctx, 0, 0, r * 0.95, r * 0.7)
    src(ctx, "#ffffff")
    ctx.fill()
    ctx.restore()


def comment_icon(ctx, x, y, s, lt):
    k = back(lt / 0.3)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * k, s * k)
    rrect(ctx, -120, -90, 240, 160, 50)
    ctx.move_to(-60, 60)
    ctx.line_to(-90, 120)
    ctx.line_to(-10, 66)
    fs(ctx, "#ffffff", 10)
    for i in range(3):
        circle(ctx, -60 + i * 60, -10, 16)
        src(ctx, INK)
        ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- the shots

def s_hook(ctx, lt, d, t):
    bedroom(ctx, t)
    fall = 0.28
    if lt < fall:
        y = FLOOR - 700 * (1 - (lt / fall) ** 2)
        sq = -0.25
    else:
        y = FLOOR
        sq = 0.5 * math.exp(-(lt - fall) * 9) * math.cos((lt - fall) * 30)
    shake(ctx, lt - fall, 22, 0.3)
    cam(ctx, lt, d, 540, 1080, 1.15, kick=0)
    tito(ctx, 540, y, 1.0, t, expr="shock" if lt < fall + 0.25 else "meh", extra={"squash": sq})
    if lt > fall:
        fly_swarm(ctx, 540, FLOOR - 560, 5, t, r=300, s=1.8)
        stink(ctx, 540, FLOOR - 720, t, 5, 360)
        ctx.save()
        ctx.translate(540, FLOOR)
        for i in range(8):  # dust puff on landing
            k = clamp((lt - fall) / 0.4)
            a = math.pi + i * math.pi / 7
            circle(ctx, math.cos(a) * (120 + 260 * k), -10 + math.sin(a) * 50 * k, 40 * (1 - k))
            src(ctx, "#ffffff", 0.8 * (1 - k))
            ctx.fill()
        ctx.restore()


def s_title(ctx, lt, d, t):
    burst(ctx, t, "#ffe066", "#ffc23d")
    face_cam(ctx, lt, d, 1.35, dy=180)
    tito(ctx, 540, FLOOR, 1.0, t, expr="meh")
    fly_swarm(ctx, 540, FLOOR - 560, 4, t, r=320, s=1.7)
    ctx.identity_matrix() if False else None


def s_title_over(ctx, lt, d, t):
    s_title(ctx, lt, d, t)


def s_pimples(ctx, lt, d, t):
    burst(ctx, t, "#ff9a8a", "#ff7a6a")
    face_cam(ctx, lt, d, 2.4)
    tito(ctx, 540, FLOOR, 1.0, t, expr="meh", extra={"pimple_pop": lt * 1.6})


def s_unibrow(ctx, lt, d, t):
    burst(ctx, t, "#c9a6ff", "#a983f5")
    face_cam(ctx, lt, d, 3.4, dy=-70, z2=3.9)
    tito(ctx, 540, FLOOR, 1.0, t * 1.8, expr="meh")


def s_chin(ctx, lt, d, t):
    burst(ctx, t, "#9be7ff", "#6fd3f7")
    face_cam(ctx, lt, d, 2.6, dy=150)
    tito(ctx, 540, FLOOR, 1.0, t, expr="meh", extra={"jiggle": 1.0})


def s_bags(ctx, lt, d, t):
    bedroom(ctx, t)
    face_cam(ctx, lt, d, 3.2, dy=-10)
    tito(ctx, 540, FLOOR, 1.0, t, expr="meh", look_at=(0.6, 0))
    ctx.identity_matrix()
    ctx.rectangle(0, 0, W, H)
    src(ctx, "#3fd0ff", 0.12 + 0.05 * math.sin(t * 9))
    ctx.fill()
    sticker(ctx, "3:47 AM", 540, 470, lt, "#57c7ff", size=120, rot=0.05)


def s_short(ctx, lt, d, t):
    burst(ctx, t, "#b9f6a0", "#8fe57a")
    cam(ctx, lt, d, 540, 1150, 0.95)
    # height ruler
    rrect(ctx, 760, 600, 110, 900, 10)
    fs(ctx, "#ffe9a8", 7)
    for i in range(19):
        y = 1500 - i * 50
        line(ctx, [(760, y), (760 + (50 if i % 2 == 0 else 28), y)], 5)
    tito(ctx, 470, FLOOR, 0.95, t, expr="sad", extra={"squash": 0.25 * math.exp(-lt * 6) * math.cos(lt * 25)})
    sticker(ctx, "BAJITO", 470, 640, lt, "#ffd23f", size=110, rot=-0.08, delay=0.05)


def s_belly(ctx, lt, d, t):
    burst(ctx, t, "#ffd0a8", "#ffb27a")
    cam(ctx, lt, d, 540, FLOOR - 250, 2.2)
    jig = math.sin(lt * 18) * math.exp(-lt * 2.5)
    tito(ctx, 540, FLOOR, 1.0, t, expr="meh", look=dict(belly=1.0 + 0.18 * jig))
    ctx.identity_matrix()
    sticker(ctx, "GORDITO", 540, 560, lt, "#ff8a3d", fg="#ffffff", size=120, rot=0.06, delay=0.1)


def s_tuesday(ctx, lt, d, t):
    bedroom(ctx, t)
    cam(ctx, lt, d, 540, 1150, 1.05)
    tito(ctx, 540, FLOOR, 1.0, t, expr="meh", pose="hips")
    stink(ctx, 540, FLOOR - 650, t, 6, 420, 0.95)
    stink_cloud(ctx, 300, FLOOR - 250, 160, t)
    stink_cloud(ctx, 800, FLOOR - 380, 140, t + 1)
    fly_swarm(ctx, 540, FLOOR - 560, 5, t, r=320, s=1.7)
    # calendar
    ctx.save()
    ctx.translate(840, 600)
    ctx.rotate(0.06)
    rrect(ctx, -150, -150, 300, 300, 18)
    fs(ctx, "#ffffff", 8)
    rrect(ctx, -150, -150, 300, 90, 18)
    fs(ctx, "#e5403a", 8)
    draw_text(ctx, "SIN BAÑO", 0, -104, 50, "#ffffff")
    draw_text(ctx, "%d" % min(9, 1 + int(lt * 8)), 0, 40, 150, INK)
    draw_text(ctx, "DÍAS", 0, 120, 44, INK)
    ctx.restore()


def s_flies(ctx, lt, d, t):
    street(ctx, t, scroll=lt * 520)
    cam(ctx, lt, d, 540, 1100, 1.0)
    tito(ctx, 470, FLOOR + 60, 0.95, t, expr="sad", pose="walk")
    fly_swarm(ctx, 430, FLOOR - 470, 8, t, r=330, s=1.8)
    for i in range(4):  # a trail of flies behind him
        fly(ctx, 100 - i * 90 + 30 * math.sin(t * 5 + i), FLOOR - 600 + 40 * math.sin(t * 7 + i), 1.6, t + i)


def s_dream(ctx, lt, d, t):
    sunset(ctx, t)
    cam(ctx, lt, d, 540, 1150, 1.0)
    tito(ctx, 360, FLOOR, 0.9, t, expr="love", pose="think", look_at=(1, -1))
    thought(ctx, 700, 640, lt - 0.15)
    if lt > 0.35:
        ctx.save()
        ctx.translate(700, 640)
        k = back((lt - 0.35) / 0.3)
        ctx.scale(k, k)
        heart(ctx, 0, 10, 110 + 8 * math.sin(t * 8))
        fs(ctx, "#ff4f86", 9)
        draw_text(ctx, "?", 0, 0, 120, "#ffffff", 10)
        ctx.restore()


def s_luna_reveal(ctx, lt, d, t):
    burst(ctx, t, "#ffb3d1", "#ff8fbc", spin=0.35)
    hearts_rain(ctx, t)
    k = spring(lt / 0.9)
    cam(ctx, lt, d, 540, 1060, 1.05)
    ctx.save()
    ctx.translate(540, FLOOR + 60)
    ctx.scale(0.4 + 0.6 * k, 0.4 + 0.6 * k)
    luna(ctx, 0, 0, 1.25, t, expr="smile", pose="hair", look_at=(0, 0.2))
    ctx.restore()
    sparkles(ctx, t, [(250, 700), (840, 640), (200, 1150), (900, 1100), (540, 330), (760, 900), (300, 450)], 40)


def s_tito_love(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2")
    hearts_rain(ctx, t, 18, 7)
    face_cam(ctx, lt, d, 2.1, dy=60)
    tito(ctx, 540, FLOOR, 1.0, t, expr="love", extra={"jump": abs(math.sin(lt * 9)) * 30})


def two_in_hall(ctx, lt, d, t, tito_kw, luna_kw, luna_x=780, z=1.0, cx=540, cy=1080):
    hallway(ctx, t)
    cam(ctx, lt, d, cx, cy, z)
    tito(ctx, 300, FLOOR + 80, 0.82, t, **tito_kw)
    luna(ctx, luna_x, FLOOR + 80, 0.92, t, **luna_kw)


def s_wave(ctx, lt, d, t):
    two_in_hall(ctx, lt, d, t, dict(expr="grin", pose="wave", look_at=(1, 0)),
                dict(expr="smile", pose="idle", look_at=(-1, 0)))
    fly_swarm(ctx, 300, FLOOR + 80 - 440, 4, t, r=240, s=1.4)
    stink(ctx, 300, FLOOR - 520, t, 4, 260)


def s_nose(ctx, lt, d, t):
    burst(ctx, t, "#c8f59a", "#a6e66f")
    cam(ctx, lt, d, 540, FLOOR - 690 * 1.2 + 60, 2.0)
    luna(ctx, 540, FLOOR, 1.2, t, expr="disgust", pose="nose")
    stink_cloud(ctx, 260 + lt * 150, FLOOR - 820, 180, t, 0.8)
    fly(ctx, 300 + lt * 200, FLOOR - 1000 + 30 * math.sin(t * 6), 2.2, t)


def s_run_away(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, 1080, 1.0)
    lx = 760 + 1400 * ease_in_out(lt / (d * 0.9)) ** 1.6
    tito(ctx, 300, FLOOR + 80, 0.82, t, expr="sad", look_at=(1, 0))
    luna(ctx, lx, FLOOR + 80, 0.92, t, expr="disgust", pose="run", extra={"lean": 0.18})
    for i in range(6):  # dust behind her
        k = (lt * 2 + i / 6) % 1
        circle(ctx, lx - 120 - k * 220, FLOOR + 60 - k * 30, 40 * (1 - k))
        src(ctx, "#ffffff", 0.8 * (1 - k))
        ctx.fill()
    fly_swarm(ctx, 300, FLOOR + 80 - 440, 4, t, r=240, s=1.4)


def s_promise(ctx, lt, d, t):
    sunset(ctx, t)
    cam(ctx, lt, d, 540, 1000, 1.1)
    tito(ctx, 540, FLOOR, 1.05, t, expr="determined", pose="fist", extra={"jump": 40 * spring(lt / 0.5) - 40})
    sparkles(ctx, t, [(250, 500), (820, 450), (900, 800), (180, 850)], 36)


def s_promise_face(ctx, lt, d, t):
    burst(ctx, t, "#ff6a5a", "#e5403a", spin=0.5)
    shake(ctx, lt, 10)
    face_cam(ctx, lt, d, 2.2, dy=20)
    tito(ctx, 540, FLOOR, 1.0, t, expr="determined", pose="fist")
    ctx.identity_matrix()
    sticker(ctx, "¡VOY A CONQUISTARLA!", 540, 470, lt, "#ffd23f", size=86, rot=-0.05)


def s_you(ctx, lt, d, t):
    burst(ctx, t, "#7ff0d0", "#43d6b0", spin=0.5)
    cam(ctx, lt, d, 540, 1150, 1.0, 1.35, kick=0.1)
    tito(ctx, 540, FLOOR, 1.0, t, expr="grin", pose="point")
    # big pointing hand toward the viewer
    k = back(lt / 0.3)
    ctx.save()
    ctx.translate(600, FLOOR - 330)
    ctx.scale(k * 1.6, k * 1.6)
    circle(ctx, 0, 0, 40)
    fs(ctx, "#f2b98c")
    rrect(ctx, -12, -80, 26, 60, 12)
    fs(ctx, "#f2b98c", 6)
    ctx.restore()
    ctx.identity_matrix()
    sticker(ctx, "TÚ DECIDES", 540, 470, lt, "#ffffff", size=120, rot=0.05, delay=0.1)


def s_step1(ctx, lt, d, t):
    bathroom(ctx, t)
    cam(ctx, lt, d, 540, 1080, 1.1)
    tito(ctx, 440, FLOOR, 1.0, t, expr="grin", pose="soap", extra={"soap": True})
    bathtub_front(ctx, t)
    fly_swarm(ctx, 440, FLOOR - 560, 4, t, r=300, s=1.6)
    ctx.identity_matrix()
    sticker(ctx, "PASO 1: BAÑARSE", 540, 480, lt, "#7CE35B", size=104, rot=-0.06)


def s_soap(ctx, lt, d, t):
    bathroom(ctx, t)
    cam(ctx, lt, d, 520, 1020, 1.3)
    tito(ctx, 440, FLOOR, 1.0, t * 1.5, look=dict(dirty=max(0, 1 - lt / d)), expr="happy", pose="soap",
         extra={"soap": True})
    bathtub_front(ctx, t, water_dark=0.2)
    bubbles(ctx, t, (0, 500, W, 1500), 34)
    clock(ctx, 840, 620, 110, t, speed=14)
    ctx.identity_matrix()
    sticker(ctx, "1 HORA", 820, 830, lt, "#57c7ff", size=80, rot=0.08)


def s_black(ctx, lt, d, t):
    bathroom(ctx, t)
    cam(ctx, lt, d, 500, 1150, 1.5)
    tito(ctx, 440, FLOOR, 1.0, t, look=CLEAN, expr="shock", pose="idle", look_at=(0, 1))
    bathtub_front(ctx, t, water_dark=clamp(lt / 0.4))
    for i in range(5):  # dark bubbles
        circle(ctx, 120 + i * 170, 1340 - 20 * abs(math.sin(t * 4 + i)), 24)
        fs(ctx, "#3a3028", 5)


def s_flies_cry(ctx, lt, d, t):
    bathroom(ctx, t)
    cam(ctx, lt, d, 700, 700, 1.4)
    for i in range(6):
        k = clamp(lt / d * 1.3 - i * 0.08)
        x = 260 + (i % 3) * 120 + k * 560
        y = 980 + (i // 3) * 150 - i * 10 - k * 560 + 20 * math.sin(t * 6 + i)
        fly(ctx, x, y, 2.2, t + i, crying=True, flip=-1)


def s_flowers(ctx, lt, d, t):
    burst(ctx, t, "#c6ffb3", "#9cf08a", spin=0.4)
    cam(ctx, lt, d, 540, 1100, 1.05)
    tito(ctx, 540, FLOOR, 1.0, t, look=CLEAN, expr="happy", pose="jump",
         extra={"jump": 50 * abs(math.sin(lt * 5)), "blush": True})
    flowers(ctx, lt, [(200, 700), (880, 760), (160, 1150), (930, 1200), (300, 450), (800, 420), (540, 320)])
    sparkles(ctx, t, [(250, 900), (850, 980), (540, 560), (400, 1300), (700, 1350)], 44)


def s_next_day(ctx, lt, d, t):
    hallway(ctx, t)
    cam(ctx, lt, d, 540, 1080, 1.0)
    lx = 1250 - 1000 * (lt / d)
    tito(ctx, 330, FLOOR + 80, 0.82, t, look=CLEAN, expr="shock", look_at=(1, 0))
    luna(ctx, lx, FLOOR + 80, 0.92, t, expr="smile", pose="walk", look_at=(-1, 0))
    ctx.identity_matrix()
    sticker(ctx, "AL OTRO DÍA", 540, 470, lt, "#ffd23f", size=96, rot=0.04)


def s_no_nose(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2")
    cam(ctx, lt, d, 540, FLOOR - 690 * 1.2 + 60, 2.0)
    luna(ctx, 540, FLOOR, 1.2, t, expr="smile", pose="idle", look_at=(-0.8, 0))
    sparkles(ctx, t, [(250, 600), (820, 700), (300, 1100)], 34)


def s_yes(ctx, lt, d, t):
    burst(ctx, t, "#ffe066", "#ffc23d", spin=0.6)
    confetti(ctx, lt)
    cam(ctx, lt, d, 540, 1100, 1.05)
    tito(ctx, 540, FLOOR, 1.0, t, look=CLEAN, expr="happy", pose="jump",
         extra={"jump": 120 * abs(math.sin(lt * 6))})


def s_far(ctx, lt, d, t):
    src(ctx, "#4a4458")
    ctx.paint()
    face_cam(ctx, lt, d, 2.0, z2=2.6, kick=0)
    tito(ctx, 540, FLOOR, 1.0, t, look=CLEAN, expr="sad")


def s_what(ctx, lt, d, t):
    burst(ctx, t, "#c9a6ff", "#a983f5", spin=0.3)
    cam(ctx, lt, d, 540, 1100, 1.05)
    tito(ctx, 540, FLOOR, 1.0, t, look=CLEAN, expr="grin", pose="shrug")
    for i, (x, y) in enumerate(((180, 560), (880, 640), (820, 360))):
        k = back((lt - i * 0.12) / 0.3)
        if k > 0:
            draw_text(ctx, "?", x, y + 15 * math.sin(t * 4 + i), 200, "#ffffff", 14, scale=k, rot=0.2 * (i - 1))


OPTIONS = [("UNICEJA", "#c9a6ff", dict(dy=-70, z=3.0)), ("GRANOS", "#ff9a8a", dict(dy=-60, z=1.7)),
           ("PANZA", "#ffd0a8", None)]


def option_panel(ctx, i, x, y, w, h, t, lt, lit):
    name, col, fc = OPTIONS[i]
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
    if fc:
        z = fc["z"] * 0.42
        ctx.translate(-w * 0.18, 0)
        ctx.scale(z, z)
        ctx.translate(0, 520 - fc["dy"])
        tito(ctx, 0, 0, 1.0, t, look=CLEAN, expr="meh")
    else:
        ctx.translate(-w * 0.18, 0)
        ctx.scale(0.62, 0.62)
        ctx.translate(0, 250)
        tito(ctx, 0, 0, 1.0, t, look=dict(CLEAN, belly=1.0 + 0.12 * math.sin(t * 10)), expr="meh")
    ctx.restore()
    letter = "ABC"[i]
    draw_text(ctx, letter, w * 0.14, -40, 110, "#ffffff", 12)
    draw_text(ctx, name, w * 0.22, 60, 90, "#ffffff", 12)
    if lit:
        rrect(ctx, -w / 2, -h / 2, w, h, 26)
        src(ctx, "#ffffff")
        ctx.set_line_width(14)
        ctx.stroke()
    ctx.restore()


def vote_board(ctx, lt, d, t, lit=None, comment=False):
    burst(ctx, t, "#3b3670", "#2b2457", spin=0.15)
    for i in range(3):
        option_panel(ctx, i, 90, 300 + i * 340, 900, 300, t, lt, lit == i)
    if comment:
        comment_icon(ctx, 860, 1720, 0.9, lt)


def s_options(ctx, lt, d, t):
    # light each option while its word is said (A at ~10%, B ~45%, C ~80% of the sentence)
    u = lt / d
    lit = 0 if u < 0.42 else 1 if u < 0.72 else 2
    vote_board(ctx, lt, d, t, lit)


def s_comment(ctx, lt, d, t):
    vote_board(ctx, lt + 1, d, t, None, comment=True)
    ctx.save()
    tito(ctx, 230, 1920, 0.62, t, look=CLEAN, expr="grin", pose="point")
    ctx.restore()


def s_next(ctx, lt, d, t):
    burst(ctx, t, "#ffe066", "#ffc23d", spin=0.5)
    face_cam(ctx, lt, d, 1.3, dy=400)
    tito(ctx, 540, FLOOR, 1.0, t, look=CLEAN, expr="grin", pose="point")
    ctx.identity_matrix()
    sticker(ctx, "¿A, B o C?", 540, 390, lt, "#ffffff", size=130, rot=-0.05)
    comment_icon(ctx, 860, 1720, 0.9, lt)


# ---------------------------------------------------------------- the story

def sfx(*ev):
    return list(ev)


SENTENCES = [
    dict(text="Este es Tito, y es el chico más feo del pueblo.", hl=["Tito", "feo"], shots=[
        dict(name="hook", draw=s_hook, w=1.1, sfx=sfx((0, "~whoosh", 0.5, 0.3), (0.28, "hit_soft_0", 0.9),
                                                      (0.28, "~boing", 0.6, 0.8), (0.4, "~buzz", 0.18, 1.4))),
        dict(name="title", draw=s_title, w=1.0, sfx=sfx((0, "ui_scratch_0", 0.6)))]),
    dict(text="Tiene granos en toda la cara.", hl=["granos"], shots=[
        dict(name="granos", draw=s_pimples, sfx=sfx(*[(i * 0.09, "~pop", 0.35, 0.12) for i in range(12)]))]),
    dict(text="Una uniceja que parece un gusano peludo.", hl=["uniceja", "gusano"], shots=[
        dict(name="uniceja", draw=s_unibrow, sfx=sfx((0, "~whoosh", 0.4, 0.25), (0.3, "ui_glitch_0", 0.3)))]),
    dict(text="Doble papada.", hl=["papada"], shots=[
        dict(name="papada", draw=s_chin, sfx=sfx((0, "~boing", 0.7, 0.6), (0.35, "~boing", 0.5, 0.5)))]),
    dict(text="Ojeras de no dormir nunca.", hl=["ojeras"], shots=[
        dict(name="ojeras", draw=s_bags, sfx=sfx((0, "ui_toggle_0", 0.5)))]),
    dict(text="Es bajito, gordito, y no se baña desde el martes.", hl=["bajito", "gordito", "martes"], shots=[
        dict(name="bajito", draw=s_short, sfx=sfx((0, "~boing", 0.5, 0.5))),
        dict(name="gordito", draw=s_belly, sfx=sfx((0, "~boing", 0.6, 0.7))),
        dict(name="martes", draw=s_tuesday, w=1.2, sfx=sfx((0, "ui_drop_0", 0.5), (0, "~buzz", 0.15)))]),
    dict(text="Las moscas lo siguen a todas partes.", hl=["moscas"], shots=[
        dict(name="moscas", draw=s_flies, sfx=sfx((0, "~buzz", 0.3)))]),
    dict(text="Pero Tito tiene un sueño.", hl=["sueño"], shots=[
        dict(name="sueño", draw=s_dream, sfx=sfx((0.15, "~sparkle", 0.4, 1.0)))]),
    dict(text="Ella es Luna, la chica más bonita del pueblo.", hl=["Luna", "bonita"], shots=[
        dict(name="luna", draw=s_luna_reveal, w=1.4, flash=True, sfx=sfx((0, "~sparkle", 0.6, 1.0),
                                                                         (0, "~whoosh", 0.4, 0.3))),
        dict(name="tito_amor", draw=s_tito_love, sfx=sfx((0, "~boing", 0.4, 0.6)))]),
    dict(text="Tito la saludó una vez.", hl=["saludó"], shots=[
        dict(name="saludo", draw=s_wave, sfx=sfx((0, "step_tile_0", 0.4), (0.3, "~buzz", 0.12, 1.2)))]),
    dict(text="Luna se tapó la nariz y salió corriendo.", hl=["nariz", "corriendo"], shots=[
        dict(name="nariz", draw=s_nose, sfx=sfx((0, "ui_error_0", 0.4))),
        dict(name="corre", draw=s_run_away, sfx=sfx((0, "~whoosh", 0.6, 0.5), *[(0.1 + i * 0.13, "step_tile_%d" % (i % 6), 0.35) for i in range(6)]))]),
    dict(text="Ese día, Tito hizo una promesa: voy a conquistarla.", hl=["promesa", "conquistarla"], shots=[
        dict(name="promesa", draw=s_promise, w=1.0, sfx=sfx((0, "~whoosh", 0.4, 0.3))),
        dict(name="promesa_cara", draw=s_promise_face, w=1.1, sfx=sfx((0, "punch_0", 0.6), (0.05, "~ding", 0.4, 1.0)))]),
    dict(text="Y ustedes van a decidir cómo.", hl=["ustedes", "decidir"], shots=[
        dict(name="ustedes", draw=s_you, sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.1, "ui_pop_0", 0.6)))]),
    dict(text="Primer paso: bañarse.", hl=["bañarse"], shots=[
        dict(name="paso1", draw=s_step1, sfx=sfx((0, "ui_confirm_0", 0.6)))]),
    dict(text="Una hora de jabón.", hl=["jabón"], shots=[
        dict(name="jabon", draw=s_soap, sfx=sfx((0, "~water", 0.25)))]),
    dict(text="El agua salió negra.", hl=["negra"], shots=[
        dict(name="negra", draw=s_black, sfx=sfx((0, "ui_scratch_1", 0.5), (0.1, "~water", 0.15, 0.8)))]),
    dict(text="Las moscas se fueron llorando.", hl=["llorando"], shots=[
        dict(name="moscas_lloran", draw=s_flies_cry, sfx=sfx((0, "~buzz", 0.3)))]),
    dict(text="Tito salió oliendo a flores.", hl=["flores"], shots=[
        dict(name="flores", draw=s_flowers, flash=True, sfx=sfx((0, "~sparkle", 0.7, 1.2), (0.3, "~ding", 0.4, 1.0)))]),
    dict(text="Al otro día, Luna pasó a su lado... y no se tapó la nariz.", hl=["Luna", "no"], shots=[
        dict(name="pasa", draw=s_next_day, w=1.3, sfx=sfx(*[(i * 0.4, "step_tile_%d" % (i % 6), 0.3) for i in range(5)])),
        dict(name="no_nariz", draw=s_no_nose, w=1.0, sfx=sfx((0.1, "~sparkle", 0.5, 1.0)))]),
    dict(text="Funcionó.", hl=["funcionó"], shots=[
        dict(name="funciono", draw=s_yes, sfx=sfx((0, "ui_confirm_1", 0.6), (0, "~boing", 0.4, 0.5)))]),
    dict(text="Pero todavía le falta muchísimo.", hl=["muchísimo"], shots=[
        dict(name="falta", draw=s_far, sfx=sfx((0, "~fail", 0.6, 1.6)))]),
    dict(text="¿Qué le cambiamos ahora?", hl=["ahora"], shots=[
        dict(name="que", draw=s_what, sfx=sfx((0, "ui_question_0", 0.6)))]),
    dict(text="¿La uniceja, los granos o la panza?", hl=["uniceja", "granos", "panza"], shots=[
        dict(name="opciones", draw=s_options, sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "ui_pop_1", 0.5),
                                                      (0.15, "ui_pop_2", 0.5), (0.25, "ui_pop_3", 0.5)))]),
    dict(text="Comenta. Lo más votado pasa en el próximo video.", hl=["comenta", "próximo"], shots=[
        dict(name="comenta", draw=s_comment, sfx=sfx((0, "ui_maximize_0", 0.5))),
        dict(name="proximo", draw=s_next, sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.1, "~sparkle", 0.4, 1.0)))]),
]


def hud_at(t, shots):
    """Glow-up meter goes 0 -> 10% when he smells like flowers; Luna 0 -> 5% when she doesn't cover her nose."""
    start = {s["name"]: s["start"] for s in shots}
    glow, love = 0, 0
    g_from, g_t = None, 0.0
    if t >= start["flores"]:
        glow, g_from, g_t = 10, 0, (t - start["flores"]) / 0.8
    if t >= start["no_nariz"]:
        love = 5 if t - start["no_nariz"] > 0.4 else 0
    return dict(ep=EP, glow=glow, love=love, glow_from=g_from, glow_t=g_t)
