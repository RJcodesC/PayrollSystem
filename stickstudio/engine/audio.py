"""Narration (Kokoro TTS, offline), lip-sync envelopes, word timing estimates,
procedurally synthesised sound effects and music, and the final mix."""
import hashlib
import math
import os
import re

import numpy as np
import soundfile as sf

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache", "tts")
_kokoro = None


def _tts_engine():
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(os.path.join(ROOT, "voices", "kokoro-v1.0.onnx"),
                         os.path.join(ROOT, "voices", "voices-v1.0.bin"))
    return _kokoro


def resample(x, sr_in, sr_out=SR):
    if sr_in == sr_out:
        return x.astype(np.float32)
    n = int(len(x) * sr_out / sr_in)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def trim(x, thr=0.01, pad=0.03):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(pad * SR))
    b = min(len(x), idx[-1] + int(pad * SR))
    return x[a:b]


def tts(text, voice, speed=1.0, lang="en-us", pronounce=None):
    """pronounce: {word: ipa} overrides for names the phonemizer gets wrong."""
    os.makedirs(CACHE, exist_ok=True)
    pr = sorted((pronounce or {}).items())
    key = hashlib.sha1(f"{voice}|{speed}|{lang}|{text}|{pr}".encode()).hexdigest()[:16]
    path = os.path.join(CACHE, key + ".wav")
    if not os.path.exists(path):
        k = _tts_engine()
        used = [(w, ipa) for w, ipa in pr if w.lower() in text.lower()]
        if used:
            ph = k.tokenizer.phonemize(text, lang)
            for w, ipa in used:
                ph = ph.replace(k.tokenizer.phonemize(w, lang).strip(".!? "), ipa)
            samples, sr = k.create(ph, voice=voice, speed=speed, lang=lang, is_phonemes=True)
        else:
            samples, sr = k.create(text, voice=voice, speed=speed, lang=lang)
        sf.write(path, resample(np.asarray(samples), sr), SR)
    x, _ = sf.read(path, dtype="float32")
    return trim(x)


def load_voice(path, tempo=1.0):
    """Decode any audio file (mp3/wav) to mono float32 at SR via ffmpeg, optionally sped up (pitch kept),
    trimmed of edge silence."""
    import subprocess
    af = ["-af", f"atempo={tempo:.3f}"] if abs(tempo - 1.0) > 1e-3 else []
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, *af, "-ac", "1", "-ar", str(SR), "-f", "f32le",
                          "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).copy()
    peak = np.max(np.abs(x)) + 1e-9
    return trim(x / peak * 0.9, thr=0.035, pad=0.02)


def envelope(x, fps=30):
    """Per-video-frame mouth openness 0..1 from speech amplitude."""
    hop = SR // fps
    n = int(math.ceil(len(x) / hop))
    env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    if env.max() > 0:
        env = env / (np.percentile(env, 95) + 1e-9)
    env = np.clip((env - 0.12) * 1.4, 0, 1)
    # quick open, slower close, plus slight chatter so held vowels don't freeze
    out = np.zeros_like(env)
    v = 0.0
    for i, e in enumerate(env):
        v = e if e > v else v * 0.55 + e * 0.45
        out[i] = v * (0.85 + 0.15 * math.sin(i * 2.1))
    return out


def word_times(text, x):
    """Estimate (word, start, end) inside a clip by distributing speech by syllable weight,
    with extra weight for punctuation pauses."""
    words = text.split()
    dur = len(x) / SR

    def syl(w):
        w2 = re.sub(r"[^a-z0-9]", "", w.lower())
        if w2.isdigit():
            return 2.5 * len(w2) / 2
        groups = re.findall(r"[aeiouy]+", w2)
        n = max(1, len(groups) - (1 if w2.endswith("e") and len(groups) > 1 else 0))
        return n + 0.35

    def pause(w):
        if w.endswith(("...", "…")):
            return 2.2
        if w.endswith((".", "!", "?")):
            return 1.2
        if w.endswith((",", ";", ":", "—")):
            return 0.8
        return 0.0

    weights = [syl(w) for w in words]
    pauses = [pause(w) for w in words]
    total = sum(weights) + sum(pauses[:-1])
    t = 0.0
    out = []
    for i, w in enumerate(words):
        d = weights[i] / total * dur
        out.append((w, t, t + d))
        t += d + (pauses[i] / total * dur if i < len(words) - 1 else 0)
    return out


# ------------------------------------------------------------------ SFX synthesis
def _t(d):
    return np.arange(int(d * SR)) / SR


def _env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))
    return e


def _noise(n, seed=0):
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)


def _lp(x, a):
    """one-pole low-pass (a in 0..1, smaller = darker), vectorised via lfilter-free cumulative trick"""
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc)
        y[i] = acc
    return y


