"""Glow-up episode builder: voice timeline -> captions + lip-sync -> parallel cairo frames -> mix -> mp4."""
import math
import multiprocessing as mp
import os
import re
import shutil
import subprocess
import sys

import cairo
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import audio as A  # noqa: E402

FPS = 30
W, H = 1080, 1920


def ensure_fonts():
    """The caption fonts live in assets/fonts; install them for fontconfig if this machine lacks them."""
    dst = os.path.expanduser("~/.fonts")
    src = os.path.join(ROOT, "assets", "fonts")
    need = [f for f in os.listdir(src) if not os.path.exists(os.path.join(dst, f))]
    if need:
        os.makedirs(dst, exist_ok=True)
        for f in need:
            shutil.copy(os.path.join(src, f), dst)
        subprocess.run(["fc-cache", "-f"], capture_output=True)


# ------------------------------------------------------------------ music
def music_bounce(total, bpm=104, seed=0):
    """Original upbeat major-key bounce: kick/clap, round bass, plucked chord stabs (I-V-vi-IV in C)."""
    beat = 60 / bpm
    n = int(total * A.SR) + A.SR
    out = np.zeros(n, np.float32)

    def put(x, at, g):
        i = int(at * A.SR)
        if i >= n:
            return
        x = x[: n - i]
        out[i:i + len(x)] += (x * g).astype(np.float32)

    def kick():
        t = A._t(0.28)
        f = 50 + 90 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / A.SR) * np.exp(-t * 11)

    def clap(s):
        x = A._noise(int(0.12 * A.SR), s)
        x = np.convolve(x, [1, -0.9], "same")
        return x * A._env(len(x), 0.001, 0.05)

    K, chords = kick(), [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]
    bassn = [65.4, 49.0, 55.0, 43.7]
    mel = [784, 0, 659, 0, 698, 659, 587, 0, 587, 0, 523, 0, 587, 659, 0, 0]
    t, i = 0.0, 0
    eighth = beat / 2
    while t < total:
        bar = (i // 8) % 4
        if i % 2 == 0:
            put(K, t, 0.75 if i % 4 == 0 else 0.0)
        if i % 4 == 2:
            put(clap(i), t, 0.22)
        if i % 2 == 1:
            sh = A._noise(int(0.03 * A.SR), i) * A._env(int(0.03 * A.SR), 0.001, 0.01)
            put(np.convolve(sh, [1, -1], "same"), t, 0.06)
        if i % 8 in (0, 3, 6):
            put(A._pluck(bassn[bar], eighth * 1.7, 0.25), t, 0.6)
        if i % 4 in (1, 3):
            for f in chords[bar]:
                put(A._pluck(f * 2, eighth * 0.9, 0.5), t, 0.07)
        if (i // 32) % 2 == 1:
            m = mel[i % 16]
            if m:
                put(A._pluck(m, eighth * 1.3, 0.6), t, 0.09)
        i += 1
        t += eighth
    return out[: int(total * A.SR)]


# ------------------------------------------------------------------ extra SFX
def sfx_swish():
    n = int(0.22 * A.SR)
    t = np.arange(n) / A.SR
    x = A._noise(n, 5)
    x = np.convolve(x, np.ones(6) / 6, "same")
    e = np.sin(np.pi * np.clip(t / 0.22, 0, 1)) ** 2
    return (x * e * 0.6).astype(np.float32)


def sfx_thump():
    t = A._t(0.35)
    f = 40 + 80 * np.exp(-t * 25)
    return (np.sin(2 * np.pi * np.cumsum(f) / A.SR) * np.exp(-t * 9) * 0.9).astype(np.float32)


def sfx_bark(seed=0):
    """Cartoon dog bark: two quick formant-filtered noisy 'wuff' bursts with a pitch drop."""
    out = []
    for k, (f0, d) in enumerate(((520, 0.16), (470, 0.2))):
        t = A._t(d)
        f = f0 * np.exp(-t * 4)
        tone = np.sign(np.sin(2 * np.pi * np.cumsum(f) / A.SR)) * 0.5 + np.sin(2 * np.pi * np.cumsum(f * 2) / A.SR) * 0.3
        nz = A._noise(len(t), seed + k) * 0.4
        x = (tone + nz) * A._env(len(t), 0.004, d * 0.5)
        x = np.convolve(x, np.ones(3) / 3, "same")
        out += [x, np.zeros(int(0.07 * A.SR))]
    return (np.concatenate(out) * 0.8).astype(np.float32)


def sfx_growl(d=1.4):
    t = A._t(d)
    nz = np.convolve(A._noise(len(t), 77), np.ones(30) / 30, "same") * 8
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 23 * t) * np.sin(2 * np.pi * 3 * t)
    tone = np.sin(2 * np.pi * np.cumsum(90 + 15 * np.sin(2 * np.pi * 5 * t)) / A.SR)
    e = np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.3)
    return ((nz * 0.6 + tone * 0.4) * am * e * 0.8).astype(np.float32)


