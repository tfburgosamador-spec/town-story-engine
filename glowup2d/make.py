"""Make a GLOW UP episode (2D cartoon, vertical 1080x1920).

    python glowup2d/make.py ep1              full video  -> glowup2d/out/ep1/ep1.mp4
    python glowup2d/make.py ep1 --preview    half size, fast, plus a contact sheet to look at
    python glowup2d/make.py ep1 --sheet      only the contact sheet (one picture per shot)

The story lives in glowup2d/episodes/<name>.py: a list of sentences, each with its shots.
Voice: Kokoro (free, offline, Spanish voice em_alex by default).
"""
import argparse
import hashlib
import importlib
import json
import math
import os
import re
import subprocess
import sys

import cairo
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import gfx  # noqa: E402

SR = 48000
FPS = 30


# ---------------------------------------------------------------- voice

def kokoro_tts(text, voice, speed):
    import soundfile  # noqa: F401
    from kokoro_onnx import Kokoro
    d = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")
    if not hasattr(kokoro_tts, "k"):
        kokoro_tts.k = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
    s, sr = kokoro_tts.k.create(text, voice=voice, speed=speed, lang="es")
    return np.asarray(s, np.float32), sr


def resample(x, sr, to=SR):
    if sr == to:
        return x.astype(np.float32)
    n = int(round(len(x) * to / sr))
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def trim(x, thr=0.012, pad=0.03):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(pad * SR))
    b = min(len(x), idx[-1] + int(pad * SR))
    return x[a:b]


def make_voice(sentences, out_dir, voice, speed, gap):
    import soundfile as sf
    vdir = os.path.join(out_dir, "vo")
    os.makedirs(vdir, exist_ok=True)
    parts, timing, t = [], [], 0.25
    parts.append(np.zeros(int(0.25 * SR), np.float32))
    for i, s in enumerate(sentences):
        text = s["say"] if "say" in s else s["text"]
        key = hashlib.md5(("%s|%s|%s" % (text, voice, speed)).encode()).hexdigest()[:10]
        path = os.path.join(vdir, "%02d_%s.wav" % (i, key))
        if not os.path.exists(path):
            x, sr = kokoro_tts(text, voice, speed)
            sf.write(path, resample(x, sr), SR)
        x, _ = sf.read(path, dtype="float32")
        x = trim(x)
        d = len(x) / SR
        timing.append((t, t + d))
        parts.append(x)
        g = s.get("gap", gap)
        parts.append(np.zeros(int(g * SR), np.float32))
        t += d + g
    vo = np.concatenate(parts)
    return vo, timing


# ---------------------------------------------------------------- words + captions

def clean_word(w):
    return re.sub(r"[^\wÁÉÍÓÚÜÑáéíóúüñ%]", "", w).upper()


def word_times(text, st, en):
    words = [w for w in text.split() if clean_word(w)]
    weights = [len(clean_word(w)) + 2.5 for w in words]
    tot = sum(weights)
    out, t = [], st
    for w, k in zip(words, weights):
        d = (en - st) * k / tot
        out.append((clean_word(w), t, t + d))
        t += d
    return out


def caption_chunks(sentences, timing):
    chunks = []
    for s, (st, en) in zip(sentences, timing):
        hl = set(clean_word(w) for w in s.get("hl", []))
        words = word_times(s["text"], st, en)
        i = 0
        while i < len(words):
            group = [words[i]]
            # pair a short word with the next one ("EL MÁS", "DE JABÓN")
            if len(words[i][0]) <= 3 and i + 1 < len(words) and len(words[i + 1][0]) <= 8:
                group.append(words[i + 1])
            i += len(group)
            chunks.append([group[0][1], group[-1][2], [(w, w in hl) for w, _, _ in group]])
    for a, b in zip(chunks, chunks[1:]):  # no gaps: hold each until the next
        a[1] = b[0]
    if chunks:
        chunks[-1][1] += 0.6
    return chunks


# ---------------------------------------------------------------- shots

def build_shots(sentences, timing, total):
    shots = []
    for i, s in enumerate(sentences):
        st = timing[i][0] if i else 0.0
        en = timing[i + 1][0] if i + 1 < len(sentences) else total
        ws = [sh.get("w", 1.0) for sh in s["shots"]]
        tw = sum(ws)
        t = st
        for sh, w in zip(s["shots"], ws):
            d = (en - st) * w / tw
            shots.append(dict(sh, start=t, end=t + d, sentence=i))
            t += d
    return shots


# ---------------------------------------------------------------- audio

def load_sfx(name):
    import soundfile as sf
    p = os.path.join(ROOT, "assets", "sfx", name if name.endswith(".wav") else name + ".wav")
    x, sr = sf.read(p, dtype="float32")
    if x.ndim > 1:
        x = x.mean(axis=1)
    return resample(x, sr)


