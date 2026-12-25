"""Characters for the "Robert's 32 days" series: Robert (day 0, the ugliest kid in town) and Bella.

    python bounce/tools/robert_cast.py

Robert starts from ben: greasy hair, short (scale), a big belly (avatar.json "girth", read by plan_story),
stained clothes (costume.robert_paint) and every face with a unibrow, pimples and a double chin.
Later episodes make robert_d<N> versions with less of everything. Safe to re-run.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import costume  # noqa: E402
import temple_cast as T  # noqa: E402

AV, S = T.AV, T.S

# name: (base, keep accessories, head colour, cape, aura, hair recolour), extra avatar.json keys
CAST = {
    "robert": (("ben", None, None, None, None, (0.24, 0.18, 0.10)), {"scale": 0.88, "girth": 1.0, "stink": True,
                                                                  "aura": {"color": "#8FCB3A", "strength": 1.4, "size": 1.18}}),
    "bella": (("lily", None, None, None, None, None), {}),
    # episode 2 (the gym): same Robert in gym clothes (belly set per beat with "girth"), Robert after 20 days
    # with a six-pack showing through a tight tee, and Tyler, the bully who wants Bella too
    "robert_gym": (("ben", None, None, None, None, (0.24, 0.18, 0.10)), {"scale": 0.88, "girth": 1.0, "stink": True}),
    "robert_fit": (("ben", None, None, None, None, (0.24, 0.18, 0.10)), {"scale": 0.95, "girth": 0.0, "stink": True}),
    "tyler": (("jax", None, None, None, None, None), {"scale": 1.1}),
}


def ugly(acne=1.0, brow=1.0, chin=1.0, seed=3):
    """Unibrow, pimples and a double chin, drawn over every expression."""
    im = T.blank()
    d = ImageDraw.Draw(im)
    if chin:
        sk = (150, 95, 65, int(255 * chin))
        d.arc([S // 2 - 320, 720, S // 2 + 320, 960], 25, 155, fill=sk, width=22)        # double chin folds
        d.arc([S // 2 - 250, 820, S // 2 + 250, 1010], 30, 150, fill=sk, width=18)
    if brow:
        b = (40, 28, 18, 255)
        pts = [(150, 300), (300, 225), (430, 240), (S // 2, 265), (S - 430, 240), (S - 300, 225), (S - 150, 300),
               (S - 160, 350), (S - 300, 300), (S - 430, 312), (S // 2, 335), (430, 312), (300, 300), (160, 350)]
        d.polygon(pts, fill=b)                                                            # one giant eyebrow
        for k in range(40):
            x = 180 + k * (S - 360) / 40
            d.line([(x, 300 + 8 * np.sin(k)), (x + 14, 262 + 10 * np.cos(k * 1.7))], fill=b, width=7)
    if acne:
        rng = np.random.default_rng(seed)
        zones = [(150, 60, S - 150, 230), (90, 560, 330, 760), (S - 330, 560, S - 90, 760), (S // 2 - 60, 560, S // 2 + 60, 620),
                 (S // 2 - 200, 800, S // 2 + 200, 900)]
        for x0, y0, x1, y1 in zones:
            for _ in range(int(7 * acne)):
                x, y, r = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(13, 24)
                d.ellipse([x - r - 8, y - r - 8, x + r + 8, y + r + 8], fill=(225, 120, 110, 150))
                d.ellipse([x - r, y - r, x + r, y + r], fill=(205, 60, 55, 255))
                d.ellipse([x - r * 0.4 - 3, y - r * 0.6, x + r * 0.2, y - r * 0.1], fill=(255, 240, 200, 255))
    return im


def blush():
    im = T.blank()
    d = ImageDraw.Draw(im)
    for cx in (250, S - 250):
        d.ellipse([cx - 110, 560, cx + 110, 660], fill=(255, 110, 140, 110))
    return im.filter(ImageFilter.GaussianBlur(6))


def main():
    for name, (spec, extra) in CAST.items():
        T.make_folder(name, *spec)
        p = os.path.join(AV, name, "avatar.json")
        a = json.load(open(p))
        a.update(extra)
        json.dump(a, open(p, "w"))
        if name in costume.COSTUMES:
            costume.paint_avatar(name)
    T.overlay_faces("robert", top=ugly())
    T.overlay_faces("robert_gym", top=ugly())
    T.overlay_faces("robert_fit", top=ugly(acne=0.5, chin=0))
    import bella_face
    bella_face.main()                                                              # her own detailed faces
    print("cast ready:", ", ".join(CAST))


if __name__ == "__main__":
    main()