def sfx_whoosh(d=0.45):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = _noise(n, 1)
    # sweep the filter by mixing differently smoothed copies
    k = np.convolve(x, np.ones(30) / 30, mode="same")
    k2 = np.convolve(x, np.ones(6) / 6, mode="same")
    sweep = np.sin(np.pi * t / d) ** 2
    return ((k * (1 - t / d) + k2 * (t / d) * 0.6) * sweep * 1.6).astype(np.float32)


def sfx_pop():
    t = _t(0.12)
    f = 900 * np.exp(-t * 30) + 300
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.001, 0.035)).astype(np.float32)


def sfx_boing():
    t = _t(0.5)
    f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4) + 200 * t
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.002, 0.18) * 0.8).astype(np.float32)


def sfx_stamp():
    t = _t(0.35)
    thud = np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 12) + 45) / SR) * _env(len(t), 0.001, 0.09)
    click = np.convolve(_noise(len(t), 3), np.ones(8) / 8, "same") * _env(len(t), 0.0005, 0.02)
    return (thud * 1.2 + click * 1.5).astype(np.float32)


def sfx_ding():
    t = _t(1.2)
    x = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1568, 1), (3136, 0.4), (4700, 0.2), (2349, 0.3)))
    return (x * _env(len(t), 0.002, 0.35) * 0.35).astype(np.float32)


def sfx_chaching():
    a = sfx_stamp() * 0.5
    b = sfx_ding()
    c = np.zeros(int(0.08 * SR) + len(b), np.float32)
    c[:len(a)] += a[:len(c)]
    c[int(0.08 * SR):] += b
    t = _t(0.25)
    rattle = _noise(len(t), 5) * _env(len(t), 0.001, 0.08) * 0.3
    c[:len(rattle)] += np.convolve(rattle, np.ones(3) / 3, "same")
    return c


def sfx_crickets(d=1.6):
    t = _t(d)
    x = np.zeros_like(t)
    for start in np.arange(0.05, d - 0.2, 0.42):
        for k in range(3):
            s = start + k * 0.045
            m = (t >= s) & (t < s + 0.03)
            x[m] += np.sin(2 * np.pi * 4600 * t[m]) * np.sin(np.pi * (t[m] - s) / 0.03)
    return (x * 0.25).astype(np.float32)


def sfx_whistle(d=0.9):
    t = _t(d)
    f = 2900 + 180 * np.sign(np.sin(2 * np.pi * 26 * t))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    e = np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05)
    return (x * e * 0.28).astype(np.float32)


def sfx_footsteps(d=1.0, rate=4.0):
    t = _t(d)
    x = np.zeros_like(t)
    tap = np.convolve(_noise(int(0.05 * SR), 9), np.ones(12) / 12, "same") * _env(int(0.05 * SR), 0.001, 0.012)
    for s in np.arange(0, d - 0.05, 1 / rate):
        i = int(s * SR)
        x[i:i + len(tap)] += tap[:len(x) - i]
    return (x * 1.8).astype(np.float32)


def sfx_gasp():
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    x = np.convolve(_noise(n, 11), np.ones(4) / 4, "same")
    e = np.minimum(1, t / 0.12) * np.exp(-np.maximum(0, t - 0.12) / 0.12)
    return (x * e * 0.35).astype(np.float32)


def sfx_sting(kind="dun"):
    """Short musical stinger: 'dun' (dramatic), 'reveal' (bright), 'fail' (sad trombone-ish)."""
    if kind == "fail":
        notes = [(466, 0.25), (440, 0.25), (415, 0.25), (392, 0.7)]
    elif kind == "reveal":
        notes = [(523, 0.12), (659, 0.12), (784, 0.12), (1047, 0.5)]
    else:
        notes = [(147, 0.18), (139, 0.18), (131, 0.7)]
    out = []
    for f, d in notes:
        t = _t(d)
        x = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 6))
        if kind == "fail":
            x = x * (1 + 0.15 * np.sin(2 * np.pi * 6 * t))
        out.append(x * _env(len(t), 0.01, d * 0.8))
    return (np.concatenate(out) * 0.3).astype(np.float32)


def sfx_zip():
    t = _t(0.22)
    f = 400 + 3000 * t / 0.22
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * _env(len(t), 0.002, 0.1) * 0.12).astype(np.float32)


SFX = {
    "whoosh": sfx_whoosh, "pop": sfx_pop, "boing": sfx_boing, "stamp": sfx_stamp, "ding": sfx_ding,
    "chaching": sfx_chaching, "crickets": sfx_crickets, "whistle": sfx_whistle, "steps": sfx_footsteps,
    "run": lambda: sfx_footsteps(1.2, 9), "gasp": sfx_gasp, "dun": lambda: sfx_sting("dun"),
    "reveal": lambda: sfx_sting("reveal"), "fail": lambda: sfx_sting("fail"), "zip": sfx_zip,
}


