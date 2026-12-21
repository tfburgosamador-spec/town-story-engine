"""GLOW UP - Día 2: "La panza" (the viewers voted PANZA). One short = one day.

Hook = the vote result. Deadline = 30 days until Luna's party. Open loop = "Luna did something nobody expected".
Comedy in the gym, a rival with a face (Bruno), a day-counter montage on a rising track, a transformation on the
drop, the payoff (Luna winks), a gag on the rival, then the next vote.
"""
import math

import cairo

from chars import UGLY, barbell, head, bruno, dumbbell, luna, shake_cup, tito
from episodes.ep1 import cam, comment_icon, confetti, face_cam, shake
from gfx import (screen, INK, W, H, back, circle, clamp, draw_text, dust, ease_in_out, ease_out, ellipse, fs, heart,
                 hstreaks, impact_star, line, paint_blurred, rrect, sparkles, speed_lines, spring, src, star,
                 sticker, sweat, wob)
from scenes import (FLOOR, burst, calendar, gym, hearts_rain, invitation, kitchen_night, party, pizza_slice,
                    salad, scale_prop, treadmill)

EP = 2
END_HOLD = 1.3
SPEED = 1.2
GAP = 0.07
MUSIC_GAIN = 0.16
VIGNETTE = 0.30
WARM = 0.03

GYMLOOK = dict(UGLY, dirty=0.0, flies=0, stink=0.0, drool=0.0, outfit="gym")


def look(belly, outfit="gym"):
    return dict(GYMLOOK, belly=belly, outfit=outfit)


def gym_blur(ctx, dim=0.08):
    paint_blurred(ctx, "gym", lambda c: gym(c, 0.0), 18, dim)


def party_blur(ctx, dim=0.05):
    paint_blurred(ctx, "party", lambda c: party(c, 0.6), 16, dim)


def silhouette(ctx, draw_fn, color=(0.05, 0.02, 0.1), alpha=1.0):
    ctx.push_group()
    draw_fn()
    pat = ctx.pop_group()
    ctx.set_source_rgba(*color, alpha)
    ctx.mask(pat)


def stars_dizzy(ctx, x, y, t, r=120):
    for i in range(5):
        a = t * 5 + i * 2 * math.pi / 5
        star(ctx, x + math.cos(a) * r, y + math.sin(a) * r * 0.35, 26)
        fs(ctx, "#ffd23f", 5)


def rain_cloud(ctx, x, y, t, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for i in range(6):
        d = (t * 2.2 + i / 6) % 1
        line(ctx, [(-90 + i * 36, 40 + d * 160), (-96 + i * 36, 64 + d * 160)], 7, "#6cc6ff", 1 - d)
    for dx, dy, r in ((-70, 0, 58), (0, -30, 72), (70, 0, 58)):
        circle(ctx, dx, dy, r)
    fs(ctx, "#6b7a99", 7)
    for dx, dy, r in ((-70, 0, 51), (0, -30, 65), (70, 0, 51)):
        circle(ctx, dx, dy, r)
    src(ctx, "#6b7a99")
    ctx.fill()
    ctx.restore()


def broken_heart(ctx, x, y, lt, s=1.0):
    k = back(lt / 0.25)
    split = clamp((lt - 0.35) / 0.3) * 40
    for side in (-1, 1):
        ctx.save()
        ctx.translate(x + side * split, y + split * 0.6)
        ctx.rotate(side * split / 200)
        ctx.scale(s * k, s * k)
        ctx.save()
        ctx.rectangle(-200 if side < 0 else 0, -200, 200, 400)
        ctx.clip()
        heart(ctx, 0, 0, 120)
        fs(ctx, "#e5403a", 10)
        ctx.restore()
        ctx.restore()
    if split > 2:
        line(ctx, [(x, y - 90), (x - 20, y - 30), (x + 20, y + 10), (x - 10, y + 70)], 8, INK)


def arrow_down(ctx, x, y, lt, s=1.0):
    k = back(lt / 0.25)
    ctx.save()
    ctx.translate(x, y + 18 * math.sin(lt * 10))
    ctx.scale(s * k, s * k)
    from gfx import poly
    poly(ctx, [(-40, -120), (40, -120), (40, 0), (90, 0), (0, 100), (-90, 0), (-40, 0)])
    fs(ctx, "#ffd23f", 9)
    ctx.restore()


def vote_bars(ctx, lt, t, names, finals, colors, win=2):
    """Bars racing up: the vote result."""
    burst(ctx, t, "#3b3670", "#2b2457", spin=0.2)
    draw_text(ctx, "USTEDES VOTARON", W / 2, 300, 96, "#ffffff", 10, shadow=8)
    base, maxh = 1240, 700
    for i, (n, f, c) in enumerate(zip(names, finals, colors)):
        x = 220 + i * 320
        u = 0.3 + 0.7 * ease_out(lt / (0.8 if i != win else 1.0))
        h = maxh * f * u
        rrect(ctx, x - 110 + 10, base - h + 12, 220, h, 20)
        src(ctx, INK)
        ctx.fill()
        rrect(ctx, x - 110, base - h, 220, h, 20)
        fs(ctx, c, 9)
        ctx.save()
        ctx.translate(x, base - h - 95)
        ctx.scale(0.42, 0.42)
        head(ctx, 0, 0, t + i, dict(GYMLOOK, outfit="shirt"), "shock" if i == win else "meh", (0, 0),
             {"jiggle": 1.0})
        ctx.restore()
        draw_text(ctx, "%d%%" % round(f * 100 * u), x, base - h - 210, 90, "#ffffff", 10)
        draw_text(ctx, n, x, base + 70, 70, "#ffffff", 8)
        # little Tito faces on top of each bar
    if lt > 0.9:
        x = 220 + win * 320
        sticker(ctx, "GANÓ", x - 60, base - maxh * finals[win] - 330, lt - 0.9, "#ffd23f", size=110, rot=-0.12)
        confetti(ctx, lt - 0.9, 50)


# ---------------------------------------------------------------- shots

def s_votes(ctx, lt, d, t):
    vote_bars(ctx, lt * 1.5, t, ["UNICEJA", "GRANOS", "PANZA"], [0.21, 0.27, 0.52],
              ["#c9a6ff", "#ff9a8a", "#ff8a3d"])


def s_belly_wins(ctx, lt, d, t):
    burst(ctx, t, "#ffd0a8", "#ffb27a", spin=0.6)
    speed_lines(ctx, t, W / 2, 1000, 30, 0.35)
    jig = math.sin(lt * 20) * math.exp(-lt * 3)
    shake(ctx, lt, 18, 0.3)
    cam(ctx, lt, d, 540, FLOOR - 260, 2.0)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(1.0 + 0.2 * jig, "shirt"), expr="shock")
    screen(ctx)
    sticker(ctx, "LA PANZA", 540, 1180, lt, "#ff8a3d", fg="#ffffff", size=140, rot=-0.06)


