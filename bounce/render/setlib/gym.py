"""gym: a bright weight room (saved set; metadata in gym.json). Built for Robert ep2.

Back wall (y -11): a long mirror in the middle with a "GYM" sign above it, dumbbell racks on screen-left of the
mirror, a squat rack with a loaded bar on screen-right. Left wall: two treadmills and a bench. Right wall: a hanging
punching bag and stacked plates. Black rubber floor with a green lifting platform in the middle of the stage.
Indoor: every wall and the ceiling are cutaways.
"""
import math

import proplib
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat


def _lib(name, x, y, z=0.0, yaw=0.0, scale=1.0):
    r = proplib.build(name)
    r.location = (x, y, z)
    r.rotation_euler = (0, 0, math.radians(yaw))
    r.scale = (scale, scale, scale)
    return r


def build(rng, lk):
    X0, X1, Y0, Y1, H = -17.0, 17.0, -11.0, 10.0, 11.0
    try:
        floor = _noise_mat("gy_floor", "#2a2d33", "#22252a", scale=30.0, rough=0.85, speck="#3a3f47", bump=0.04)
    except Exception:
        floor = mat("gy_floor", "#272a30", 0.85)
    plane("gy_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, floor)
    F = Batch("gy_platform")                                                 # lifting platform + lines
    F.box((0, 1.0, 0.03), (12.0, 7.0, 0.06), mat("gy_plat", "#1f6f43", 0.7))
    F.box((0, 1.0, 0.065), (4.0, 7.0, 0.01), mat("gy_wood", "#b07a43", 0.6))
    for x in (-6.05, 6.05):
        F.box((x, 1.0, 0.07), (0.12, 7.0, 0.02), mat("gy_line", "#facc15", 0.5))
    F.build()

    wall, low = mat("gy_wall", "#e5e7eb", 0.8), mat("gy_low", "#111827", 0.6)
    stripe = mat("gy_stripe", "#22c55e", 0.5)
    mirror = mat("gy_mirror", "#cfe3f1", 0.04, spec=1.0)
    frame = mat("gy_frame", "#9ca3af", 0.3)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.5), (size[0], size[1], 3.0), low)
        B.box((cx, cy, 3.15), (size[0] + 0.02, size[1] + 0.02, 0.3), stripe)
        B.box((cx, cy, 3.3 + (H - 3.3) / 2), (size[0], size[1], H - 3.3), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        B.box((0.0, Y0 + 0.3, 4.6), (13.0, 0.2, 6.6), frame)                        # the mirror
        B.box((0.0, Y0 + 0.42, 4.6), (12.6, 0.1, 6.2), mirror)
        for x in (-4.2, 4.2):                                                       # glare streaks
            B.box((x, Y0 + 0.48, 5.2), (0.35, 0.04, 4.4), emit_mat("gy_glare", "#ffffff", 0.6), )
        B.box((0.0, Y0 + 0.35, 9.2), (6.4, 0.2, 1.6), mat("gy_sign", "#111827", 0.5))   # "GYM" sign
        lit = emit_mat("gy_sign_lit", "#4ade80", 3.0)
        G = [(-2.2, 9.2, 0.25, 1.1), (-1.85, 9.7, 0.95, 0.22), (-1.85, 8.7, 0.95, 0.22), (-1.6, 9.0, 0.45, 0.2),
             (-1.45, 8.95, 0.2, 0.5)]                                               # G
        Y = [(-0.25, 9.45, 0.22, 0.6), (0.25, 9.45, 0.22, 0.6), (0.0, 8.95, 0.22, 0.6), (0.0, 9.25, 0.7, 0.2)]
        M = [(1.25, 9.2, 0.22, 1.1), (2.25, 9.2, 0.22, 1.1), (1.55, 9.45, 0.2, 0.55), (1.95, 9.45, 0.2, 0.55),
             (1.75, 9.2, 0.2, 0.3)]
        for (x, z, w, h) in G + Y + M:                                          # mirrored: the lens looks at -y
            B.box((-x, Y0 + 0.47, z), (w, 0.06, h), lit)
        for i, (x, c) in enumerate(((-14.5, "#ef4444"), (14.5, "#3b82f6"))):         # posters
            B.box((x, Y0 + 0.35, 6.5), (2.6, 0.1, 3.6), mat("gy_poster%d" % i, c, 0.6))
            B.box((x, Y0 + 0.42, 7.4), (1.8, 0.04, 0.5), mat("gy_ink", "#f8fafc", 0.5))
            B.box((x, Y0 + 0.42, 6.0), (1.2, 0.04, 1.2), mat("gy_ink", "#f8fafc", 0.5))

    def left(B):
        for i, y in enumerate((-5.0, 1.0)):                                         # treadmills
            B.box((X0 + 3.0, y, 0.5), (5.0, 2.2, 1.0), mat("gy_tm", "#1f2937", 0.5))
            B.box((X0 + 3.0, y, 1.02), (4.4, 1.7, 0.05), mat("gy_belt", "#0b0d10", 0.9))
            for sy in (-1, 1):
                B.box((X0 + 5.2, y + sy * 0.95, 2.6), (0.15, 0.15, 3.2), mat("gy_tm_arm", "#9ca3af", 0.3))
            B.box((X0 + 5.3, y, 4.2), (0.5, 2.0, 0.9), mat("gy_tm_panel", "#374151", 0.4))
            B.box((X0 + 5.05, y, 4.25), (0.04, 1.2, 0.5), emit_mat("gy_tm_screen", "#38bdf8", 2.0))

    def right(B):
        for j in range(4):                                                          # stacked plates
            B.box((X1 - 1.6, -6.0, 0.15 + j * 0.3), (2.0, 2.0, 0.28), mat("gy_plate", "#1f2329", 0.7))
        B.box((X1 - 1.6, -6.0, 0.15 + 4 * 0.3), (1.5, 1.5, 0.28), mat("gy_plate_r", "#dc2626", 0.6))

    wall_group("gy_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("gy_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("gy_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0 + 5.8, 0, 0), (1, 0, 0), left)
    wall_group("gy_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1 - 2.8, 0, 0), (-1, 0, 0), right)

    R = Batch("gy_racks")
    steel, black = mat("gy_steel", "#6b7280", 0.35), mat("gy_black", "#111827", 0.5)
    R.box((-10.5, -9.2, 1.2), (6.5, 1.6, 0.2), steel)                               # dumbbell rack (2 shelves)
    R.box((-10.5, -9.2, 2.6), (6.5, 1.6, 0.2), steel)
    for x in (-13.6, -7.4):
        R.box((x, -9.2, 1.4), (0.25, 1.6, 2.8), black)
    R.build()
    for shelf, z in ((0, 1.75), (1, 3.15)):
        for i in range(5):
            _lib("dumbbell", -12.9 + i * 1.6, -9.2, z, 90, 0.9 - 0.08 * shelf)
    Q = Batch("gy_squat")                                                           # squat rack, bar loaded
    for x in (7.5, 12.5):
        for y in (-9.6, -7.6):
            Q.box((x, y, 4.0), (0.35, 0.35, 8.0), mat("gy_rack", "#dc2626", 0.4))
    Q.box((10.0, -9.6, 8.0), (5.4, 0.35, 0.3), mat("gy_rack", "#dc2626", 0.4))
    Q.box((10.0, -7.6, 8.0), (5.4, 0.35, 0.3), mat("gy_rack", "#dc2626", 0.4))
    Q.build()
    _lib("barbell", 10.0, -8.6, 5.2, 0, 0.9)
    B2 = Batch("gy_bench")                                                          # flat bench, left side
    B2.box((-12.0, 6.0, 1.4), (1.4, 4.4, 0.45), mat("gy_pad", "#111827", 0.6))
    for y in (4.4, 7.6):
        B2.box((-12.0, y, 0.6), (0.2, 0.2, 1.2), steel)
    B2.build()
    P = Batch("gy_bag")                                                             # punching bag, right side
    P.box((13.0, 5.5, H - 0.5), (0.15, 0.15, 3.0), steel)
    P.build()
    bag = proplib.Kit("gy_punchbag")
    bag.cyl(1.0, 4.2, (0, 0, 0), "#991b1b", rough=0.55, sides=20)
    bag.cyl(1.03, 0.25, (0, 0, 1.6), "#111827", rough=0.5, sides=20)
    bag.cyl(1.03, 0.25, (0, 0, -1.6), "#111827", rough=0.5, sides=20)
    bag.root.location = (13.0, 5.5, 6.0)

    C = Batch("gy_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("gy_ceiling", "#d1d5db", 0.8))
    for x in (-8.0, 0.0, 8.0):
        C.box((x, -2.0, H - 0.15), (5.0, 1.2, 0.2), emit_mat("gy_panel", "#f8fbff", 2.2))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, -1.0, H - 0.4), (14.0, 9.0), 900.0, "#f6fbff", shadow=True, square=False)
    S.point((0, 5.0, 7.0), "#ffffff", 140.0, 1.0)
    S.point((-10.0, -6.0, 6.0), "#86efac", 60.0, 1.0)
