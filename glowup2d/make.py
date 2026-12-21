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
FPS = 60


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


def snap_quiet(vo, t, win=0.12):
    """Move a word boundary to the quietest 20 ms nearby (real pauses between words)."""
    if vo is None:
        return t
    fr = int(0.02 * SR)
    a = max(0, int((t - win) * SR))
    b = min(len(vo) - fr, int((t + win) * SR))
    if b <= a:
        return t
    best, bt = None, t
    for i in range(a, b, fr // 2):
        e = float(np.mean(vo[i:i + fr] ** 2))
        d = abs(i / SR - t) / win
        e *= 1 + 0.6 * d  # prefer staying close
        if best is None or e < best:
            best, bt = e, (i + fr / 2) / SR
    return bt


def caption_chunks(sentences, timing, vo=None):
    chunks = []
    for s, (st, en) in zip(sentences, timing):
        hl = set(clean_word(w) for w in s.get("hl", []))
        words = word_times(s["text"], st, en)
        # snap inner boundaries to real pauses
        for k in range(1, len(words)):
            b = snap_quiet(vo, words[k][1])
            b = min(max(b, words[k - 1][1] + 0.06), words[k][2] - 0.04)
            words[k - 1] = (words[k - 1][0], words[k - 1][1], b)
            words[k] = (words[k][0], b, words[k][2])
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
    if kind == "riser":
        f = 300 + 1500 * (t / dur) ** 2
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + rnd.standard_normal(n) * 0.15
        return (x * (t / dur) ** 1.5 * 0.8).astype(np.float32)
    if kind == "tweet":  # cartoon dizzy birds
        x = np.zeros(n)
        for k in range(int(dur / 0.18)):
            s0 = int(k * 0.18 * SR)
            ln = min(int(0.12 * SR), n - s0)
            tt = np.arange(ln) / SR
            f = 2400 + 900 * np.sin(tt * 2 * np.pi * 25)
            x[s0:s0 + ln] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / tt[-1]) * 0.4
        return x.astype(np.float32)
    if kind == "strain":  # wobbly effort tone
        f = 110 + 20 * np.sin(t * 2 * np.pi * 7)
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.15
        x = np.convolve(x, np.ones(20) / 20, "same")
        return (x * np.minimum(1, t / 0.1) * np.minimum(1, (dur - t) / 0.2)).astype(np.float32)
    if kind == "sob":
        x = np.zeros(n)
        for k in range(3):
            s0 = int(k * 0.28 * SR)
            ln = min(int(0.22 * SR), n - s0)
            tt = np.arange(ln) / SR
            f = 700 - 400 * tt / tt[-1]
            x[s0:s0 + ln] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / tt[-1]) * 0.35
        return x.astype(np.float32)
    if kind == "tick":
        x = np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 120)
        return (x * 0.6).astype(np.float32)
    if kind == "snap":
        x = rnd.standard_normal(n) * np.exp(-t * 90) + np.sin(2 * np.pi * 1400 * t) * np.exp(-t * 60)
        return (x * 0.5).astype(np.float32)
    if kind == "spray":
        x = rnd.standard_normal(n)
        x = x - np.convolve(x, np.ones(8) / 8, "same")
        return (x * np.exp(-t * 4) * 0.9).astype(np.float32)
    raise ValueError(kind)