def s_30days(ctx, lt, d, t):
    burst(ctx, t, "#ff8a7a", "#ff6a5a", spin=0.4)
    face_cam(ctx, lt, d, 1.6, dy=230)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(1.0, "shirt"), expr="shock", extra={"effort": 0.3})
    sweat(ctx, 540, FLOOR - 700, t, 4, 220, 1.4)
    screen(ctx)
    calendar(ctx, 790, 620, 0.85, 30, lt, label="FALTAN")
    draw_text(ctx, "DÍAS", 790, 860, 70, "#ffffff", 10, shadow=6)


def s_invite(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.3)
    hearts_rain(ctx, t, 12, 5)
    cam(ctx, lt, d, 540, 1000, 1.0)
    luna(ctx, 760, FLOOR + 140, 1.05, t, expr="smile", pose="wave", look_at=(-0.5, 0))
    k = spring(lt / 0.7)
    invitation(ctx, 380, 900 - 400 * (1 - k), 1.1 * (0.5 + 0.5 * k), -0.1 + 0.3 * (1 - k))


def s_tease(ctx, lt, d, t):
    party_blur(ctx, 0.25)
    cam(ctx, lt, d, 540, 1000, 1.0, 1.12, kick=0)
    silhouette(ctx, lambda: luna(ctx, 540, FLOOR + 120, 1.25, t, expr="smile", pose="hair", extra={"no_shadow": 1}))
    for i, (x, y) in enumerate(((240, 620), (840, 560), (800, 980))):
        k = back((lt - i * 0.15) / 0.3)
        if k > 0:
            draw_text(ctx, "?", x, y + 12 * math.sin(t * 4 + i), 220, "#ffd23f", 14, scale=k, rot=0.2 * (i - 1))
    screen(ctx)
    sticker(ctx, "ESPERA EL FINAL", 540, 470, lt - 0.2, "#ffffff", size=96, rot=0.05)


def s_day1(ctx, lt, d, t):
    gym(ctx, t)
    cam(ctx, lt, d, 540, 1100, 1.0)
    x = 540 - 500 * (1 - ease_out(lt / 0.6))
    tito(ctx, x, FLOOR + 100, 0.95, t, look=look(1.0), expr="determined", pose="walk" if lt < 0.6 else "fist")
    screen(ctx)
    calendar(ctx, 820, 640, 0.7, 1, lt)


def s_treadmill(ctx, lt, d, t):
    gym(ctx, t)
    sp = 0.6 + 1.4 * clamp(lt / d)
    shake(ctx, 0.0, 3 * sp, 1)
    cam(ctx, lt, d, 540, 1150, 1.05, 1.25, kick=0.05)
    treadmill(ctx, 560, FLOOR + 80, 1.0, t, sp)
    tito(ctx, 480, FLOOR + 10, 0.88, t * (0.7 + sp * 0.6), look=look(1.0), expr="shock", pose="run",
         extra={"effort": clamp(lt / d), "sweaty": 1})
    sweat(ctx, 480, FLOOR - 470, t, 5, 200, 1.0)


def s_spit_out(ctx, lt, d, t):
    gym(ctx, t)
    shake(ctx, lt - 0.3, 26, 0.35)
    cam(ctx, lt, d, 540, 1100, 1.0)
    treadmill(ctx, 760, FLOOR + 80, 1.0, t, 3.0)
    u = clamp(lt / 0.32)
    x = 700 - 560 * u
    y = FLOOR + 10 - 380 * math.sin(u * math.pi) * 0.8
    ctx.save()
    ctx.translate(x, y - 300)
    ctx.rotate(-u * 5.5)
    ctx.translate(0, 300)
    tito(ctx, 0, 0, 0.85, t, look=look(1.0), expr="shock", pose="jump", extra={"no_shadow": 1})
    ctx.restore()
    if lt > 0.32:
        impact_star(ctx, 140, FLOOR - 300, 200, lt - 0.32)
        dust(ctx, 160, FLOOR, lt - 0.32)
    if lt < 0.32:
        hstreaks(ctx, t, 0.5)


def s_dizzy(ctx, lt, d, t):
    gym_blur(ctx)
    cam(ctx, lt, d, 640, 1250, 1.5)
    ctx.save()
    ctx.translate(980, FLOOR + 40)
    ctx.rotate(-math.pi / 2)
    tito(ctx, 0, 0, 0.9, t, look=look(1.0), expr="shock", pose="idle", extra={"no_shadow": 1})
    ctx.restore()
    stars_dizzy(ctx, 980 - 0.9 * 520, FLOOR - 60, t, 130)


