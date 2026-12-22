"""Drawing helpers for the 2D cartoon style: thick black outlines, flat colours, bold captions.

Everything draws with pycairo on a 1080x1920 canvas. Text is drawn with Pillow (so any .ttf works on every
computer) and pasted in as a picture.
"""
import math
import os
from functools import lru_cache

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_BIG = os.path.join(ROOT, "assets", "fonts", "Anton-Regular.ttf")
FONT_ROUND = os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf")
W, H = 1080, 1920
INK = "#17141c"
LW = 7  # main outline width


# ---------------------------------------------------------------- colour + easing

def rgb(c):
    if isinstance(c, tuple):
        return c
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def src(ctx, c, a=1.0):
    r, g, b = rgb(c)
    ctx.set_source_rgba(r, g, b, a)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def back(t, s=1.9):
    """Overshoots a little, then settles: the 'pop' feel."""
    t = clamp(t)
    t -= 1
    return t * t * ((s + 1) * t + s) + 1


def spring(t, freq=3.2, damp=5.0):
    """0 -> 1 with a wobbly bounce."""
    if t <= 0:
        return 0.0
    return 1 - math.exp(-damp * t) * math.cos(freq * 2 * math.pi * t)


def wob(t, f=1.0, a=1.0, ph=0.0):
    return a * math.sin((t * f + ph) * 2 * math.pi)


# ---------------------------------------------------------------- shapes

def fs(ctx, fill, lw=LW, stroke=INK, alpha=1.0):
    """Fill the current path, then outline it."""
    if fill is not None:
        src(ctx, fill, alpha)
        if lw:
            ctx.fill_preserve()
        else:
            ctx.fill()
            return
    if lw:
        src(ctx, stroke)
        ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    else:
        ctx.new_path()


def ellipse(ctx, cx, cy, rx, ry):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def circle(ctx, cx, cy, r):
    ctx.arc(cx, cy, r, 0, 2 * math.pi)