def _env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def music(total, bpm=112, gain=0.10, sections=None):
    """Made-here backing track (no rights problems). sections: [(time, mode)], mode in
    'hype' | 'sad' | 'build' | 'drop' | 'calm' | 'stop'."""
    n = int(total * SR)
    out = np.zeros(n, np.float32)
    beat = 60 / bpm
    step = beat / 2
    sections = sections or [(0, "hype")]
    rnd = np.random.default_rng(7)
    maj = [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]
    sad = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 233.1, 293.7), (164.8, 207.7, 246.9)]

    def mode_at(t):
        m = sections[0][1]
        for st, md in sections:
            if t >= st:
                m = md
        return m

    i = 0
    while True:
        t0 = i * step
        if t0 >= total:
            break
        s0 = int(t0 * SR)
        m = mode_at(t0)
        bar = (i // 8) % 4
        if m == "stop":
            i += 1
            continue
        chords = sad if m == "sad" else maj
        root, third, fifth = chords[bar]
        ln = min(int(0.45 * SR), n - s0)
        tt = np.arange(ln) / SR
        # pluck arpeggio
        if m != "drop" or i % 2 == 0:
            note = [root * 2, fifth * 2, third * 2, fifth * 2, root * 4, fifth * 2, third * 2, fifth * 2][i % 8]
            amp = 0.22 if m == "sad" else 0.28
            pl = (np.sin(2 * np.pi * note * tt) + 0.25 * np.sin(4 * np.pi * note * tt)) * _env(ln, 0.003, 0.09)
            out[s0:s0 + ln] += pl * amp
        # pad (soft chord) once per bar
        if i % 8 == 0:
            pl_n = min(int(step * 8 * SR), n - s0)
            tp = np.arange(pl_n) / SR
            pad = sum(np.sin(2 * np.pi * f * tp + k) for k, f in enumerate((root, third, fifth)))
            pad *= np.minimum(1, tp / 0.3) * np.minimum(1, (tp[-1] - tp + 1e-3) / 0.3)
            out[s0:s0 + pl_n] += pad * (0.05 if m != "drop" else 0.08)
        if m in ("hype", "drop", "build"):
            on_beat = i % 2 == 0
            if on_beat and (m != "build" or i % 4 == 0):  # kick
                kf = 45 + 120 * np.exp(-tt * 35)
                out[s0:s0 + ln] += np.sin(2 * np.pi * np.cumsum(kf) / SR) * np.exp(-tt * 9) * (0.9 if m == "drop" else 0.7)
            if i % 4 == 2 and m != "build":  # clap
                cl = min(int(0.18 * SR), n - s0)
                out[s0:s0 + cl] += rnd.standard_normal(cl) * _env(cl, 0.001, 0.05) * 0.28
            hl = min(int(0.05 * SR), n - s0)  # hat
            out[s0:s0 + hl] += rnd.standard_normal(hl) * _env(hl, 0.001, 0.012) * (0.16 if not on_beat else 0.08)
            if on_beat:  # bass
                b = np.sin(2 * np.pi * root / 2 * tt) + 0.3 * np.sign(np.sin(2 * np.pi * root / 2 * tt))
                out[s0:s0 + ln] += b * _env(ln, 0.005, 0.18) * (0.32 if m == "drop" else 0.22)
        if m == "calm" and i % 2 == 0:
            b = np.sin(2 * np.pi * root / 2 * tt)
            out[s0:s0 + ln] += b * _env(ln, 0.01, 0.25) * 0.15
        i += 1
    # risers before every 'drop'
    for st, md in sections:
        if md == "drop" and st > 1.0:
            rl = int(1.0 * SR)
            a = max(0, int(st * SR) - rl)
            tt = np.arange(int(st * SR) - a) / SR
            f = 200 + 1400 * (tt / max(tt[-1], 1e-3)) ** 2
            r = (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.15 + rnd.standard_normal(len(tt)) * 0.12) * (tt / max(tt[-1], 1e-3)) ** 2
            out[a:a + len(r)] += r
            bl = min(int(1.2 * SR), n - int(st * SR))
            tb = np.arange(bl) / SR
            boom = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-tb * 8)) / SR) * np.exp(-tb * 2.5) * 1.1
            out[int(st * SR):int(st * SR) + bl] += boom
    t = np.arange(n) / SR
    fade = np.clip((total - t) / 0.6, 0, 1)
    return (out * gain * fade).astype(np.float32)