def s_lift_try(ctx, lt, d, t):
    gym_blur(ctx)
    cam(ctx, lt, d, 540, 1050, 1.15)
    tremble = 6 * math.sin(t * 60)
    h = 0.15 + 0.1 * math.sin(lt * 4)
    ctx.translate(tremble, 0)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(1.0), expr="determined", pose="lift",
         extra={"lift_h": h, "hold": "barbell", "effort": 1.0, "sweaty": 1, "db_rot": 0.05 * math.sin(t * 30)})
    sweat(ctx, 540, FLOOR - 620, t, 6, 240, 1.2)


def s_bar_wins(ctx, lt, d, t):
    gym(ctx, t)
    shake(ctx, lt - 0.12, 30, 0.4)
    cam(ctx, lt, d, 540, 1250, 1.3)
    u = clamp(lt / 0.12)
    sq = 0.0 if u < 1 else 0.9 + 0.1 * math.sin(lt * 30) * math.exp(-lt * 5)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(1.0), expr="shock", pose="shrug", extra={"squash": sq * 1.6})
    by = (FLOOR - 640) + (520 * u if u < 1 else 520) + (lt > 0.12) * 4 * math.sin(lt * 40)
    barbell(ctx, 540, by, 0.0, 3)
    if lt > 0.12:
        impact_star(ctx, 540, by, 260, lt - 0.12, "#ffffff")
        dust(ctx, 540, FLOOR, lt - 0.12, 11, 380, 60)


def s_bruno_in(ctx, lt, d, t):
    burst(ctx, t, "#57a8ff", "#2f7bd6", spin=0.5)
    speed_lines(ctx, t, W / 2, 900, 36, 0.3)
    cam(ctx, lt, d, 540, 1080, 1.05, 1.2, kick=0.1)
    bruno(ctx, 540, FLOOR + 160, 1.15, t, expr="smug", pose="flex")
    sparkles(ctx, t, [(200, 500), (880, 520), (150, 1100), (940, 1050), (540, 300)], 46)
    screen(ctx)
    sticker(ctx, "BRUNO", 540, 470, lt - 0.1, "#ffd23f", size=150, rot=-0.07)


def s_bruno_lift(ctx, lt, d, t):
    gym(ctx, t)
    cam(ctx, lt, d, 540, 1050, 1.0)
    bruno(ctx, 600, FLOOR + 100, 1.0, t, expr="smug", pose="point", extra={"tilt": 0.05})
    # giant dumbbell in one hand, like a toy
    dumbbell(ctx, 260, FLOOR - 560 + 10 * math.sin(t * 6), 2.4, -0.2)
    tito(ctx, 200, FLOOR + 130, 0.55, t, look=look(1.0), expr="shock", look_at=(1, -1))


def s_bruno_laugh(ctx, lt, d, t):
    gym(ctx, t)
    cam(ctx, lt, d, 560, 1050, 1.0)
    tito(ctx, 270, FLOOR + 110, 0.8, t, look=look(1.0), expr="sad", look_at=(1, -0.5))
    bruno(ctx, 760, FLOOR + 110, 0.95, t, expr="laugh", pose="laugh")
    for i in range(3):
        k = back((lt - i * 0.12) / 0.25)
        if k > 0:
            draw_text(ctx, "JA", 640 + i * 120, 420 + i * 70 + 10 * math.sin(t * 9 + i), 110, "#ffffff", 12,
                      scale=k, rot=0.15 * (i - 1))


def s_bruno_says(ctx, lt, d, t):
    gym_blur(ctx)
    cam(ctx, lt, d, 540, FLOOR - 770 * 1.0 + 40, 2.1)
    bruno(ctx, 540, FLOOR, 1.0, t, expr="smug", pose="point", look_at=(-0.5, 0), extra={"tilt": -0.06})


def s_hurt(ctx, lt, d, t):
    src(ctx, "#3b4266")
    ctx.paint()
    face_cam(ctx, lt, d, 1.7, dy=200, z2=1.9, kick=0)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(1.0), expr="sad")
    screen(ctx)
    rain_cloud(ctx, 540, 330, t, 1.15)
    broken_heart(ctx, 830, 900, lt, 0.8)


def s_pizza_bye(ctx, lt, d, t):
    kitchen_night(ctx, t)
    cam(ctx, lt, d, 600, 1050, 1.05)
    tito(ctx, 380, FLOOR + 60, 0.95, t, look=look(1.0, "shirt"), expr="sad", pose="bye", look_at=(1, -0.3))
    u = clamp(lt / d)
    pizza_slice(ctx, 720 + 300 * u, 1080 - 520 * u, 1.3, 0.3 + u, True, t)
    salad(ctx, 640, 1230, 0.9, t)


def montage_cal(ctx, lt, day):
    calendar(ctx, 830, 560, 0.62, day, lt, color="#7CE35B" if day > 20 else "#e5403a")


def s_squats(ctx, lt, d, t):
    gym(ctx, t)
    cam(ctx, lt, d, 540, 1100, 1.05)
    u = abs(math.sin(lt * 6))
    tito(ctx, 470, FLOOR + 60, 0.95, t, look=look(0.85), expr="determined", pose="hold",
         extra={"squash": 0.8 * u, "effort": 0.6 * u, "sweaty": 1})
    sweat(ctx, 470, FLOOR - 450, t, 4, 180, 1.0)
    screen(ctx)
    montage_cal(ctx, lt, 5)
    draw_text(ctx, "x%d" % min(10, 1 + int(lt * 6.5)), 260, 640, 150, "#ffd23f", 14, shadow=10, rot=-0.08)