def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def poly(ctx, pts, close=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if close:
        ctx.close_path()


def smooth(ctx, pts, close=True):
    """Smooth closed (or open) curve through points (Catmull-Rom)."""
    n = len(pts)
    ctx.move_to(*pts[0])
    rng = range(n) if close else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if (close or i > 0) else pts[i]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (close or i + 2 < n) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
    if close:
        ctx.close_path()


def limb(ctx, pts, width, color, lw=LW):
    """A thick round-capped tube through points, with an outline."""
    for w, c in ((width + 2 * lw, INK), (width, color)):
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        src(ctx, c)
        ctx.set_line_width(w)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()


def line(ctx, pts, width, color=INK, alpha=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    src(ctx, color, alpha)
    ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()


def ik(shoulder, hand, l1, l2, bend=1):
    """Elbow position for a two-part arm reaching from shoulder to hand."""
    sx, sy = shoulder
    hx, hy = hand
    dx, dy = hx - sx, hy - sy
    d = max(1e-3, math.hypot(dx, dy))
    d2 = min(d, l1 + l2 - 1e-3)
    a = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    mx, my = sx + dx * a / d, sy + dy * a / d
    return (mx - bend * h * dy / d, my + bend * h * dx / d)


def heart(ctx, cx, cy, s):
    ctx.move_to(cx, cy + s * 0.9)
    ctx.curve_to(cx - s * 1.6, cy - s * 0.1, cx - s * 0.8, cy - s * 1.3, cx, cy - s * 0.45)
    ctx.curve_to(cx + s * 0.8, cy - s * 1.3, cx + s * 1.6, cy - s * 0.1, cx, cy + s * 0.9)
    ctx.close_path()


def star(ctx, cx, cy, r, k=0.28):
    """Four-point sparkle."""
    pts = []
    for i in range(8):
        a = i * math.pi / 4 - math.pi / 2
        rr = r if i % 2 == 0 else r * k
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    poly(ctx, pts)


def sparkles(ctx, t, pts, size=28, color="#ffffff", seed=0):
    """Twinkling four-point stars at the given points."""
    for i, (x, y) in enumerate(pts):
        k = 0.5 + 0.5 * math.sin(t * 7 + i * 1.7 + seed)
        if k < 0.15:
            continue
        star(ctx, x, y, size * (0.5 + 0.6 * k))
        src(ctx, color, 0.95)
        ctx.fill()


# ---------------------------------------------------------------- text (Pillow -> cairo)

@lru_cache(maxsize=512)
def text_surface(text, size, fill="#ffffff", stroke=INK, stroke_w=0, font=FONT_BIG, shadow=0):
    f = ImageFont.truetype(font, size)
    pad = stroke_w + shadow + 8
    l, t, r, b = f.getbbox(text, stroke_width=stroke_w)
    w, h = r - l + 2 * pad, b - t + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if shadow:
        d.text((pad - l + shadow, pad - t + shadow), text, font=f, fill=INK, stroke_width=stroke_w,
               stroke_fill=INK)
    d.text((pad - l, pad - t), text, font=f, fill=fill, stroke_width=stroke_w, stroke_fill=stroke)
    return pil_to_cairo(im)


def pil_to_cairo(im):
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    al = a[..., 3:4] / 255.0
    pm = np.concatenate([a[..., :3] * al, a[..., 3:4]], axis=2).astype(np.uint8)
    bgra = np.ascontiguousarray(pm[..., [2, 1, 0, 3]])
    h, w = bgra.shape[:2]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    stride = surf.get_stride()
    buf = np.ndarray((h, stride), np.uint8, buffer=surf.get_data())
    buf[:, :w * 4] = bgra.reshape(h, w * 4)
    surf.mark_dirty()
    return surf


def draw_text(ctx, text, x, y, size, fill="#ffffff", stroke_w=0, scale=1.0, rot=0.0, alpha=1.0,
              anchor="c", font=FONT_BIG, shadow=0, stroke=INK):
    s = text_surface(text, size, fill, stroke, stroke_w, font, shadow)
    w, h = s.get_width(), s.get_height()
    if abs(scale) < 0.02:
        return 0, 0
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(scale, scale)
    ox = {"c": -w / 2, "l": 0, "r": -w}[anchor]
    ctx.set_source_surface(s, ox, -h / 2)
    ctx.paint_with_alpha(alpha)
    ctx.restore()
    return w * scale, h * scale


def text_width(text, size, stroke_w=0, font=FONT_BIG):
    return text_surface(text, size, "#ffffff", INK, stroke_w, font, 0).get_width()


# ---------------------------------------------------------------- stickers, HUD, captions

def sticker(ctx, text, x, y, lt, color="#7CE35B", fg=INK, size=110, rot=-0.06, delay=0.0):
    """A tilted sign that pops in (like a label slapped on the screen)."""
    k = back((lt - delay) / 0.28)
    if k <= 0.02:  # a near-zero scale makes cairo fail ("out of memory")
        return
    tw = text_width(text, size)
    w, h = tw + 70, size * 1.35
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot + wob(lt, 0.6, 0.015))
    ctx.scale(k, k)
    rrect(ctx, -w / 2 + 10, -h / 2 + 12, w, h, 16)
    src(ctx, INK)
    ctx.fill()
    rrect(ctx, -w / 2, -h / 2, w, h, 16)
    fs(ctx, color, 8)
    draw_text(ctx, text, 0, 2, size, fg)
    ctx.restore()


def hud(ctx, ep, glow, love, t, glow_from=None, glow_t=0.0, label="EPISODIO", love_from=None, love_t=0.0):
    """Top boxes: EPISODIO (or DÍA) n, GLOW UP %, LUNA %."""
    if love_from is not None:
        love = love_from + (love - love_from) * ease_out(love_t)
    g = glow
    if glow_from is not None:
        g = glow_from + (glow - glow_from) * ease_out(glow_t)
    boxes = [(label, str(ep), 190, "#ffd23f"), ("GLOW UP", "%d%%" % round(g), 300, "#7CE35B"),
             ("LUNA", "%d%%" % round(love), 230, "#ff6f9c")]
    x = 40
    for label, val, w, col in boxes:
        y, h = 70, 150
        rrect(ctx, x, y, w, h, 18)
        src(ctx, INK, 0.88)
        ctx.fill()
        rrect(ctx, x, y, w, h, 18)
        src(ctx, "#3a3545")
        ctx.set_line_width(3)
        ctx.stroke()
        draw_text(ctx, label, x + w / 2, y + 34, 34, "#e9e6f0")
        if label == "LUNA" and val:
            heart(ctx, x + 50, y + 98, 20)
            fs(ctx, col, 3)
            draw_text(ctx, val, x + w / 2 + 22, y + 96, 70, col)
        else:
            draw_text(ctx, val, x + w / 2, y + 96, 74, col)
        if label == "GLOW UP":
            bw = w - 40
            rrect(ctx, x + 20, y + h - 14, bw, 8, 4)
            src(ctx, "#3a3545")
            ctx.fill()
            if g > 0:
                rrect(ctx, x + 20, y + h - 14, max(8, bw * g / 100), 8, 4)
                src(ctx, col)
                ctx.fill()
        x += w + 22


CAPTION_COLORS = ["#ffd23f", "#7CE35B", "#57c7ff", "#ff6f9c"]


def captions(ctx, chunks, t, y=1500):
    """chunks: [(start, end, [(word, highlight), ...])]. Big bold words that pop in; keywords are bigger and
    coloured (the colour rotates so it never gets boring)."""
    for ci, (st, en, words) in enumerate(chunks):
        if not (st <= t < en):
            continue
        lt = t - st
        k = back(lt / 0.14, 2.6)
        base = 150
        parts = []
        hl_n = sum(1 for c in chunks[:ci] for _, h in c[2] if h)
        for w, hl in words:
            size = int(base * 1.16) if hl else base
            col = CAPTION_COLORS[hl_n % len(CAPTION_COLORS)] if hl else "#ffffff"
            if hl:
                hl_n += 1
            parts.append((w, size, col, hl))
        widths = [text_width(w, sz, 14) for w, sz, _, _ in parts]
        gap = 24
        total = sum(widths) + gap * (len(parts) - 1)
        scale = min(1.0, 990 / total)
        tilt = (-0.035 if ci % 2 else 0.03) * (1 - clamp(lt / 0.2)) + (-0.012 if ci % 2 else 0.012)
        ctx.save()
        ctx.translate(W / 2, y)
        ctx.rotate(tilt)
        sk = scale * (0.6 + 0.4 * k)
        ctx.scale(sk, sk)
        x = -total / 2
        for (w, sz, col, hl), ww in zip(parts, widths):
            wy = -6 if hl else 0
            draw_text(ctx, w, x + ww / 2, wy, sz, col, 14, shadow=11)
            x += ww + gap
        ctx.restore()
        return


# ---------------------------------------------------------------- quality layer (shading, light, FX)

def shade(ctx, path_fn, color, dx=-0.12, dy=-0.10, size=(1, 1), alpha=0.28):
    """Cel shading: darken the part of a shape the light (top-left) does not reach.

    path_fn() must build the shape's path. The shadow is the shape minus a copy moved toward the light.
    size = rough (w, h) of the shape so the shift scales with it.
    """
    ctx.save()
    path_fn()
    ctx.clip()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.rectangle(-5000, -5000, 10000, 10000)
    ctx.save()
    ctx.translate(dx * size[0], dy * size[1])
    path_fn()
    ctx.restore()
    src(ctx, color, alpha)
    ctx.fill()
    ctx.restore()


def rim(ctx, path_fn, size=(1, 1), alpha=0.35, color="#ffffff"):
    """A thin light edge on the lit (top-left) side."""
    ctx.save()
    path_fn()
    ctx.clip()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.rectangle(-5000, -5000, 10000, 10000)
    ctx.save()
    ctx.translate(0.05 * size[0], 0.05 * size[1])
    path_fn()
    ctx.restore()
    src(ctx, color, alpha)
    ctx.fill()
    ctx.restore()


def ground_shadow(ctx, x, y, w, lift=0.0):
    """Soft oval shadow on the floor; it shrinks as the character jumps (lift in px)."""
    k = 1.0 / (1.0 + max(0.0, lift) / 260.0)
    g = cairo.RadialGradient(x, y, 0, x, y, w * k)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.32 * k)
    g.add_color_stop_rgba(0.7, 0, 0, 0, 0.18 * k)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, 0.22)
    ctx.translate(-x, -y)
    ctx.arc(x, y, w * k, 0, 2 * math.pi)
    ctx.set_source(g)
    ctx.fill()
    ctx.restore()