# ------------------------------------------------------------------ music
def _pluck(f, d, bright=0.5):
    t = _t(d)
    x = sum(np.sin(2 * np.pi * f * k * t) * (bright ** (k - 1)) / k for k in range(1, 7))
    return x * _env(len(t), 0.003, d * 0.35)


def music_caper(total, bpm=112, seed=0):
    """Original sneaky 'caper' groove: pizzicato bass + plucked melody + light percussion."""
    beat = 60 / bpm
    n = int(total * SR) + SR
    out = np.zeros(n, np.float32)

    def put(x, at, g):
        i = int(at * SR)
        if i >= n:
            return
        x = x[: n - i]
        out[i:i + len(x)] += (x * g).astype(np.float32)

    # D minor, chromatic sneaky bassline (two bars, 8 eighth notes each)
    bass = [73.4, 0, 87.3, 0, 98.0, 0, 103.8, 98.0, 73.4, 0, 87.3, 0, 110.0, 0, 103.8, 98.0]
    mel = [0, 587, 0, 0, 698, 0, 659, 0, 0, 587, 0, 554, 0, 0, 440, 0,
           0, 587, 0, 0, 698, 0, 784, 0, 880, 0, 784, 698, 659, 0, 587, 0]
    eighth = beat / 2
    i = 0
    t = 0.0
    while t < total:
        f = bass[i % len(bass)]
        if f:
            put(_pluck(f, eighth * 1.6, 0.35), t, 0.55)
        m = mel[i % len(mel)]
        if m and (i // 32) % 2 == 0 or (m and i % 3 == 0):
            put(_pluck(m, eighth * 1.2, 0.55), t, 0.16)
        # percussion: soft shaker on off-beats, finger snap on 2 and 4
        if i % 2 == 1:
            sh = _noise(int(0.04 * SR), i) * _env(int(0.04 * SR), 0.002, 0.012)
            put(np.convolve(sh, [1, -1], "same"), t, 0.05)
        if i % 4 == 2:
            sn = _noise(int(0.08 * SR), i + 99) * _env(int(0.08 * SR), 0.001, 0.025)
            put(sn, t, 0.08)
        i += 1
        t += eighth
    return out[: int(total * SR)]


# ------------------------------------------------------------------ mix
def mix(total, voice_clips, sfx_events, music=None, music_gain=0.32, duck=0.65):
    """voice_clips: [(start, samples)], sfx_events: [(start, name, gain)]"""
    n = int(total * SR) + 1
    voice = np.zeros(n, np.float32)
    for st, x in voice_clips:
        i = int(st * SR)
        x = x[: max(0, n - i)]
        voice[i:i + len(x)] += x
    fx = np.zeros(n, np.float32)
    cache = {}
    for st, name, g in sfx_events:
        if name not in cache:
            cache[name] = SFX[name]()
        x = cache[name]
        i = int(max(0, st) * SR)
        x = x[: max(0, n - i)]
        fx[i:i + len(x)] += x * g
    out = voice * 1.0 + fx * 0.5
    if music is not None:
        m = np.zeros(n, np.float32)
        m[: min(n, len(music))] = music[:n]
        # sidechain duck under the voice
        ve = np.abs(voice)
        win = int(0.15 * SR)
        ve = np.convolve(ve, np.ones(win) / win, "same")
        ve = np.clip(ve / (ve.max() + 1e-9) * 4, 0, 1)
        fade = np.ones(n, np.float32)
        fl = int(0.6 * SR)
        fade[-fl:] = np.linspace(1, 0, fl)
        out += m * music_gain * (1 - duck * ve) * fade
    peak = np.max(np.abs(out)) + 1e-9
    return (out / peak * 0.89).astype(np.float32)


# ------------------------------------------------------------------ horror kit
def sfx_heartbeat(n=2):
    out = []
    for _ in range(n):
        for f0, g in ((55, 1.0), (48, 0.7)):
            t = _t(0.16)
            out.append(np.sin(2 * np.pi * np.cumsum(f0 + 40 * np.exp(-t * 30)) / SR) * _env(len(t), 0.003, 0.05) * g)
            out.append(np.zeros(int(0.09 * SR)))
        out.append(np.zeros(int(0.35 * SR)))
    return (np.concatenate(out) * 0.9).astype(np.float32)


def sfx_buzz(d=0.5):
    t = _t(d)
    x = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.5 + np.sin(2 * np.pi * 240 * t) * 0.3
    gate = (np.random.default_rng(3).random(int(d * 40) + 1) > 0.35).repeat(int(SR / 40) + 1)[: len(t)]
    return (x * gate * 0.12).astype(np.float32)


def sfx_hit():
    """Scare hit: low boom + dissonant cluster + noise burst."""
    t = _t(1.6)
    boom = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 3) + 30) / SR) * _env(len(t), 0.002, 0.5)
    clus = sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((311, 329.6, 349.2, 466, 493.9))) / 5
    clus = clus * _env(len(t), 0.01, 0.6)
    nz = np.convolve(_noise(len(t), 21), np.ones(5) / 5, "same") * _env(len(t), 0.001, 0.15)
    return (boom * 0.9 + clus * 0.35 + nz * 0.5).astype(np.float32)