def s_run_ok(ctx, lt, d, t):
    gym(ctx, t)
    cam(ctx, lt, d, 540, 1120, 1.1)
    treadmill(ctx, 600, FLOOR + 80, 1.0, t, 2.0)
    tito(ctx, 520, FLOOR + 10, 0.88, t * 1.4, look=look(0.6), expr="grin", pose="run", extra={"sweaty": 1})
    bruno(ctx, 950, FLOOR + 200, 0.75, t, expr="shock", pose="hold", extra={"shake": True})
    screen(ctx)
    montage_cal(ctx, lt, 12)


def s_feet(ctx, lt, d, t):
    burst(ctx, t, "#b9f6a0", "#8fe57a", spin=0.4)
    cam(ctx, lt, d, 540, 1120, 1.0)
    tito(ctx, 540, FLOOR + 80, 1.0, t, look=look(0.35), expr="happy", look_at=(0, 1), extra={"tilt": 0.12})
    arrow_down(ctx, 790, FLOOR - 160, lt, 0.9)
    sparkles(ctx, t, [(430, FLOOR + 60), (650, FLOOR + 50), (540, FLOOR + 90)], 34)
    screen(ctx)
    montage_cal(ctx, lt, 20)


def s_scale(ctx, lt, d, t):
    burst(ctx, t, "#ffe066", "#ffc23d", spin=0.5)
    cam(ctx, lt, d, 540, 1250, 1.35)
    u = ease_out(lt / (d * 0.8))
    kg = round(95 - 12 * u)
    tito(ctx, 540, FLOOR - 40, 1.0, t, look=look(0.1), expr="happy" if u > 0.9 else "shock", pose="jump" if u > 0.9 else "idle",
         extra={"jump": 60 * abs(math.sin(lt * 8)) if u > 0.9 else 0, "no_shadow": 1})
    scale_prop(ctx, 540, FLOOR + 30, 1.9, "%d KG" % kg, t, "#7CE35B" if u > 0.9 else "#57e3ff")
    screen(ctx)
    montage_cal(ctx, lt, 29)
    if u > 0.9:
        sticker(ctx, "-12 KG", 260, 620, lt - d * 0.75, "#7CE35B", size=120, rot=-0.08)


def s_party_day(ctx, lt, d, t):
    party(ctx, t)
    cam(ctx, lt, d, 540, 1050, 1.0)
    luna(ctx, 540, FLOOR + 120, 1.0, t, expr="smile", pose="walk", look_at=(0, 0))
    screen(ctx)
    calendar(ctx, 830, 470, 0.6, 30, lt, color="#ff4f86")


def s_enter(ctx, lt, d, t):
    party(ctx, t)
    speed_lines(ctx, t, W / 2, 900, 40, 0.22)
    cam(ctx, lt, d, 540, 1050, 1.25, 1.05, kick=0.12)
    tito(ctx, 540, FLOOR + 100, 1.05, t * 0.6, look=look(0.0, "party"), expr="proud", pose="walk")
    sparkles(ctx, t, [(220, 700), (860, 640), (180, 1150), (900, 1180), (540, 360), (380, 520), (720, 480)], 50,
             "#fff6c8")


def s_buttons(ctx, lt, d, t):
    party_blur(ctx)
    cam(ctx, lt, d, 540, FLOOR - 250, 2.4)
    b = max(0.0, 0.7 - lt * 2.5)  # buttons close as the belly goes
    tito(ctx, 540, FLOOR, 1.0, t, look=look(b, "party"), expr="proud")
    screen(ctx)
    if lt > 0.3:
        sticker(ctx, "¡CERRÓ!", 540, 1180, lt - 0.3, "#7CE35B", size=150, rot=-0.06)
        sparkles(ctx, t, [(380, 1000), (700, 1100), (540, 1300)], 50)


def s_luna_sees(ctx, lt, d, t):
    party_blur(ctx)
    cam(ctx, lt, d, 540, FLOOR - 720 * 1.2 + 60, 2.0)
    turn = clamp(lt / 0.5)
    luna(ctx, 540, FLOOR, 1.2, t, expr="shock" if turn < 1 else "smile", pose="idle", look_at=(-1 + turn, 0))


def s_wink(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.3)
    hearts_rain(ctx, t, 20, 9)
    cam(ctx, lt, d, 540, FLOOR - 720 * 1.2 + 80, 2.1)
    luna(ctx, 540, FLOOR, 1.2, t, expr="wink" if lt > 0.15 else "smile", pose="hair", look_at=(0, 0))
    screen(ctx)
    if lt > 0.15:
        k = back((lt - 0.15) / 0.3)
        heart(ctx, 820, 640, 90 * k)
        fs(ctx, "#ff4f86", 9)
        sparkles(ctx, t, [(300, 700), (760, 760), (420, 560)], 40)


def s_spit(ctx, lt, d, t):
    party(ctx, t)
    shake(ctx, lt - 0.1, 16, 0.3)
    cam(ctx, lt, d, 540, FLOOR - 640, 1.6)
    bruno(ctx, 540, FLOOR + 60, 1.0, t, expr="spit" if lt > 0.1 else "smug", pose="drink", extra={"shake": True})
    if lt > 0.1:
        import random
        rnd = random.Random(4)
        for i in range(36):
            u = clamp((lt - 0.1) / 0.6)
            a = rnd.uniform(-0.6, 0.6) - 0.15
            sp = rnd.uniform(500, 1100)
            x = 560 + math.cos(a) * sp * u * 0.9
            y = FLOOR + 60 - 690 + 84 + math.sin(a) * sp * u * 0.6 + 600 * u * u
            circle(ctx, x, y, rnd.uniform(8, 20) * (1 - u * 0.5))
            fs(ctx, "#c98a5a", 3, alpha=1 - u * 0.6)