def vignette(ctx, strength=0.32, warm=0.04):
    g = cairo.RadialGradient(W / 2, H * 0.46, W * 0.35, W / 2, H * 0.5, H * 0.72)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.05, 0.02, 0.08, strength)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    if warm:
        ctx.rectangle(0, 0, W, H)
        ctx.set_source_rgba(1.0, 0.75, 0.45, warm)
        ctx.fill()


def speed_lines(ctx, t, cx=W / 2, cy=H / 2, n=40, alpha=0.55, color="#ffffff", inner=380, seed=3):
    """Manga-style radial speed lines (for impacts and big reveals)."""
    import random
    rnd = random.Random(seed + int(t * 24))
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = inner + rnd.uniform(0, 260)
        w = rnd.uniform(4, 16)
        ctx.move_to(cx + math.cos(a) * r0, cy + math.sin(a) * r0)
        ctx.line_to(cx + math.cos(a + 0.012) * 2200, cy + math.sin(a + 0.012) * 2200)
        ctx.line_to(cx + math.cos(a - 0.012) * 2200, cy + math.sin(a - 0.012) * 2200)
        ctx.close_path()
        src(ctx, color, alpha * rnd.uniform(0.5, 1))
        ctx.fill()
        _ = w


def hstreaks(ctx, t, alpha=0.5, n=18, color="#ffffff", direction=1, seed=5):
    """Horizontal motion streaks (whip transitions, running)."""
    import random
    rnd = random.Random(seed + int(t * 30))
    for i in range(n):
        y = rnd.uniform(0, H)
        ln = rnd.uniform(200, 700)
        x = rnd.uniform(-200, W)
        rrect(ctx, x, y, ln, rnd.uniform(4, 14), 6)
        src(ctx, color, alpha * rnd.uniform(0.4, 1))
        ctx.fill()