def sfx_step_stone():
    t = _t(0.18)
    thump = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 25) + 60) / SR) * _env(len(t), 0.001, 0.04)
    scuff = np.convolve(_noise(len(t), 31), np.ones(10) / 10, "same") * _env(len(t), 0.002, 0.03)
    return (thump * 0.9 + scuff * 0.8).astype(np.float32)


def sfx_creak():
    t = _t(0.9)
    f = 180 + 60 * np.sin(2 * np.pi * 1.3 * t) + 30 * np.sin(2 * np.pi * 17 * t)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (np.random.default_rng(5).random(len(t)) > 0.4)
    x = np.convolve(x, np.ones(20) / 20, "same")
    return (x * np.sin(np.pi * t / 0.9) * 0.35).astype(np.float32)


def sfx_glass():
    """Glass smash: sharp noise crack + scattered high tinkles."""
    t = _t(1.3)
    nz = _noise(len(t), 41)
    crack = (nz - np.convolve(nz, np.ones(6) / 6, "same")) * _env(len(t), 0.0005, 0.06) * 1.6
    rng = np.random.default_rng(7)
    tink = np.zeros_like(t)
    for _ in range(26):
        st = rng.uniform(0.02, 0.9)
        f = rng.uniform(2500, 6500)
        m = t >= st
        tt = t[m] - st
        tink[m] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * rng.uniform(18, 40)) * rng.uniform(0.2, 0.6)
    return (crack + tink * 0.5).astype(np.float32)


SFX.update({"glass": sfx_glass, "heartbeat": sfx_heartbeat, "buzz": sfx_buzz, "hit": sfx_hit, "step": sfx_step_stone,
            "creak": sfx_creak})


def music_horror(total, seed=0):
    """Original dark ambience: detuned low drone, slow swells, sparse high 'music box' notes."""
    n = int(total * SR)
    t = np.arange(n) / SR
    drone = (np.sin(2 * np.pi * 55 * t) + np.sin(2 * np.pi * 55.7 * t) * 0.8 + np.sin(2 * np.pi * 82.4 * t) * 0.35
             + np.sin(2 * np.pi * 77.8 * t) * 0.25)
    swell = 0.55 + 0.45 * np.sin(2 * np.pi * t / 7.0 - 1.5)
    air = np.convolve(_noise(n, seed + 1), np.ones(200) / 200, "same") * 3.0
    out = drone * 0.22 * swell + air * 0.12
    notes = [1318.5, 1174.7, 1046.5, 987.8, 1046.5, 880.0]
    i = 0
    for st in np.arange(2.0, total - 1, 2.6):
        f = notes[i % len(notes)]
        d = 1.4
        tt = _t(d)
        x = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2.01 * tt)) * _env(len(tt), 0.002, 0.4)
        a = int(st * SR)
        x = x[: n - a]
        out[a:a + len(x)] += x * 0.05
        i += 1
    return out.astype(np.float32)


# ------------------------------------------------------------------ documentary / mystery kit
def sfx_scrape(d=0.7, strokes=3):
    t = _t(d)
    nz = _noise(len(t), 51)
    hi = nz - np.convolve(nz, np.ones(8) / 8, "same")
    env = np.abs(np.sin(np.pi * strokes * t / d)) ** 1.5
    grit = (np.random.default_rng(3).random(len(t)) > 0.97) * np.random.default_rng(4).standard_normal(len(t)) * 0.8
    return ((hi * 0.5 + grit) * env * 0.5).astype(np.float32)


def sfx_clink():
    t = _t(0.5)
    x = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((2637, 1), (3951, 0.5), (5274, 0.3)))
    return (x * _env(len(t), 0.001, 0.08) * 0.35).astype(np.float32)


def sfx_accordion(d=2.0):
    t = _t(d)
    out = np.zeros_like(t)
    notes = [(0.0, 261.6), (0.5, 329.6), (1.0, 392.0), (1.5, 329.6)]
    for st, f in notes:
        m = (t >= st) & (t < st + 0.5)
        tt = t[m] - st
        reed = sum(np.sign(np.sin(2 * np.pi * f * k * tt * (1 + 0.003 * k))) / k ** 1.3 for k in (1, 2, 3))
        out[m] += reed * np.minimum(1, tt / 0.03) * np.minimum(1, (0.5 - tt) / 0.05)
    out = np.convolve(out, np.ones(6) / 6, "same")
    return (out * (1 + 0.1 * np.sin(2 * np.pi * 5 * t)) * 0.12).astype(np.float32)