def s_still(ctx, lt, d, t, which):
    src(ctx, "#3a3458")
    ctx.paint()
    dy, z = {"uniceja": (-70, 3.2), "granos": (-10, 2.2), "ojeras": (10, 3.4)}[which]
    face_cam(ctx, lt, d, z, dy=dy, kick=0.1)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(0.0, "party"), expr="meh")
    screen(ctx)
    k = back(lt / 0.2)
    ctx.save()
    ctx.translate(540, 900)
    ctx.scale(k, k)
    ellipse(ctx, 0, 0, 420, 250 if which != "granos" else 420)
    src(ctx, "#e5403a")
    ctx.set_line_width(16)
    ctx.stroke()
    ctx.restore()


def s_still_unibrow(ctx, lt, d, t):
    s_still(ctx, lt, d, t, "uniceja")


def s_still_pimples(ctx, lt, d, t):
    s_still(ctx, lt, d, t, "granos")


def s_still_bags(ctx, lt, d, t):
    s_still(ctx, lt, d, t, "ojeras")


OPTIONS = [("UNICEJA", "#c9a6ff", -70, 3.0), ("GRANOS", "#ff9a8a", -40, 1.8), ("OJERAS", "#8fd3ff", 0, 3.0)]


def option_panel(ctx, i, x, y, w, h, t, lt, lit):
    name, col, dy, z = OPTIONS[i]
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
    tito(ctx, 0, 0, 1.0, t, look=look(0.0, "party"), expr="meh")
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
    lit = int(lt * 3) % 3
    for i in range(3):
        option_panel(ctx, i, 90, 300 + i * 340, 900, 300, t, lt, lit == i)
    comment_icon(ctx, 860, 1720, 0.9, lt)
    tito(ctx, 200, 1920, 0.5, t, look=look(0.0, "party"), expr="grin", pose="point")


# ---------------------------------------------------------------- day-2 shots

def clock_sticker(ctx, x, y, text, lt, color="#57c7ff"):
    sticker(ctx, text, x, y, lt, color, size=90, rot=0.06)


def s_day2(ctx, lt, d, t):
    burst(ctx, t, "#ffd6e6", "#ffb8d2", spin=0.3)
    hearts_rain(ctx, t, 10, 5)
    cam(ctx, lt, d, 540, 1000, 1.0)
    luna(ctx, 780, FLOOR + 140, 1.0, t, expr="smile", pose="wave", look_at=(-0.5, 0))
    k = spring(lt / 0.7)
    invitation(ctx, 330, 1050 - 300 * (1 - k), 0.95 * (0.5 + 0.5 * k), -0.1 + 0.3 * (1 - k))
    screen(ctx)
    calendar(ctx, 300, 560, 0.62, 2, lt)
    sticker(ctx, "FALTAN 8 DÍAS", 700, 470, lt - 0.25, "#ff4f86", fg="#ffffff", size=78, rot=0.05)


def s_one_day(ctx, lt, d, t):
    burst(ctx, t, "#ff8a7a", "#ff6a5a", spin=0.4)
    face_cam(ctx, lt, d, 1.55, dy=250)
    tito(ctx, 540, FLOOR, 1.0, t, look=look(1.0), expr="determined", pose="fist")
    screen(ctx)
    sticker(ctx, "1 SOLO DÍA", 540, 1180, lt, "#ffd23f", size=120, rot=-0.05)


def s_midnight_tease(ctx, lt, d, t):
    src(ctx, "#140c2a")
    ctx.paint()
    speed_lines(ctx, t, W / 2, 900, 30, 0.12, "#c9a6ff")
    from episodes.ep1 import clock
    clock(ctx, 540, 560, 170, 0.0 if lt < 0.4 else 12.0, speed=0)
    cam(ctx, lt, d, 540, 1200, 1.0, 1.1, kick=0)
    fn = lambda: tito(ctx, 540, FLOOR + 150, 0.95, t, look=look(0.0), expr="grin", pose="flex", extra={"no_shadow": 1})
    for a in range(12):  # purple glow around the mystery shape
        ctx.save()
        ctx.translate(14 * math.cos(a * math.pi / 6), 14 * math.sin(a * math.pi / 6))
        silhouette(ctx, fn, (0.79, 0.65, 1.0), 0.35)
        ctx.restore()
    silhouette(ctx, fn)
    sparkles(ctx, t, [(300, 1000), (780, 950), (540, 800)], 40, "#fff6c8")
    for i, (x, y) in enumerate(((220, 980), (860, 1060))):
        k = back((lt - 0.2 - i * 0.15) / 0.3)
        if k > 0:
            draw_text(ctx, "?", x, y + 12 * math.sin(t * 4 + i), 220, "#ffd23f", 14, scale=k, rot=0.2 * (i - 0.5))
    screen(ctx)
    sticker(ctx, "12:00 AM", 540, 830, lt - 0.1, "#c9a6ff", size=90, rot=-0.04)