def synth(kind, dur=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    rnd = np.random.default_rng(1)
    if kind == "buzz":
        f = 190 + 25 * np.sin(t * 2 * np.pi * 5) + 10 * np.sin(t * 2 * np.pi * 13)
        ph = np.cumsum(f) / SR
        x = 2 * (ph % 1) - 1
        x = np.convolve(x, np.ones(6) / 6, "same")
        env = 0.55 + 0.45 * np.sin(t * 2 * np.pi * 1.7)
        return (x * env * 0.35).astype(np.float32)
    if kind == "water":
        x = rnd.standard_normal(n)
        x = np.convolve(x, np.ones(12) / 12, "same")
        return (x * (0.5 + 0.2 * np.sin(t * 7)) * 0.5).astype(np.float32)
    if kind == "sparkle":
        x = np.zeros(n)
        for k, fr in enumerate([1568, 2093, 2637, 3136, 4186]):
            s0 = int(k * 0.06 * SR)
            tt = t[: n - s0]
            x[s0:] += np.sin(2 * np.pi * fr * tt) * np.exp(-tt * 9) * 0.3
        return x.astype(np.float32)
    if kind == "boing":
        f = 140 + 260 * np.exp(-t * 6) * (1 + 0.3 * np.sin(t * 2 * np.pi * 14))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4)
        return (x * 0.6).astype(np.float32)
    if kind == "pop":
        f = 500 + 900 * np.exp(-t * 40)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
        return (x * 0.7).astype(np.float32)
    if kind == "fail":
        x = np.zeros(n)
        for k, fr in enumerate([392, 370, 349, 330]):
            s0 = int(k * 0.28 * SR)
            ln = int((0.28 if k < 3 else 0.7) * SR)
            tt = t[:min(ln, n - s0)]
            w = np.sign(np.sin(2 * np.pi * fr * tt * (1 + 0.01 * np.sin(tt * 30))))
            x[s0:s0 + len(tt)] += w * 0.12 * np.exp(-tt * 1.5)
        return x.astype(np.float32)
    if kind == "whoosh":
        x = rnd.standard_normal(n)
        k = int(SR * 0.004)
        x = np.convolve(x, np.ones(k) / k, "same")
        env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
        return (x * env * 1.2).astype(np.float32)
    if kind == "ding":
        x = sum(np.sin(2 * np.pi * fr * t) * a for fr, a in ((1318, 0.5), (2637, 0.2)))
        return (x * np.exp(-t * 4) * 0.5).astype(np.float32)
    raise ValueError(kind)