def sfx_waves(d=4.0):
    t = _t(d)
    nz = np.convolve(_noise(len(t), 61), np.ones(400) / 400, "same") * 14
    swell = 0.5 + 0.5 * np.sin(2 * np.pi * t / 3.2) ** 2
    return (nz * swell * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.8) * 0.5).astype(np.float32)


def sfx_tick():
    t = _t(0.05)
    return (np.sin(2 * np.pi * 1800 * t) * _env(len(t), 0.0005, 0.008) * 0.5).astype(np.float32)


SFX.update({"scrape": sfx_scrape, "clink": sfx_clink, "accordion": sfx_accordion, "waves": sfx_waves,
            "tick": sfx_tick})


def music_mystery(total, bpm=92):
    """Original documentary-mystery bed: soft pad chords, muted bass pulse, light clock ticks."""
    n = int(total * SR)
    out = np.zeros(n, np.float32)
    beat = 60 / bpm
    chords = [(110.0, 130.8, 164.8), (87.3, 110.0, 130.8), (98.0, 123.5, 146.8), (82.4, 103.8, 123.5)]  # Am F G E
    bar = beat * 4
    t_all = np.arange(n) / SR
    for i, st in enumerate(np.arange(0, total, bar)):
        a, b = int(st * SR), min(n, int((st + bar) * SR))
        tt = t_all[a:b] - st
        ch = chords[i % 4]
        pad = sum(np.sin(2 * np.pi * f * 2 * tt) + 0.5 * np.sin(2 * np.pi * f * 4.01 * tt) for f in ch) / 6
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (bar - tt) / 0.4)
        out[a:b] += (pad * env * 0.18).astype(np.float32)
        for k in range(4):  # muted bass pulse on every beat
            bs = int((st + k * beat) * SR)
            if bs >= n:
                break
            bt = _t(0.35)
            x = np.sin(2 * np.pi * ch[0] * bt) * _env(len(bt), 0.004, 0.09)
            out[bs:bs + len(x)] += (x[: n - bs] * 0.35).astype(np.float32)
    for st in np.arange(beat / 2, total, beat):  # quiet clock tick on off-beats
        i = int(st * SR)
        x = sfx_tick()[: n - i]
        out[i:i + len(x)] += x * 0.25
    return out


def edge_voice(text, voice="en-US-ChristopherNeural", rate="-5%", pitch="-2Hz"):
    """Free Microsoft Edge neural voice (edge-tts). Returns a cached mp3 path for Line(audio=...)."""
    import hashlib
    import subprocess
    key = hashlib.sha1(f"{voice}|{rate}|{pitch}|{text}".encode()).hexdigest()[:16]
    d = os.path.join(ROOT, "cache", "edge")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f"{key}.mp3")
    if not (os.path.exists(path) and os.path.getsize(path) > 1000):
        cmd = ["edge-tts", "--voice", voice, f"--rate={rate}", f"--pitch={pitch}", "--text", text,
               "--write-media", path]
        proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
        if proxy:
            cmd[1:1] = ["--proxy", proxy]
        import time
        for k in range(8):  # the service is occasionally flaky: retry with backoff
            subprocess.run(cmd, capture_output=True)
            if os.path.exists(path) and os.path.getsize(path) > 1000:
                break
            time.sleep(1.5 * (k + 1))
        else:
            raise RuntimeError(f"edge-tts failed for: {text}")
    return path


def creature_voice(text, voice="am_echo", speed=0.8):
    """The kid's own voice, stolen: slowed whisper, doubled an octave-ish down, with a tight echo."""
    import hashlib
    import subprocess
    import soundfile as sf
    key = hashlib.sha1(f"creature|{voice}|{speed}|{text}".encode()).hexdigest()[:16]
    d = os.path.join(ROOT, "cache", "creature")
    os.makedirs(d, exist_ok=True)
    out = os.path.join(d, f"{key}.wav")
    if not os.path.exists(out):
        raw = os.path.join(d, f"{key}_raw.wav")
        sf.write(raw, tts(text, voice, speed), SR)
        fc = (f"[0:a]asplit=2[a][b];[b]asetrate={SR}*0.72,aresample={SR},atempo=1.38,volume=0.75[lo];"
              f"[a][lo]amix=inputs=2:normalize=0,aecho=0.8:0.6:45|90:0.35|0.2,highpass=f=90,"
              f"tremolo=f=9:d=0.25[o]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-filter_complex", fc, "-map", "[o]", out],
                       check=True)
    return out


# ------------------------------------------------------------------ outback / war kit (Emu War v2)
def _bp(x, lo, hi, order=2):
    from scipy.signal import butter, sosfilt
    sos = butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return sosfilt(sos, x).astype(np.float32)