def s_train(ctx, lt, d, t):
    gym(ctx, t)
    speed_lines(ctx, t, W / 2, 1000, 26, 0.18, "#ff8a3d")
    cam(ctx, lt, d, 540, 1100, 1.15, 1.0, kick=0.1)
    tito(ctx, 540, FLOOR + 60, 1.0, t, look=look(1.0), expr="determined", pose="fist",
         extra={"effort": 0.5, "jump": 30 * spring(lt / 0.5)})
    # fire behind him
    for i in range(9):
        x = 200 + i * 85
        h = 200 + 90 * math.sin(t * 9 + i * 1.7)
        ctx.move_to(x - 50, FLOOR + 60)
        ctx.curve_to(x - 50, FLOOR - h * 0.5, x, FLOOR - h * 0.6, x, FLOOR - h)
        ctx.curve_to(x, FLOOR - h * 0.6, x + 50, FLOOR - h * 0.5, x + 50, FLOOR + 60)
        src(ctx, "#ff8a3d", 0.35)
        ctx.fill()


def s_squats100(ctx, lt, d, t):
    gym(ctx, t)
    cam(ctx, lt, d, 540, 1100, 1.05)
    u = abs(math.sin(lt * 9))
    tito(ctx, 470, FLOOR + 60, 0.95, t, look=look(0.85), expr="determined", pose="hold",
         extra={"squash": 0.8 * u, "effort": 0.7, "sweaty": 1})
    sweat(ctx, 470, FLOOR - 450, t, 4, 180, 1.0)
    screen(ctx)
    clock_sticker(ctx, 820, 520, "9:00", lt)
    draw_text(ctx, "x%d" % min(100, 1 + int(lt / d * 120)), 260, 640, 150, "#ffd23f", 14, shadow=10, rot=-0.08)


def s_jumps(ctx, lt, d, t):
    burst(ctx, t, "#b9f6a0", "#8fe57a", spin=0.6)
    cam(ctx, lt, d, 540, 1100, 1.05)
    u = abs(math.sin(lt * 10))
    tito(ctx, 540, FLOOR + 40, 1.0, t, look=look(0.65), expr="grin", pose="jump" if u > 0.5 else "idle",
         extra={"jump": 150 * u, "effort": 0.6, "sweaty": 1})
    sweat(ctx, 540, FLOOR - 560 - 150 * u, t, 5, 200, 1.1)
    screen(ctx)
    clock_sticker(ctx, 820, 520, "15:00", lt)
    draw_text(ctx, "x%d" % min(1000, 1 + int(lt / d * 1200)), 250, 640, 150, "#ffffff", 14, shadow=10, rot=-0.08)


def s_km10(ctx, lt, d, t):
    gym(ctx, t)
    cam(ctx, lt, d, 540, 1120, 1.12)
    treadmill(ctx, 600, FLOOR + 80, 1.0, t, 3.0)
    tito(ctx, 520, FLOOR + 10, 0.88, t * 1.8, look=look(0.45), expr="determined", pose="run",
         extra={"effort": 0.8, "sweaty": 1})
    sweat(ctx, 520, FLOOR - 470, t, 6, 220, 1.0)
    hstreaks(ctx, t, 0.25)
    screen(ctx)
    clock_sticker(ctx, 820, 520, "21:00", lt)
    draw_text(ctx, "%.1f KM" % min(10.0, lt / d * 12), 270, 640, 130, "#57c7ff", 14, shadow=10, rot=-0.08)


def s_slip(ctx, lt, d, t):
    gym(ctx, t)
    shake(ctx, lt - 0.45, 22, 0.35)
    cam(ctx, lt, d, 540, 1150, 1.0)
    # sweat puddle
    ellipse(ctx, 540, FLOOR + 90, 480, 70)
    fs(ctx, "#8fd8ff", 6, alpha=0.85)
    ellipse(ctx, 440, FLOOR + 70, 120, 14)
    src(ctx, "#ffffff", 0.6)
    ctx.fill()
    u = clamp((lt - 0.15) / 0.35)
    ctx.save()
    ctx.translate(460 + 260 * u, FLOOR + 90 - 200 * math.sin(u * math.pi))
    ctx.rotate(-u * 1.5)
    bruno(ctx, 0, 0, 0.85, t, expr="shock" if lt > 0.1 else "smug", pose="flex", extra={"no_shadow": 1})
    ctx.restore()
    if lt > 0.5:
        impact_star(ctx, 760, FLOOR + 40, 200, lt - 0.5, "#8fd8ff")
        for i in range(10):  # splash
            k = clamp((lt - 0.5) / 0.4)
            a = math.pi + i * math.pi / 9
            circle(ctx, 740 + math.cos(a) * 300 * k, FLOOR + 60 + math.sin(a) * 220 * k + 300 * k * k, 18 * (1 - k) + 4)
            src(ctx, "#8fd8ff", 1 - k)
            ctx.fill()


def s_midnight(ctx, lt, d, t):
    gym(ctx, t, lights=False)
    ctx.rectangle(0, 0, W, H)
    src(ctx, "#0a0620", 0.45)
    ctx.fill()
    from episodes.ep1 import clock
    cam(ctx, lt, d, 540, 1150, 1.1, 1.3, kick=0)
    b = max(0.0, 1.0 - lt / d * 1.1)
    shake(ctx, 0.0, 5 * (1 - b) + 2, 1)
    tito(ctx, 540, FLOOR + 40, 1.0, t, look=look(b), expr="shock", pose="idle", extra={"shirt_up": 1, "sweaty": 1})
    for i in range(8):  # puffs of steam as the belly melts
        k = (lt * 1.5 + i / 8) % 1
        circle(ctx, 540 + (i - 3.5) * 50 + 30 * math.sin(i), FLOOR - 250 - k * 400, 40 * (1 - k) + 10)
        src(ctx, "#ffffff", 0.6 * (1 - k))
        ctx.fill()
    screen(ctx)
    clock(ctx, 850, 470, 120, 12.0, speed=0)