def mix_audio(vo, shots, total, out_path, music_gain, sections=None):
    import soundfile as sf
    n = int((total + 0.2) * SR)
    track = np.zeros(n, np.float32)
    v = np.zeros(n, np.float32)
    v[:min(n, len(vo))] = vo[:n]
    # voice: gentle compression so every word is clear
    peak = np.max(np.abs(v)) + 1e-6
    v = np.tanh(v / peak * 1.6) / np.tanh(1.6) * 0.8
    # music ducks under the voice
    fr = int(0.02 * SR)
    env = np.sqrt(np.convolve(v ** 2, np.ones(fr) / fr, "same"))
    env = np.convolve(env, np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    duck = 1 - 0.55 * np.clip(env / (env.max() + 1e-6) * 3, 0, 1)
    track += music(n / SR, gain=music_gain, sections=sections)[:n] * duck
    track += v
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
            if s0 >= n or s0 < 0:
                continue
            x = x[: n - s0].copy()
            fl = min(len(x), int(0.03 * SR))
            if fl:
                x[-fl:] *= np.linspace(1, 0, fl)
            track[s0:s0 + len(x)] += x * g
    peak = np.max(np.abs(track))
    if peak > 0.98:
        track *= 0.98 / peak
    sf.write(out_path, track, SR)


# ---------------------------------------------------------------- render

def punch_at(t, punches):
    """Quick zoom kick on keywords (like an editor would add)."""
    z = 1.0
    for p in punches:
        if 0 <= t - p < 0.3:
            z = max(z, 1 + 0.055 * (1 - (t - p) / 0.3) ** 2)
    return z


def render_frame(ctx, ep, shots, chunks, t, total, punches=()):
    i = next((k for k, s in enumerate(shots) if s["start"] <= t < s["end"]), len(shots) - 1)
    sh = shots[i]
    lt = t - sh["start"]
    d = sh["end"] - sh["start"]
    ctx.save()
    z = punch_at(t, punches) if not sh.get("no_punch") else 1.0
    tr = sh.get("trans")
    k = gfx.ease_out(lt / 0.16)
    if tr == "whip" and lt < 0.16:
        ctx.translate(gfx.W * (1 - k) * sh.get("dir", 1), 0)
    elif tr == "zoom" and lt < 0.2:
        z *= 1 + 0.35 * (1 - gfx.ease_out(lt / 0.2))
    elif tr == "drop" and lt < 0.2:
        ctx.translate(0, -gfx.H * 0.6 * (1 - gfx.ease_out(lt / 0.2)))
    if z != 1.0:
        ctx.translate(gfx.W / 2, gfx.H * 0.45)
        ctx.scale(z, z)
        ctx.translate(-gfx.W / 2, -gfx.H * 0.45)
    gfx.BASE[0] = ctx.get_matrix()
    sh["draw"](ctx, lt, d, t)
    ctx.restore()
    if tr == "whip" and lt < 0.16:
        gfx.hstreaks(ctx, t, 0.6 * (1 - k))
    if getattr(ep, "VIGNETTE", 0):
        gfx.vignette(ctx, ep.VIGNETTE, getattr(ep, "WARM", 0.0))
    hud_state = ep.hud_at(t, shots)
    if hud_state:
        gfx.hud(ctx, **hud_state, t=t)
    if not sh.get("no_caps"):
        gfx.captions(ctx, chunks, t)
    if sh.get("flash") and lt < 0.18:
        ctx.rectangle(0, 0, gfx.W, gfx.H)
        gfx.src(ctx, "#ffffff", 1 - lt / 0.18)
        ctx.fill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--sheet", action="store_true")
    ap.add_argument("--voice", default="em_alex")
    ap.add_argument("--speed", type=float, default=None)
    ap.add_argument("--gap", type=float, default=None)
    ap.add_argument("--music", type=float, default=None)
    ap.add_argument("--fps", type=int, default=None)
    a = ap.parse_args()

    ep = importlib.import_module("episodes." + a.episode)
    out_dir = os.path.join(HERE, "out", a.episode)
    os.makedirs(out_dir, exist_ok=True)

    speed = a.speed or getattr(ep, "SPEED", 1.12)
    gap = a.gap if a.gap is not None else getattr(ep, "GAP", 0.12)
    mus = a.music if a.music is not None else getattr(ep, "MUSIC_GAIN", 0.10)
    fps = a.fps or getattr(ep, "FPS", FPS)
    print("1/4  voz...")
    vo, timing = make_voice(ep.SENTENCES, out_dir, getattr(ep, "VOICE", a.voice), speed, gap)
    total = timing[-1][1] + ep.END_HOLD
    shots = build_shots(ep.SENTENCES, timing, total)
    chunks = caption_chunks(ep.SENTENCES, timing, vo)
    punches = [c[0] for c in chunks if any(h for _, h in c[2])]
    sections = ep.music_sections(shots) if hasattr(ep, "music_sections") else None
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
        render_frame(sc, ep, shots, chunks, t, total, punches)
        sc.restore()
    sheet_path = os.path.join(out_dir, "sheet.png")
    sheet.write_to_png(sheet_path)
    print("     " + sheet_path)
    if a.sheet:
        return

    print("3/4  sonido...")
    wav = os.path.join(out_dir, "audio.wav")
    mix_audio(vo, shots, total, wav, mus, sections)

    print("4/4  dibujando el video...")
    out = os.path.join(out_dir, a.episode + ("_preview" if a.preview else "") + ".mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "%dx%d" % (w, h),
           "-r", str(fps), "-i", "-", "-i", wav, "-af", "loudnorm=I=-14:TP=-1.0:LRA=11",
           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    nf = int(total * fps)
    for f in range(nf):
        ctx.save()
        ctx.scale(scale, scale)
        gfx.src(ctx, "#000000")
        ctx.paint()
        render_frame(ctx, ep, shots, chunks, f / fps, total, punches)
        ctx.restore()
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
        if f % 300 == 0:
            print("     %d%%" % (100 * f // nf), flush=True)
    p.stdin.close()
    p.wait()
    print("LISTO: " + out)


if __name__ == "__main__":
    main()