def _lpf(x, f, order=2):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x).astype(np.float32)


def _room(x, decay=0.18, mix=0.25):
    """Cheap outdoor slap/reverb: a few decaying echoes."""
    y = x.copy()
    for k, (dl, g) in enumerate(((0.043, 0.5), (0.071, 0.35), (0.113, 0.25), (0.167, 0.15))):
        i = int(dl * SR)
        y[i:] += x[:-i] * g * mix * 4 * math.exp(-dl / decay)
    return y


def sfx_mg(d=1.0, rate=9.5, seed=0):
    """Lewis gun burst: per shot a sharp crack, a chesty thump and a mechanical clack, with outdoor slap."""
    n = int((d + 0.4) * SR)
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(seed)
    k = 0
    while k / rate < d:
        i = max(0, int((k / rate + rng.uniform(-0.004, 0.004)) * SR))
        crack = _bp(_noise(int(0.06 * SR), seed + k), 1200, 7000) * _env(int(0.06 * SR), 0.0005, 0.012)
        tt = _t(0.12)
        thump = np.sin(2 * np.pi * np.cumsum(160 * np.exp(-tt * 40) + 55) / SR) * _env(len(tt), 0.0008, 0.035)
        clack = _bp(_noise(int(0.03 * SR), seed + 100 + k), 2500, 5000) * _env(int(0.03 * SR), 0.0005, 0.006)
        seg = np.zeros(int(0.12 * SR), np.float32)
        seg[:len(crack)] += crack * 1.6
        seg += thump * 1.0
        j = int(0.045 * SR)
        seg[j:j + len(clack)] += clack * 0.5
        seg *= rng.uniform(0.85, 1.0)
        L = max(0, min(len(seg), n - i))
        out[i:i + L] += seg[:L]
        k += 1
    out = _room(out, 0.2, 0.3)
    return (out / (np.max(np.abs(out)) + 1e-9) * 0.9).astype(np.float32)


def sfx_engine(d=6.0):
    """1930s truck: lumpy low-rev four-cylinder rumble with gear whine and road rattle."""
    t = _t(d)
    rpm = 22 + 6 * np.minimum(1, t / 1.5)
    ph = 2 * np.pi * np.cumsum(rpm) / SR
    lump = np.sign(np.sin(ph)) * 0.5 + np.sin(ph * 2) * 0.3 + np.sin(ph * 0.5) * 0.25
    body = _lpf(lump.astype(np.float32), 260)
    rattle = _bp(_noise(len(t), 7), 900, 3000) * (0.08 + 0.06 * np.abs(np.sin(ph * 0.25)))
    whine = np.sin(2 * np.pi * np.cumsum(rpm * 14) / SR) * 0.03
    x = body + rattle + whine
    fade = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.8)
    return (x * fade / (np.max(np.abs(x)) + 1e-9) * 0.8).astype(np.float32)


def sfx_wind(d=14.0):
    """Outback ambience: soft gusty wind and a couple of far-off birds."""
    t = _t(d)
    nz = _noise(len(t), 33)
    gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.13 * t) * np.sin(2 * np.pi * 0.051 * t + 1)
    w = _bp(nz, 180, 1100) * gust
    birds = np.zeros(len(t), np.float32)
    for tc in (2.1, 2.35, 7.8, 8.0, 11.4):
        i = int(tc * SR)
        tt = _t(0.14)
        chirp = np.sin(2 * np.pi * np.cumsum(2600 + 900 * np.sin(tt * 60)) / SR) * _env(len(tt), 0.01, 0.05)
        birds[i:i + len(tt)] += chirp[:max(0, len(t) - i)] * 0.12
    x = w + birds
    fade = np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 1.0)
    return (x * fade / (np.max(np.abs(x)) + 1e-9) * 0.6).astype(np.float32)


def sfx_emu():
    """Emus make a deep drumming/booming sound: three low thrums."""
    out = np.zeros(int(1.3 * SR), np.float32)
    for k, st in enumerate((0.0, 0.33, 0.66)):
        tt = _t(0.4)
        f = 62 - k * 4
        thr = np.sin(2 * np.pi * f * tt) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt)) * _env(len(tt), 0.03, 0.15)
        i = int(st * SR)
        out[i:i + len(tt)] += thr
    out += _lpf(_noise(len(out), 4), 200) * 0.05
    return (out / (np.max(np.abs(out)) + 1e-9) * 0.9).astype(np.float32)