def s_abs(ctx, lt, d, t):
    burst(ctx, t, "#ffe066", "#ffc23d", spin=0.7)
    speed_lines(ctx, t, W / 2, 1000, 44, 0.35)
    cam(ctx, lt, d, 540, FLOOR - 300, 1.9, 1.6, kick=0.12)
    tito(ctx, 540, FLOOR, 1.0, t, look=dict(look(0.0), abs=1.0), expr="grin", pose="flex",
         extra={"shirt_up": 1})
    sparkles(ctx, t, [(380, FLOOR - 300), (700, FLOOR - 250), (540, FLOOR - 180), (420, FLOOR - 160),
                      (660, FLOOR - 330)], 30)
    screen(ctx)
    sticker(ctx, "¡CUADRITOS!", 540, 330, lt - 0.15, "#7CE35B", size=110, rot=-0.06)
    confetti(ctx, lt, 50)


def s_shirt_down(ctx, lt, d, t):
    burst(ctx, t, "#9be7ff", "#6fd3f7", spin=0.5)
    cam(ctx, lt, d, 540, FLOOR - 330, 1.7, 1.9, kick=0.06)
    down = lt > 0.35
    show = clamp((lt - 0.55) / 0.35)
    tito(ctx, 540, FLOOR, 1.0, t, look=dict(look(0.0), abs=1.0), expr="proud" if not down else "grin",
         pose="hips" if down else "idle", extra={"shirt_up": not down, "abs_show": show})
    if lt > 0.55:
        sparkles(ctx, t, [(400, FLOOR - 300), (690, FLOOR - 250), (540, FLOOR - 200)], 30)
    screen(ctx)
    if lt > 0.6:
        sticker(ctx, "SE NOTAN IGUAL", 540, 330, lt - 0.6, "#ffd23f", size=96, rot=0.05)


def s_spit_gym(ctx, lt, d, t):
    gym_blur(ctx)
    shake(ctx, lt - 0.1, 16, 0.3)
    cam(ctx, lt, d, 540, FLOOR - 640, 1.6)
    bruno(ctx, 540, FLOOR + 60, 1.0, t, expr="spit" if lt > 0.1 else "smug", pose="drink", extra={"shake": True})
    if lt > 0.1:
        import random
        rnd = random.Random(4)
        for i in range(36):
            u = clamp((lt - 0.1) / 0.6)
            a = rnd.uniform(-0.6, 0.6) - 0.15
            sp = rnd.uniform(500, 1100)
            x = 560 + math.cos(a) * sp * u * 0.9
            y = FLOOR + 60 - 690 + 84 + math.sin(a) * sp * u * 0.6 + 600 * u * u
            circle(ctx, x, y, rnd.uniform(8, 20) * (1 - u * 0.5))
            fs(ctx, "#c98a5a", 3, alpha=1 - u * 0.6)


# ---------------------------------------------------------------- the story

def sfx(*ev):
    return list(ev)