def sfx_pant(d=2.0, rate=4.0):
    t = A._t(d)
    nz = np.convolve(A._noise(len(t), 31), np.ones(8) / 8, "same")
    e = np.clip(np.sin(2 * np.pi * rate * t), 0, 1) ** 2
    return (nz * e * 0.5).astype(np.float32)


A.SFX.update({"swish": sfx_swish, "thump": sfx_thump, "bark": sfx_bark, "growl": sfx_growl, "pant": sfx_pant})


# ------------------------------------------------------------------ timeline
class Timeline:
    def __init__(self, ep):
        self.ep = ep
        self.starts, self.ends, self.clips, self.envs, self.chunks = [], [], [], [], []
        t = ep.lead_in
        for i, ln in enumerate(ep.lines):
            t += ln.get("gap", ep.gap)
            path = A.edge_voice(ln["text"], voice=ep.voice, rate=ln.get("rate", ep.rate), pitch=ep.pitch)
            x = A.load_voice(path, tempo=ep.tempo)
            self.starts.append(t)
            self.clips.append(x)
            self.envs.append(A.envelope(x, FPS))
            d = len(x) / A.SR
            self.ends.append(t + d)
            shown = ln.get("cap", ln["text"])
            wt = A.word_times(shown, np.zeros(int(d * A.SR) + 1, np.float32))
            self.chunks.extend(self._chunk(wt, t, getattr(ep, "cap_words", 3)))
            t += d
        self.total = t + ep.tail

    @staticmethod
    def _chunk(wt, t0, maxw=3):
        out, cur = [], []
        for w, a, b in wt:
            cur.append((w, a, b))
            if len(cur) >= maxw or re.search(r"[.,!?…:]$", w):
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
        return [([w for w, _, _ in c], t0 + c[0][1], t0 + c[-1][2]) for c in out]

    def s(self, i):
        return self.starts[i]

    def e(self, i):
        return self.ends[i]

    def p(self, i, t):
        """progress 0..1 through line i."""
        return max(0.0, min(1.0, (t - self.starts[i]) / max(1e-6, self.ends[i] - self.starts[i])))

    def line_at(self, t):
        k = 0
        for i, s in enumerate(self.starts):
            if t >= s - 0.05:
                k = i
        return k

    def mouth(self, t):
        for i, (s, e) in enumerate(zip(self.starts, self.ends)):
            if s <= t < e:
                f = int((t - s) * FPS)
                env = self.envs[i]
                return float(env[min(f, len(env) - 1)])
        return 0.0

    def caption(self, t):
        for k, (words, a, b) in enumerate(self.chunks):
            nxt = self.chunks[k + 1][1] if k + 1 < len(self.chunks) else b + 0.6
            end = min(nxt, b + 0.6)
            if a - 0.04 <= t < end:
                return words, (t - a) / 0.14
        return None, 0


# ------------------------------------------------------------------ render
_EP = None
_TL = None