def sfx_shells(n=9, seed=2):
    """Brass casings tinkling onto dirt."""
    rng = np.random.default_rng(seed)
    out = np.zeros(int(1.4 * SR), np.float32)
    for k in range(n):
        tt = _t(0.25)
        f = rng.uniform(3200, 5200)
        ping = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt)) * _env(len(tt), 0.0005, 0.04)
        i = int((k * 0.11 + rng.uniform(0, 0.05)) * SR)
        out[i:i + len(tt)] += ping * rng.uniform(0.4, 1.0)
    return (out / (np.max(np.abs(out)) + 1e-9) * 0.7).astype(np.float32)


def sfx_jam():
    """Dry fire: a hollow metallic click... then another one."""
    out = np.zeros(int(0.8 * SR), np.float32)
    for st in (0.0, 0.42):
        c = _bp(_noise(int(0.05 * SR), int(st * 10) + 9), 1800, 6000) * _env(int(0.05 * SR), 0.0003, 0.008)
        tt = _t(0.05)
        body = np.sin(2 * np.pi * 900 * tt) * _env(len(tt), 0.0003, 0.012) * 0.4
        i = int(st * SR)
        out[i:i + len(c)] += c + body
    return (out / (np.max(np.abs(out)) + 1e-9) * 0.9).astype(np.float32)


SFX.update({"mg1": lambda: sfx_mg(1.0, seed=1), "mg2": lambda: sfx_mg(2.0, seed=2), "mg05": lambda: sfx_mg(0.5, seed=3),
            "engine": lambda: sfx_engine(6.0), "wind": lambda: sfx_wind(14.0), "emu": sfx_emu,
            "shells": sfx_shells, "jam": sfx_jam})


# ------------------------------------------------------------------ disaster kit (Earth Stops)
def _norm(x, peak=0.9):
    return (x / (np.max(np.abs(x)) + 1e-9) * peak).astype(np.float32)


def sfx_boom(d=3.0):
    """Planet-sized stop: sub drop + cracking impact + long debris rumble tail."""
    t = _t(d)
    sub = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 2.2) + 26) / SR) * np.exp(-t * 1.1)
    crack = _bp(_noise(len(t), 41), 600, 6000) * np.exp(-t * 18)
    rum = _lpf(_noise(len(t), 42), 160, 4) * np.exp(-t * 0.9) * 2.5
    grit = _bp(_noise(len(t), 43), 1500, 5000) * np.exp(-t * 3) * (0.5 + 0.5 * np.sin(t * 90) ** 2) * 0.3
    return _norm(_room(sub * 1.2 + crack * 0.7 + rum + grit, 0.4, 0.35))


def sfx_scratch():
    """Record scratch: fast back-and-forth pitch sweeps on a noisy tone."""
    t = _t(0.55)
    sp = np.sin(2 * np.pi * 5.5 * t) * 1600 + 1400
    tone = np.sign(np.sin(2 * np.pi * np.cumsum(sp) / SR)) * 0.3 + _bp(_noise(len(t), 44), 1000, 5000) * 0.6
    return _norm(tone * _env(len(t), 0.003, 0.12), 0.7)


def sfx_rewind(d=1.2):
    """Tape rewind: rising warbly chirps."""
    t = _t(d)
    f = 500 + 2600 * (t / d) ** 1.5
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.15 * np.sin(2 * np.pi * 37 * t))) / SR)
    x = x * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 14 * t)))
    return _norm(x * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.1), 0.45)


def sfx_gale(d=6.0):
    """Supersonic wind: a sonic-boom double crack, then a roaring, howling wall of air."""
    t = _t(d)
    nz = _noise(len(t), 45)
    roar = _lpf(nz, 700, 4) * 2.2 + _bp(nz, 700, 2500) * 0.6
    howl = np.sin(2 * np.pi * np.cumsum(380 + 120 * np.sin(2 * np.pi * 0.7 * t)) / SR) * 0.08
    gust = 0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * t) * np.sin(2 * np.pi * 0.37 * t)
    x = (roar + howl) * gust * np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 1.0)
    for k, tc in enumerate((0.0, 0.11)):  # N-wave double crack
        i = int(tc * SR)
        c = _bp(_noise(int(0.08 * SR), 46 + k), 200, 8000) * _env(int(0.08 * SR), 0.0003, 0.02) * 3
        x[i:i + len(c)] += c
    return _norm(x)


def sfx_crash():
    """Car/metal crash: heavy thud, crunching metal, glass."""
    t = _t(1.4)
    thud = np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 12) + 40) / SR) * _env(len(t), 0.001, 0.18)
    metal = sum(np.sin(2 * np.pi * f * t + k) for k, f in enumerate((523, 811, 1187, 1733))) / 4
    metal = metal * _bp(_noise(len(t), 47), 300, 4000) * _env(len(t), 0.002, 0.35) * 2.0
    out = thud * 1.2 + metal
    g = sfx_glass()
    i = int(0.05 * SR)
    out[i:i + len(g)] += g[:len(out) - i] * 0.6
    return _norm(_room(out, 0.25, 0.3))


