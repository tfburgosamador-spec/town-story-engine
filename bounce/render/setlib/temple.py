"""temple: the courtyard of the Temple of Powers (saved set; metadata in temple.json). Day by default; night works.

A big stone courtyard around the origin with a gold-and-green power circle in its middle (the "middle of the
courtyard"), the Power Crystal floating over an altar just behind the actors (0, -11), rows of columns and fire
braziers down both sides, and the great temple behind (-y): steps, eight columns, a gold pediment, a glowing
doorway and "TEMPLE OF POWERS" over it. Every temple object is named temple* so a "wreck" fx with
"prefixes": ["temple"] and "region": [-45, -60, 45, -18] blows the whole building away (the crystal too).
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane


def build(rng, lk):
    night = lk.get("name") == "night" or lk.get("night")
    grass = _noise_mat("tp_grass", "#4f8a3a", "#5f9c45", scale=18.0, rough=0.9, bump=0.2)
    plane("tp_grass", -900, -900, 900, 900, 0.0, grass)
    stone = _noise_mat("tp_stone", "#b5a685", "#c6b999", scale=24.0, rough=0.8, bump=0.25, detail=5)
    stone_d = mat("tp_stone_d", "#a99a7c", 0.8)
    marble = _noise_mat("tp_marble", "#efe8da", "#fbf7ef", scale=8.0, rough=0.5, bump=0.1)
    gold = mat("tp_gold", "#d9a83a", 0.3, spec=0.8)
    jade = mat("tp_jade", "#1f8a4c", 0.4)
    dark = mat("tp_dark", "#5b4a36", 0.8)
    roof = mat("tp_roof", "#8c2f23", 0.6)
    door_glow = emit_mat("tp_door", "#ffd27a", 3.0)
    flame = emit_mat("tp_flame", "#ff9a2a", 7.0)
    flame_c = emit_mat("tp_flame_core", "#fff27a", 9.0)
    crystal = emit_mat("tp_crystal", "#6ff7ff", 4.0)

    # courtyard floor + the power circle in the middle
    G = Batch("court")
    G.box((0, -6.0, 0.05), (64.0, 56.0, 0.1), stone)
    for k in range(-8, 9):                                   # tile seams
        G.box((k * 4.0, -6.0, 0.105), (0.12, 56.0, 0.01), stone_d)
    for k in range(-7, 7):
        G.box((0, -6.0 + k * 4.0, 0.105), (64.0, 0.12, 0.01), stone_d)
    G.build(shadows=False)
    C = Batch("circle")
    C.cone((0, 0, 0.11), 9.0, 9.0, 0.03, gold, sides=48)
    C.cone((0, 0, 0.12), 8.3, 8.3, 0.03, jade, sides=48)
    C.cone((0, 0, 0.13), 6.0, 6.0, 0.03, gold, sides=48)
    C.cone((0, 0, 0.14), 5.4, 5.4, 0.03, stone, sides=48)
    for k in range(8):                                       # star points
        a = math.pi / 4 * k
        C.box((math.cos(a) * 7.15, math.sin(a) * 7.15, 0.16), (1.6, 0.5, 0.03), gold, yaw=math.degrees(a))
    C.build(shadows=False)

    # side colonnades and fire braziers
    B = Batch("temple_side")
    for sx in (-1, 1):
        for y in (-26.0, -18.0, -10.0, -2.0, 6.0):
            x = sx * 30.0
            B.box((x, y, 0.5), (3.2, 3.2, 1.0), stone_d)
            B.cone((x, y, 1.0), 1.15, 1.0, 13.0, marble, sides=12)
            B.box((x, y, 14.4), (3.0, 3.0, 0.8), gold)
        B.box((sx * 30.0, -10.0, 15.4), (3.4, 36.0, 1.2), marble)
        B.box((sx * 36.0, -10.0, 4.0), (1.5, 48.0, 8.0), stone)  # outer wall
    for (x, y) in ((-12.0, -16.0), (12.0, -16.0), (-22.0, 2.0), (22.0, 2.0), (-22.0, -14.0), (22.0, -14.0)):
        B.cone((x, y, 0.0), 0.9, 0.6, 3.2, dark, sides=8)
        B.cone((x, y, 3.2), 0.7, 1.6, 0.9, gold, sides=10)
        B.cone((x, y, 4.0), 1.15, 0.2, 2.6, flame, sides=7)
        B.cone((x, y, 4.0), 0.65, 0.1, 1.7, flame_c, sides=6)
    B.build()

    # the Power Crystal on its altar (just behind the actors)
    A = Batch("temple_altar")
    A.box((0, -11.0, 0.7), (6.0, 4.0, 1.4), marble)
    A.box((0, -11.0, 1.55), (6.4, 4.4, 0.3), gold)
    A.cone((0, -11.0, 1.7), 1.3, 0.9, 1.8, jade, sides=8)
    A.build()
    X = Batch("temple_crystal")
    X.cone((0, -11.0, 5.4), 1.25, 0.0, 2.4, crystal, sides=6)
    X.cone((0, -11.0, 5.4), 1.25, 0.0, -2.0, crystal, sides=6)
    X.build(shadows=False)

    # the great temple behind
    Y0 = -24.0
    T = Batch("temple")
    for k, (w, d) in enumerate(((70.0, 30.0), (64.0, 27.0), (58.0, 24.0))):     # three wide steps
        T.box((0, Y0 - 12.0 - k * 1.5 + 1.5, 0.6 + k * 1.2), (w, d, 1.2), stone_d if k % 2 else marble)
    base = 3.6
    T.box((0, Y0 - 16.0, base + 9.0), (50.0, 18.0, 18.0), stone)                   # hall behind the columns
    for k in range(8):
        x = -24.5 + k * 7.0
        T.box((x, Y0 - 5.0, base + 0.5), (3.6, 3.6, 1.0), gold)
        T.cone((x, Y0 - 5.0, base + 1.0), 1.4, 1.2, 16.0, marble, sides=14)
        T.box((x, Y0 - 5.0, base + 17.4), (3.4, 3.4, 0.8), gold)
    T.box((0, Y0 - 9.0, base + 18.4), (56.0, 12.0, 1.4), marble)                   # entablature
    T.box((0, Y0 - 3.05, base + 18.4), (56.0, 0.3, 1.0), gold)
    T.box((0, Y0 - 7.0, base + 0.0 + 5.5), (8.0, 0.4, 11.0), door_glow)            # glowing doorway
    T.box((0, Y0 - 6.8, base + 11.4), (9.4, 0.6, 1.0), gold)
    for k in range(9):                                                               # stepped pediment (gold rim)
        w = 56.0 - k * 6.2
        T.box((0, Y0 - 9.0, base + 19.6 + k * 1.15), (w, 11.0, 1.2), roof if k else marble)
        T.box((0, Y0 - 3.4, base + 19.6 + k * 1.15), (w, 0.3, 0.3), gold)
    T.box((0, Y0 - 3.2, base + 22.3), (4.0, 0.3, 4.0), jade)                         # emblem
    T.build()
    K.text("TEMPLE OF POWERS", (0, Y0 - 2.7, base + 18.4), 1.3, "#5b3a12")

    # backdrop: hills and pines so no shot sees void
    H = Batch("tp_hills")
    hill = mat("tp_hill", "#3f7a3a", 0.9)
    for (x, y, w, h) in ((-120, -140, 160, 40), (60, -160, 200, 55), (-200, -60, 60, 30), (200, -40, 70, 34),
                         (-160, 90, 90, 26), (170, 110, 100, 30)):
        H.cone((x, y, 0), w * 0.5, w * 0.2, h, hill, sides=9, rot=rng.uniform(0, 1))
    H.build(shadows=False)
    TR = Batch("tp_trees")
    leaf, leaf2 = mat("tree_leaf", "#3fa548", 0.8), mat("tree_leaf2", "#5cc24a", 0.8)
    trunk = mat("tree_trunk", "#7a4a2c", 0.9)
    for i in range(60):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(46, 120)
        x, y = math.cos(a) * r, math.sin(a) * r
        if y > 0 and abs(x) < 30 + 0.3 * y:
            continue
        K._round_tree(TR, x, y, rng.uniform(1.6, 2.8), rng.choice((leaf, leaf2)), trunk, rng)
    TR.build()

    try:
        import bpy
        for (x, y) in ((-12.0, -16.0), (12.0, -16.0), (-22.0, 2.0), (22.0, 2.0), (-22.0, -14.0), (22.0, -14.0)):
            L = bpy.data.lights.new("tp_fire", "POINT")
            L.energy = 450.0 if night else 250.0
            L.color = (1.0, 0.62, 0.3)
            L.shadow_soft_size = 1.0
            ob = bpy.data.objects.new("tp_fire", L)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = (x, y, 6.5)
        L = bpy.data.lights.new("tp_crystal", "POINT")
        L.energy = 400.0 if night else 300.0
        L.color = (0.45, 0.95, 1.0)
        L.use_shadow = False
        ob = bpy.data.objects.new("temple_crystal_light", L)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (0, -11.0, 6.0)
        if night:                                            # moonlit front fill so faces read
            for (x, y, z, e) in ((-7.0, 12.0, 7.0, 600.0), (7.0, 12.0, 7.0, 600.0), (0.0, 4.0, 9.0, 300.0),
                               (0.0, -4.0, 7.0, 350.0)):
                L = bpy.data.lights.new("tp_fill", "POINT")
                L.energy = e
                L.color = (0.78, 0.84, 1.0)
                L.shadow_soft_size = 6.0
                L.use_shadow = False
                ob = bpy.data.objects.new("tp_fill", L)
                bpy.context.scene.collection.objects.link(ob)
                ob.location = (x, y, z)
    except Exception:
        pass
