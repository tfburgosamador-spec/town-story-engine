"""Channel profile pictures (1080x1080, safe for a circle crop) -> glowup2d/branding/

    python glowup2d/profile_pic.py
"""
import math
import os
import sys

import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from chars import fly, stink, tito  # noqa: E402
from gfx import INK, circle, draw_text, rgb, src  # noqa: E402

S = 1080
OUT = os.path.join(HERE, "branding")


def background(ctx, c1, c2, n=20):
    src(ctx, c2)
    ctx.paint()
    for i in range(n):
        a = i * 2 * math.pi / n
        b = a + math.pi / n
        ctx.move_to(S / 2, S / 2)
        ctx.line_to(S / 2 + 2000 * math.cos(a), S / 2 + 2000 * math.sin(a))
        ctx.line_to(S / 2 + 2000 * math.cos(b), S / 2 + 2000 * math.sin(b))
        ctx.close_path()
        src(ctx, c1)
        ctx.fill()
    g = cairo.RadialGradient(S / 2, S / 2, 200, S / 2, S / 2, 760)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    ctx.set_source(g)
    ctx.paint()


def face(ctx, cy, zoom, t=0.4):
    """Tito's ugly face, centred; head centre lands at (S/2, cy)."""
    ctx.save()
    ctx.translate(S / 2, cy)
    ctx.scale(zoom, zoom)
    ctx.translate(0, 520)
    tito(ctx, 0, 0, 1.0, t, expr="meh", look_at=(0.2, 0))
    ctx.restore()


def make(name, c1, c2, text=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    ctx = cairo.Context(surf)
    background(ctx, c1, c2)
    cy = 560 if not text else 500
    stink(ctx, S / 2, cy - 330, 0.9, 5, 520, 0.9)
    face(ctx, cy, 2.05 if not text else 1.85)
    for x, y, t in ((240, 300, 0.1), (850, 330, 0.5), (210, 690, 0.9), (880, 640, 1.3)):
        fly(ctx, x, y, 2.6, t, flip=1 if x > S / 2 else -1)
    if text:
        draw_text(ctx, text, S / 2, 900, 150, "#ffd23f", 16, shadow=12, rot=-0.04)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + ".png")
    surf.write_to_png(p)
    # circle preview (how it looks on the profile)
    prev = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    pc = cairo.Context(prev)
    src(pc, "#111111")
    pc.paint()
    circle(pc, S / 2, S / 2, S / 2)
    pc.clip()
    pc.set_source_surface(surf, 0, 0)
    pc.paint()
    prev.write_to_png(os.path.join(OUT, name + "_circulo.png"))
    return p


if __name__ == "__main__":
    print(make("perfil_amarillo", "#ffe066", "#ffc23d"))
    print(make("perfil_morado", "#8b6fe0", "#6a4fc8"))
    print(make("perfil_con_texto", "#ffe066", "#ffc23d", "GLOW UP"))