def sfx_surge(d=6.0):
    """Mega-wave: deep growing water roar with hiss of spray."""
    t = _t(d)
    nz = _noise(len(t), 48)
    body = _lpf(nz, 300, 4) * 3.0
    hiss = _bp(nz, 2500, 9000) * 0.35
    swell = np.minimum(1, (t / d) * 1.4) ** 1.5
    return _norm((body + hiss * swell) * swell * np.minimum(1, (d - t) / 0.6))


def sfx_riser(d=3.0):
    """Tension riser: rising detuned tones + noise swell, cut dead at the end."""
    t = _t(d)
    f = 110 * 2 ** (2.2 * t / d)
    x = sum(np.sin(2 * np.pi * np.cumsum(f * r) / SR) for r in (1.0, 1.007, 1.5, 2.003)) / 4
    nz = _bp(_noise(len(t), 49), 2000, 7000) * (t / d) ** 2 * 0.4
    return _norm((x + nz) * (t / d) ** 1.6, 0.7)


def sfx_whoosh_big():
    """Body launched past the camera: doppler whoosh with a low push."""
    t = _t(0.9)
    nz = _noise(len(t), 50)
    w = _bp(nz, 300, 3000) * np.sin(np.pi * t / 0.9) ** 3
    low = np.sin(2 * np.pi * np.cumsum(140 - 80 * t) / SR) * np.sin(np.pi * t / 0.9) ** 2 * 0.4
    return _norm(w + low)


def sfx_polar(d=10.0):
    """Polar plateau: thin high wind, flag flutter."""
    t = _t(d)
    nz = _noise(len(t), 51)
    w = _bp(nz, 400, 2200) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.21 * t))
    flap = _bp(_noise(len(t), 52), 150, 600) * (np.sin(2 * np.pi * 7 * t) > 0.6) * 0.5
    return _norm((w + flap) * np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 1.0), 0.6)


def sfx_city(d=10.0):
    """Morning city: distant traffic hum + birds."""
    t = _t(d)
    hum = _lpf(_noise(len(t), 53), 400, 2) * 1.5
    birds = np.zeros(len(t), np.float32)
    for tc in (0.8, 1.0, 3.6, 5.2, 5.35, 8.1):
        i = int(tc * SR)
        tt = _t(0.12)
        ch = np.sin(2 * np.pi * np.cumsum(3200 + 1200 * np.sin(tt * 80)) / SR) * _env(len(tt), 0.01, 0.04)
        birds[i:i + len(tt)] += ch[:max(0, len(t) - i)] * 0.25
    return _norm((hum + birds) * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5), 0.5)


SFX.update({"boom": sfx_boom, "scratch": sfx_scratch, "rewind": sfx_rewind, "gale": sfx_gale, "crash": sfx_crash,
            "surge": sfx_surge, "riser": sfx_riser, "whooshbig": sfx_whoosh_big, "polar": sfx_polar,
            "city": sfx_city})


def music_epic(total, bpm=80, seed=0):
    """Original cinematic documentary bed: low string drone in D minor, soft pulse, taiko hits every 2 bars."""
    t = _t(total)
    beat = 60.0 / bpm
    prog = [(73.42, 87.31, 110.0), (58.27, 87.31, 116.54), (65.41, 98.0, 130.81), (55.0, 82.41, 110.0)]
    out = np.zeros(len(t), np.float32)
    bar = beat * 4
    for k in range(int(total / bar) + 1):
        a, b = int(k * bar * SR), min(len(t), int((k + 1) * bar * SR) + int(0.3 * SR))
        if a >= len(t):
            break
        tt = _t((b - a) / SR)
        ch = prog[k % 4]
        pad = sum(np.sin(2 * np.pi * f * d * tt) for f in ch for d in (1.0, 1.004)) / 6
        env = np.minimum(1, tt / 0.6) * np.minimum(1, ((b - a) / SR - tt) / 0.5)
        out[a:b] += (pad * env * 0.5).astype(np.float32)
        for q in range(4):  # soft eighth pulse on the root
            i = a + int(q * beat * SR)
            pt = _t(0.25)
            p = np.sin(2 * np.pi * ch[0] * 2 * pt) * _env(len(pt), 0.005, 0.12) * 0.25
            out[i:i + len(pt)] += p[:max(0, len(t) - i)]
        if k % 2 == 0:  # taiko
            tk = _t(0.8)
            hit = np.sin(2 * np.pi * np.cumsum(95 * np.exp(-tk * 9) + 48) / SR) * _env(len(tk), 0.002, 0.25)
            out[a:a + len(tk)] += hit[:max(0, len(t) - a)] * 0.7
    out = _lpf(out, 2500)
    return _norm(out * np.minimum(1, t / 1.5) * np.minimum(1, (total - t) / 1.5), 0.8)