def _frame(i):
    t = i / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    _EP.draw(ctx, t, _TL)
    # zoom punch on shot cuts: the new shot lands 10% big and settles in ~0.2 s
    L = _TL.line_at(t)
    cut_t = _TL.s(L) - 0.05
    if L in getattr(_EP, "cuts", ()) and 0 <= t - cut_t < 0.2:
        k = (t - cut_t) / 0.2
        z = 1 + 0.10 * (1 - k) ** 2
        s2 = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        c2 = cairo.Context(s2)
        c2.translate(W / 2, H / 2)
        c2.scale(z, z)
        c2.translate(-W / 2, -H / 2)
        c2.set_source_surface(surf, 0, 0)
        c2.paint()
        surf = s2
    surf.flush()
    buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H, surf.get_stride() // 4, 4)[:, :W, :3]
    return buf[:, :, ::-1].tobytes()  # BGRA -> RGB


def build(ep, out_dir, preview=None):
    """preview: list of times -> write a contact sheet only."""
    global _EP, _TL
    ensure_fonts()
    _EP = ep
    _TL = Timeline(ep)
    os.makedirs(out_dir, exist_ok=True)
    print(f"timeline: {len(ep.lines)} lines, {_TL.total:.1f} s", flush=True)
    if preview:
        tiles = []
        for t in preview:
            surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
            ep.draw(cairo.Context(surf), t, _TL)
            tiles.append(surf)
        cols = min(6, len(tiles))
        rows = math.ceil(len(tiles) / cols)
        sheet = cairo.ImageSurface(cairo.FORMAT_RGB24, cols * W // 3, rows * H // 3)
        c = cairo.Context(sheet)
        for k, s in enumerate(tiles):
            c.save()
            c.translate((k % cols) * W // 3, (k // cols) * H // 3)
            c.scale(1 / 3, 1 / 3)
            c.set_source_surface(s, 0, 0)
            c.paint()
            c.restore()
        p = os.path.join(out_dir, "preview.png")
        sheet.write_to_png(p)
        return p

    # audio
    voice = [(s, x) for s, x in zip(_TL.starts, _TL.clips)]
    music = music_bounce(_TL.total + 1, bpm=getattr(ep, "bpm", 104))
    ev = list(ep.sfx(_TL))
    for L in sorted(getattr(ep, "cuts", ())):  # every cut lands with a swish + sub thump
        ev += [(_TL.s(L) - 0.12, "swish", 0.45), (_TL.s(L) - 0.05, "thump", 0.5)]
    sg = getattr(ep, "sfx_gain", 1.0)
    loud = getattr(ep, "sfx_caps", {})
    ev = [(t0, nm, min(v * sg, loud.get(nm, 9.0))) for t0, nm, v in ev]
    wav = A.mix(_TL.total, voice, ev, music=music, music_gain=ep.music_gain, duck=0.6)
    wpath = os.path.join(out_dir, "mix.wav")
    sf.write(wpath, wav, A.SR)

    final = os.path.join(out_dir, f"{ep.slug}.mp4")
    lufs = getattr(ep, "lufs", -14)
    if os.environ.get("AUDIO_ONLY") and os.path.exists(final):   # keep the frames, just remix the sound
        tmp = final + ".tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", final, "-i", wpath, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-af", f"loudnorm=I={lufs}:TP=-2:LRA=9", "-c:a", "aac", "-b:a", "192k",
                        "-ar", "48000", "-shortest", "-movflags", "+faststart", tmp], check=True)
        os.replace(tmp, final)
        print(f"remixed -> {final}", flush=True)
        return final
    n = int(_TL.total * FPS)
    vpath = os.path.join(out_dir, "video.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                           "-pix_fmt", "yuv420p", vpath], stdin=subprocess.PIPE)
    ctx = mp.get_context("fork")
    with ctx.Pool(os.cpu_count()) as pool:
        for k, b in enumerate(pool.imap(_frame, range(n), chunksize=4)):
            ff.stdin.write(b)
            if k % 150 == 0:
                print(f"  frame {k}/{n}", flush=True)
    ff.stdin.close()
    ff.wait()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vpath, "-i", wpath, "-c:v", "copy",
                    "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", final], check=True)
    os.remove(vpath)
    print(f"done -> {final}", flush=True)
    return final