def music(total, bpm=112, gain=0.10):
    """A light, bouncy loop (made here, so there are no rights problems)."""
    n = int(total * SR)
    t = np.arange(n) / SR
    beat = 60 / bpm
    out = np.zeros(n, np.float32)
    chords = [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]
    steps = int(total / (beat / 2)) + 1
    for i in range(steps):
        s0 = int(i * beat / 2 * SR)
        if s0 >= n:
            break
        bar = (i // 8) % 4
        root, third, fifth = chords[bar]
        ln = min(int(0.3 * SR), n - s0)
        tt = np.arange(ln) / SR
        note = [root * 2, third * 2, fifth * 2, third * 2][i % 4]
        pluck = (np.sin(2 * np.pi * note * tt) + 0.3 * np.sin(4 * np.pi * note * tt)) * np.exp(-tt * 12)
        out[s0:s0 + ln] += pluck * 0.35
        if i % 2 == 0:  # bass + kick on the beat
            b = np.sin(2 * np.pi * root / 2 * tt) * np.exp(-tt * 6)
            out[s0:s0 + ln] += b * 0.5
            if i % 4 == 0:
                kf = 50 + 100 * np.exp(-tt * 30)
                out[s0:s0 + ln] += np.sin(2 * np.pi * np.cumsum(kf) / SR) * np.exp(-tt * 14) * 0.7
        else:  # hat
            hl = min(int(0.05 * SR), n - s0)
            out[s0:s0 + hl] += np.random.default_rng(i).standard_normal(hl) * np.exp(-np.arange(hl) / SR * 80) * 0.15
    fade = np.clip((total - t) / 0.8, 0, 1)
    return out * gain * fade


def mix_audio(vo, shots, total, out_path, music_gain):
    import soundfile as sf
    n = int((total + 0.2) * SR)
    track = np.zeros(n, np.float32)
    track[:len(vo)] += vo[:n] * 1.0
    track += music(n / SR, gain=music_gain)[:n]
    for sh in shots:
        for ev in sh.get("sfx", []):
            off, name = ev[0], ev[1]
            g = ev[2] if len(ev) > 2 else 0.5
            dur = ev[3] if len(ev) > 3 else None
            if name.startswith("~"):
                x = synth(name[1:], dur or (sh["end"] - sh["start"]))
            else:
                x = load_sfx(name)
                if dur:
                    x = x[:int(dur * SR)]
            s0 = int((sh["start"] + off) * SR)
            if s0 >= n:
                continue
            x = x[: n - s0]
            fl = min(len(x), int(0.03 * SR))
            x = x.copy()
            x[-fl:] *= np.linspace(1, 0, fl)
            track[s0:s0 + len(x)] += x * g
    peak = np.max(np.abs(track))
    if peak > 0.98:
        track *= 0.98 / peak
    sf.write(out_path, track, SR)


# ---------------------------------------------------------------- render

def render_frame(ctx, ep, shots, chunks, t, total):
    sh = next((s for s in shots if s["start"] <= t < s["end"]), shots[-1])
    lt = t - sh["start"]
    d = sh["end"] - sh["start"]
    ctx.save()
    sh["draw"](ctx, lt, d, t)
    ctx.restore()
    hud_state = ep.hud_at(t, shots)
    gfx.hud(ctx, **hud_state, t=t)
    if not sh.get("no_caps"):
        gfx.captions(ctx, chunks, t)
    if sh.get("flash") and lt < 0.18:
        ctx.rectangle(0, 0, gfx.W, gfx.H)
        gfx.src(ctx, "#ffffff", 1 - lt / 0.18)
        ctx.fill()
    # fade out at the very end
    if t > total - 0.15:
        ctx.rectangle(0, 0, gfx.W, gfx.H)
        gfx.src(ctx, "#000000", min(1, (t - (total - 0.15)) / 0.15) * 0.0)
        ctx.fill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--sheet", action="store_true")
    ap.add_argument("--voice", default="em_alex")
    ap.add_argument("--speed", type=float, default=1.12)
    ap.add_argument("--gap", type=float, default=0.12)
    ap.add_argument("--music", type=float, default=0.10)
    a = ap.parse_args()

    ep = importlib.import_module("episodes." + a.episode)
    out_dir = os.path.join(HERE, "out", a.episode)
    os.makedirs(out_dir, exist_ok=True)

    print("1/4  voz...")
    vo, timing = make_voice(ep.SENTENCES, out_dir, a.voice, a.speed, a.gap)
    total = timing[-1][1] + ep.END_HOLD
    shots = build_shots(ep.SENTENCES, timing, total)
    chunks = caption_chunks(ep.SENTENCES, timing)
    with open(os.path.join(out_dir, "timing.json"), "w") as f:
        json.dump(dict(total=total, sentences=timing, captions=chunks,
                       shots=[(s["start"], s["end"], s.get("name", "")) for s in shots]), f, indent=1,
                  ensure_ascii=False)
    print("     %.1f segundos, %d tomas (una nueva cada %.2f s)" % (total, len(shots), total / len(shots)))
    longest = max(shots, key=lambda s: s["end"] - s["start"])
    print("     toma más larga: %.2f s (%s)" % (longest["end"] - longest["start"], longest.get("name", "")))

    scale = 0.5 if a.preview else 1.0
    w, h = int(gfx.W * scale), int(gfx.H * scale)

    print("2/4  hoja de tomas...")
    sheet_scale = 0.25
    cols = 8
    rows = math.ceil(len(shots) / cols)
    sw, shh = int(gfx.W * sheet_scale), int(gfx.H * sheet_scale)
    sheet = cairo.ImageSurface(cairo.FORMAT_RGB24, cols * sw, rows * shh)
    sc = cairo.Context(sheet)
    for i, sh in enumerate(shots):
        t = (sh["start"] + sh["end"]) / 2
        sc.save()
        sc.translate((i % cols) * sw, (i // cols) * shh)
        sc.rectangle(0, 0, sw, shh)
        sc.clip()
        sc.scale(sheet_scale, sheet_scale)
        render_frame(sc, ep, shots, chunks, t, total)
        sc.restore()
    sheet_path = os.path.join(out_dir, "sheet.png")
    sheet.write_to_png(sheet_path)
    print("     " + sheet_path)
    if a.sheet:
        return

    print("3/4  sonido...")
    wav = os.path.join(out_dir, "audio.wav")
    mix_audio(vo, shots, total, wav, a.music)

    print("4/4  dibujando el video...")
    out = os.path.join(out_dir, a.episode + ("_preview" if a.preview else "") + ".mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "%dx%d" % (w, h),
           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    nf = int(total * FPS)
    for f in range(nf):
        ctx.save()
        ctx.scale(scale, scale)
        gfx.src(ctx, "#000000")
        ctx.paint()
        render_frame(ctx, ep, shots, chunks, f / FPS, total)
        ctx.restore()
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
        if f % 150 == 0:
            print("     %d%%" % (100 * f // nf), flush=True)
    p.stdin.close()
    p.wait()
    print("LISTO: " + out)


if __name__ == "__main__":
    main()