SENTENCES = [
    dict(text="Ustedes votaron... y ganó la panza.", hl=["votaron", "panza"], shots=[
        dict(name="votos", draw=s_votes, w=1.2, sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "~riser", 0.25, 0.7),
                                                        (0.65, "ui_confirm_0", 0.6))),
        dict(name="panza", draw=s_belly_wins, trans="zoom", sfx=sfx((0, "~boing", 0.8, 0.8), (0, "punch_0", 0.5)))]),
    dict(text="Día dos. Faltan ocho días para la fiesta de Luna.", hl=["dos", "fiesta"], shots=[
        dict(name="dia2", draw=s_day2, trans="whip", sfx=sfx((0, "~whoosh", 0.4, 0.25), (0.1, "ui_drop_0", 0.5),
                                                             (0.4, "~sparkle", 0.4, 1.0)))]),
    dict(text="Tito tiene un solo día para quitarse la panza... y a medianoche, pasó algo increíble.",
         hl=["solo", "increíble"], shots=[
        dict(name="un_dia", draw=s_one_day, trans="zoom", sfx=sfx((0, "punch_0", 0.4), (0.05, "~ding", 0.3, 0.6))),
        dict(name="misterio", draw=s_midnight_tease, w=1.4, sfx=sfx((0, "ui_question_0", 0.5), (0.2, "~riser", 0.2, 1.2)))]),
    dict(text="Se subió a la caminadora... y la caminadora lo escupió.", hl=["caminadora", "escupió"], shots=[
        dict(name="caminadora", draw=s_treadmill, w=1.3, trans="whip",
             sfx=sfx((0, "~whoosh", 0.4, 0.25), *[(i * 0.16, "step_wood_%d" % (i % 5), 0.3) for i in range(12)])),
        dict(name="escupe", draw=s_spit_out, w=0.9, sfx=sfx((0, "~whoosh", 0.7, 0.35), (0.32, "bodyfall_0", 0.9),
                                                           (0.32, "metal_heavy_0", 0.5))),
        dict(name="mareado", draw=s_dizzy, w=0.8, sfx=sfx((0, "~tweet", 0.3, 1.0)))]),
    dict(text="Intentó levantar una pesa. La pesa ganó.", hl=["pesa", "ganó"], shots=[
        dict(name="levanta", draw=s_lift_try, w=1.2, sfx=sfx((0, "metal_1", 0.4), (0.2, "~strain", 0.35, 1.2))),
        dict(name="aplasta", draw=s_bar_wins, w=1.0, sfx=sfx((0.1, "metal_heavy_1", 0.9), (0.12, "bodyfall_1", 0.8),
                                                            (0.15, "~boing", 0.5, 0.6)))]),
    dict(text="Ahí apareció Bruno, el más mamado del gimnasio.", hl=["Bruno", "mamado"], shots=[
        dict(name="bruno", draw=s_bruno_in, w=1.2, flash=True, sfx=sfx((0, "~whoosh", 0.5, 0.3), (0, "~sparkle", 0.6, 1.0),
                                                                       (0.05, "punch_1", 0.5))),
        dict(name="bruno_pesa", draw=s_bruno_lift, trans="whip", sfx=sfx((0, "~whoosh", 0.4, 0.25), (0.2, "~ding", 0.4, 0.8)))]),
    dict(text="Se rió de Tito y le dijo: Luna nunca te va a mirar.", hl=["rió", "nunca"], shots=[
        dict(name="risa", draw=s_bruno_laugh, sfx=sfx((0, "ui_scratch_0", 0.4))),
        dict(name="bruno_dice", draw=s_bruno_says, trans="zoom", sfx=sfx((0, "~whoosh", 0.3, 0.2)))]),
    dict(text="Eso le dolió más que la pesa.", hl=["dolió"], shots=[
        dict(name="dolio", draw=s_hurt, sfx=sfx((0, "~fail", 0.45, 1.6), (0.35, "ui_glitch_0", 0.3)))]),
    dict(text="Así que Tito entrenó como nunca.", hl=["entrenó"], shots=[
        dict(name="entrena", draw=s_train, trans="zoom", sfx=sfx((0, "punch_1", 0.5), (0, "~whoosh", 0.4, 0.3)))]),
    dict(text="Cien sentadillas. Mil saltos. Diez kilómetros.", hl=["cien", "mil", "diez"], shots=[
        dict(name="sentadillas", draw=s_squats100, trans="drop", sfx=sfx((0, "ui_drop_1", 0.5), *[(0.1 + i * 0.11, "~pop", 0.22, 0.08) for i in range(9)])),
        dict(name="saltos", draw=s_jumps, trans="drop", sfx=sfx((0, "ui_drop_2", 0.5), *[(i * 0.1, "step_wood_%d" % (i % 5), 0.3) for i in range(9)])),
        dict(name="km", draw=s_km10, trans="drop", sfx=sfx((0, "ui_drop_3", 0.5), *[(i * 0.09, "step_wood_%d" % (i % 5), 0.25) for i in range(10)]))]),
    dict(text="Sudó tanto que Bruno se resbaló.", hl=["sudó", "resbaló"], shots=[
        dict(name="resbala", draw=s_slip, sfx=sfx((0.15, "~whoosh", 0.5, 0.3), (0.5, "bodyfall_2", 0.9), (0.5, "~spray", 0.4, 0.5)))]),
    dict(text="Y a medianoche... la panza desapareció.", hl=["medianoche", "desapareció"], gap=0.25, shots=[
        dict(name="medianoche", draw=s_midnight, sfx=sfx((0, "~ding", 0.6, 1.2), (0.6, "~ding", 0.5, 1.2), (0.3, "~riser", 0.35, 1.2)))]),
    dict(text="¡Y le salieron cuadritos!", hl=["cuadritos"], shots=[
        dict(name="cuadritos", draw=s_abs, flash=True, sfx=sfx((0, "~sparkle", 0.7, 1.4), (0.1, "ui_confirm_1", 0.5)))]),
    dict(text="Se bajó la polera... y los cuadritos se le notaban igual.", hl=["polera", "igual"], shots=[
        dict(name="polera", draw=s_shirt_down, sfx=sfx((0.3, "cloth_0", 0.6), (0.6, "~sparkle", 0.5, 1.0),
                                                       (0.65, "~ding", 0.4, 0.8)))]),
    dict(text="Bruno escupió su batido.", hl=["escupió"], shots=[
        dict(name="batido", draw=s_spit_gym, sfx=sfx((0.08, "~spray", 0.6, 0.6), (0.05, "ui_scratch_1", 0.5)))]),
    dict(text="Pero todavía le quedan la uniceja, los granos y las ojeras.", hl=["uniceja", "granos", "ojeras"], shots=[
        dict(name="falta1", draw=s_still_unibrow, w=1.6, sfx=sfx((0, "ui_error_0", 0.35))),
        dict(name="falta2", draw=s_still_pimples, w=0.8, sfx=sfx((0, "ui_error_1", 0.35))),
        dict(name="falta3", draw=s_still_bags, w=0.9, sfx=sfx((0, "ui_error_2", 0.35)))]),
    dict(text="¿Qué le cambiamos mañana? Comenta: A, B o C.", hl=["mañana", "comenta"], shots=[
        dict(name="voto", draw=s_vote, trans="zoom", sfx=sfx((0, "~whoosh", 0.4, 0.3), (0.05, "ui_pop_1", 0.5),
                                                           (0.15, "ui_pop_2", 0.5), (0.25, "ui_pop_3", 0.5)))]),
]


def hud_at(t, shots):
    """DÍA 2. GLOW UP 10 -> 25 % when the abs show up."""
    start = {s["name"]: s["start"] for s in shots}
    glow, g_from, g_t = 10, None, 0.0
    if t >= start["cuadritos"]:
        glow, g_from, g_t = 25, 10, (t - start["cuadritos"]) / 1.0
    return dict(ep=2, glow=glow, love=5, glow_from=g_from, glow_t=g_t, label="DÍA")


def music_sections(shots):
    st = {s["name"]: s["start"] for s in shots}
    return [(0, "hype"), (st["dolio"], "sad"), (st["entrena"], "build"), (st["medianoche"], "stop"),
            (st["cuadritos"], "drop"), (st["falta1"], "calm"), (st["voto"], "hype")]