def impact_star(ctx, x, y, r, lt, color="#ffd23f", spikes=12):
    k = back(lt / 0.15, 2.5)
    if k <= 0 or lt > 0.45:
        return
    a = 1 - clamp((lt - 0.25) / 0.2)
    pts = []
    for i in range(spikes * 2):
        ang = i * math.pi / spikes + 0.2
        rr = r * k * (1 if i % 2 == 0 else 0.55)
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    poly(ctx, pts)
    src(ctx, color, a)
    ctx.fill_preserve()
    src(ctx, INK, a)
    ctx.set_line_width(7)
    ctx.stroke()


def sweat(ctx, x, y, t, n=4, spread=150, s=1.0):
    """Sweat drops flying off a head."""
    for i in range(n):
        u = (t * 1.6 + i / n) % 1
        side = -1 if i % 2 else 1
        dx = side * (spread * 0.5 + u * spread)
        dy = -40 - 120 * u + 260 * u * u
        a = 1 - u
        ctx.save()
        ctx.translate(x + dx * s, y + dy * s)
        ctx.rotate(side * 0.6)
        ctx.scale(s, s)
        ctx.move_to(0, -24)
        ctx.curve_to(16, 0, 14, 18, 0, 18)
        ctx.curve_to(-14, 18, -16, 0, 0, -24)
        src(ctx, "#8fd8ff", a)
        ctx.fill_preserve()
        src(ctx, INK, a)
        ctx.set_line_width(4)
        ctx.stroke()
        ctx.restore()


def dust(ctx, x, y, lt, n=9, spread=260, size=46):
    k = clamp(lt / 0.45)
    if k >= 1:
        return
    for i in range(n):
        a = math.pi + i * math.pi / (n - 1)
        circle(ctx, x + math.cos(a) * spread * k, y + math.sin(a) * 60 * k - 10, size * (1 - k) + 4)
        src(ctx, "#ffffff", 0.85 * (1 - k))
        ctx.fill()


_BLUR = {}


def blurred(key, draw_fn, radius=14, scale=0.5):
    """Draw a background once, blur it (depth of field) and keep it. Returns a cairo surface (full size)."""
    if key in _BLUR:
        return _BLUR[key]
    from PIL import ImageFilter
    w, h = int(W * scale), int(H * scale)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    c.scale(scale, scale)
    draw_fn(c)
    s.flush()
    a = np.ndarray((h, s.get_stride() // 4, 4), np.uint8, buffer=s.get_data())[:, :w, :]
    im = Image.fromarray(a[..., [2, 1, 0, 3]].copy(), "RGBA").filter(ImageFilter.GaussianBlur(radius * scale))
    im = im.resize((W, H), Image.BILINEAR)
    _BLUR[key] = pil_to_cairo(im)
    return _BLUR[key]


def paint_blurred(ctx, key, draw_fn, radius=14, dim=0.0):
    ctx.save()
    ctx.set_source_surface(blurred(key, draw_fn, radius), 0, 0)
    ctx.paint()
    if dim:
        ctx.rectangle(0, 0, W, H)
        ctx.set_source_rgba(0, 0, 0, dim)
        ctx.fill()
    ctx.restore()


BASE = [cairo.Matrix()]


def screen(ctx):
    """Go back to screen coordinates (keeps the frame's own scale, punch and transition moves)."""
    ctx.set_matrix(BASE[0])
