"""What If the Earth Stopped Spinning for 1 Second? - FILM version.

Hook: flash-forward (you, flying through a dust-filled city with a car tumbling beside you), then "let's rewind".
Six camera-driven shots through new Blender sets (engine3d/sets_earth.py): space, sunrise rooftop, street in
the supersonic wind, a coastal town under a mega-wave, the South Pole. Characters are 2D puppets on the IK rig
(cast.py), lit to match each shot and masked by 3D depth. Facts: sources.md."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)

import cairo  # noqa: E402

from cast import YOU, PED1, PED2, REST, HOLD_MUG, SIP, HANDS_UP, FLAIL, THINK, SHRUG, POINT  # noqa: E402
from script import LINES as TEXT, VOICE, RATE  # noqa: E402
from engine.audio import edge_voice  # noqa: E402
from engine.core import pulse, EASES, clamp, hexc  # noqa: E402
from engine.filmplan import FilmScene  # noqa: E402
from engine.film import composite_character  # noqa: E402
from engine.render import Episode, N, label  # noqa: E402
from engine.text import text_center  # noqa: E402

M = "sets_earth"


# ---------------------------------------------------------------- helpers
def line_idx(f):
    k = 0
    for i, ln in enumerate(f.scene.lines):
        if f.t >= ln.start - 0.05:
            k = i
    return k


def ex(f, name):
    return f.scene.exprs[name][line_idx(f)]


def K(t, loc, tgt, lens=24, linear=False):
    k = {"t": float(t), "loc": list(loc), "target": list(tgt), "lens": lens}
    if linear:
        k["linear"] = True
    return k


def hold(keys, t):
    k = dict(keys[-1])
    k["t"] = float(t)
    k.pop("linear", None)
    keys.append(k)
    return keys


def go(keys, t, loc, tgt, lens):
    keys.append(K(t, loc, tgt, lens))
    return keys


def shadow(c, x, y, s, w=95, a=0.35):
    c.save()
    c.translate(x, y + 3)
    c.scale(w * s, 16 * s)
    c.arc(0, 0, 1, 0, 2 * math.pi)
    c.restore()
    c.set_source_rgba(0.05, 0.03, 0.02, a)
    c.fill()


def mug(c, x, y, s, tilt=0.0, spill=0.0):
    """Orange coffee mug (held at x, y = the hand)."""
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(s, s)
    c.rectangle(-26, -48, 52, 62)
    c.set_source_rgb(*hexc("#f4f1ea"))
    c.fill_preserve()
    c.set_source_rgb(0.08, 0.08, 0.08)
    c.set_line_width(6)
    c.stroke()
    c.arc(30, -18, 14, -1.4, 1.4)
    c.stroke()
    c.rectangle(-22, -44, 44, 9)
    c.set_source_rgb(*hexc("#5a3417"))
    c.fill()
    if spill > 0:  # coffee flying out of the mug
        for j in range(7):
            q = spill * (0.6 + j * 0.1)
            c.arc(-10 + j * 6 - q * 160, -60 - q * (40 + j * 22) + q * q * 90, 9 - j * 0.8, 0, 2 * math.pi)
            c.set_source_rgba(0.35, 0.2, 0.08, max(0.0, 1 - spill * 0.8))
            c.fill()
    c.restore()


class Stage:
    """Collects puppets for one frame and draws them far-to-near, lit to the shot and masked by 3D depth."""

    def __init__(self, f):
        self.f, self.items = f, []

    def _add(self, anchor, fn, depth=None):
        sh = self.f.scene.shot
        d = sh.depth(anchor, self.f.gt) if depth is None else depth
        x, y, s = sh.anchor(anchor, self.f.gt)
        self.items.append((d, fn, y, s * 560))

    def person(self, ch, anchor, spin=0.0, shadow_a=0.35, extra=None, **pose):
        def draw():
            x, y, s = self.f.scene.shot.anchor(anchor, self.f.gt)
            c = self.f.ctx
            if shadow_a:
                shadow(c, x, y, s, a=shadow_a)
            p = dict(x=x, y=y, s=s, idle=0, blink=0)
            p.update(pose)
            if spin:  # tumbling through the air: rotate the whole puppet around its middle
                c.save()
                cy = y - 260 * s
                c.translate(x, cy)
                c.rotate(spin)
                c.translate(-x, -cy)
            self.f.char(ch, p)
            if extra:
                extra(x, y, s)
            if spin:
                c.restore()
        self._add(anchor, draw)

    def draw(self):
        sh = self.f.scene.shot
        for d, fn, fy, hgt in sorted(self.items, key=lambda it: -it[0]):
            composite_character(self.f.ctx, sh, self.f.gt, d, fn, self.f.scene.light, fy, hgt)


def ov(f, tint=None, a=0.0, vig=0.45):
    c = f.ctx
    g = cairo.RadialGradient(540, 960, 520, 540, 960, 1300)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.02, 0.02, 0.04, vig)
    c.rectangle(0, 0, 1080, 1920)
    c.set_source(g)
    c.fill()
    if tint and a:
        c.rectangle(0, 0, 1080, 1920)
        c.set_source_rgba(*tint, a)
        c.fill()


def card(c, p, x, y, w, h):
    s = EASES["back"](clamp(p))
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rectangle(-w / 2, -h / 2, w, h)
    c.set_source_rgba(0.05, 0.05, 0.07, 0.88)
    c.fill_preserve()
    c.set_source_rgb(1, 1, 1)
    c.set_line_width(6)
    c.stroke()
    c.restore()
    return s


def streaks(c, t, amount, seed=0, col=(1, 1, 1)):
    """Wind/speed lines racing left -> right."""
    if amount <= 0:
        return
    for i in range(26):
        yy = (i * 173 + seed * 61) % 1920
        ph = (t * (2.6 + (i % 5) * 0.35) + i * 0.37) % 1.0
        x0 = -400 + ph * 1900
        ln = 180 + (i % 4) * 90
        c.move_to(x0, yy)
        c.line_to(x0 + ln, yy)
        c.set_source_rgba(*col, 0.22 * amount)
        c.set_line_width(3 + (i % 3) * 2)
        c.stroke()


def flying_junk(c, t, amount):
    """Signs, papers, leaves and roof panels tumbling through the wind (keeps the street alive)."""
    if amount <= 0 or t < 0:
        return
    cols = [(0.9, 0.9, 0.85), (0.85, 0.2, 0.15), (0.2, 0.45, 0.15), (0.95, 0.75, 0.1), (0.5, 0.52, 0.55)]
    for i in range(22):
        sp = 900 + (i % 5) * 260
        ph = (t * sp / 1500 + i * 0.29) % 1.0
        x = -200 + ph * 1500
        y = 300 + (i * 157) % 1300 + math.sin(t * 4 + i) * 60 - ph * 160
        sz = 14 + (i % 4) * 16
        c.save()
        c.translate(x, y)
        c.rotate(t * (5 + i % 4) + i)
        c.rectangle(-sz, -sz * 0.55, sz * 2, sz * 1.1)
        c.set_source_rgba(*cols[i % 5], 0.95 * amount)
        c.fill_preserve()
        c.set_source_rgba(0.05, 0.05, 0.05, 0.8 * amount)
        c.set_line_width(3)
        c.stroke()
        c.restore()


def dust(c, t, amount, seed=0):
    """Blowing dust specks."""
    if amount <= 0:
        return
    for i in range(70):
        ph = (t * (0.9 + (i % 7) * 0.2) + i * 0.13 + seed) % 1.0
        x = -100 + ph * 1300
        y = (i * 211 + seed * 97) % 1920 + math.sin(t * 3 + i) * 30
        c.arc(x, y, 2 + (i % 4), 0, 2 * math.pi)
        c.set_source_rgba(0.55, 0.42, 0.3, 0.5 * amount)
        c.fill()


# ================================================================= SHOT A: flash-forward (lines 0-1)
FLY_V = 22.0  # stylised speed (m/s) so the city reads as it whips past


def fly_x(t, t_end):
    return 30 + FLY_V * min(t, t_end)


def a_end(T):
    return T.line(1)[0] - 0.1


def camA(T):
    te = a_end(T)
    k = []
    n = int(te / 0.5) + 1
    for i in range(n + 1):
        tt = min(te, i * 0.5)
        x = fly_x(tt, te)
        k.append(K(tt, (x - 1.0, -27.2, 24.7), (x + 0.4, -20.0, 24.2), 26, linear=True))
    hold(k, T.dur + 1)
    return k


def anchorsA(T):
    te = a_end(T)
    ks = [[i * 0.25, fly_x(i * 0.25, te), -22.0, 23.6 + 0.4 * math.sin(i * 0.25 * 3)] for i in range(int((T.dur + 1) / 0.25) + 2)]
    return {"you": {"keys": ks, "h": 1.75, "linear": True}}


def moveA(T):
    te = a_end(T)
    out = {}
    offs = {"deb1": (5.5, -14.0, 26.5, 1.6), "deb2": (-3.0, -19.0, 22.2, 2.6), "deb3": (2.6, -11.0, 29.0, -1.4),
            "deb4": (11.0, -8.0, 27.0, 0.9)}
    for n, (dx, y, z, spin) in offs.items():
        ks = []
        for i in range(int((T.dur + 1) / 0.25) + 2):
            tt = min(te, i * 0.25)
            x = fly_x(tt, te) + dx + tt * (0.8 if spin > 0 else -0.6)
            ks.append([i * 0.25, x, y, z - 0.3 * tt, tt * 40 * spin, tt * 55 * spin, tt * 25])
        out[n] = ks
    return out


def drawA(f):
    c, t, T = f.ctx, f.t, f.T
    f.scene.shot.draw_bg(c, f.gt)
    te = a_end(T)
    st = Stage(f)
    spin = -1.25 + 0.25 * math.sin(min(t, te) * 2.2)
    flap = math.sin(min(t, te) * 9) * 40
    pose = dict(FLAIL)
    pose["hand_f_at"] = (170, 470 + flap)
    pose["hand_b_at"] = (-170, 470 - flap)

    def coffee(x, y, s):
        mug(c, x + 280 * s, y - 380 * s, s * 0.9, tilt=min(t, te) * 3, spill=0.6)
    st.person(YOU, "you", spin=spin, shadow_a=0, expr=ex(f, "you"), face=1, extra=coffee, **pose)
    st.draw()
    dust(c, min(t, te), 1.0)
    streaks(c, min(t, te), 1.0, col=(1, 0.9, 0.8))


def ovA(f):
    c, t, T = f.ctx, f.t, f.T
    ov(f, (0.45, 0.25, 0.1), 0.12)
    t1 = T.line(1)[0]
    if t > t1 - 0.1:  # frozen frame + rewind
        q = f.r(t1 - 0.1, t1 + 0.1)
        c.rectangle(0, 0, 1080, 1920)
        c.set_source_rgba(0.1, 0.12, 0.2, 0.35 * q)
        c.fill()
        for i in range(9):  # VHS tracking lines
            yy = (i * 241 + t * 1900) % 1920
            c.rectangle(0, yy, 1080, 6 + (i % 3) * 5)
            c.set_source_rgba(1, 1, 1, 0.18 * q)
            c.fill()
        c.save()
        c.translate(540, 520)
        c.set_source_rgba(1, 1, 1, q)
        for dx in (-70, 10):
            c.move_to(dx + 60, -60)
            c.line_to(dx, 0)
            c.line_to(dx + 60, 60)
            c.close_path()
            c.fill()
        c.restore()
        text_center(c, "REWIND", 540, 690, 96, "#ffffff", stroke=10)
    else:
        tw = T.word(0, "one")
        label(c, "1 SECOND LATER", 540, 300, f.r(tw, tw + 0.2), size=84, color="#ffffff")


def shakeA(f):
    return dict(shake=7 if f.t < a_end(f.T) else 0)


# ================================================================= SHOT B: Earth from space (lines 2-3)
LAT = math.radians(12)
LON0 = math.radians(-92)


def earth_rot(T, t):
    return -10 + 50 * clamp(t / max(1e-6, T.dur))  # degrees, steady spin


def camB(T):
    ts, tt = T.word(0, "spinning"), T.word(1, "too")
    k = [K(0, (-13, -42, 4.0), (0, 0, 0.5), 35)]
    go(k, ts - 0.2, (-9, -30, 2.5), (0, 0, 0.3), 35)
    hold(k, T.line(0)[1] + 0.05)
    go(k, tt - 0.2, (-7.5, -24.5, 2.0), (0.4, 0, 0.6), 38)
    hold(k, T.dur + 1)
    return k


def moveB(T):
    ks = []
    for i in range(int((T.dur + 1) / 0.25) + 2):
        tt = i * 0.25
        ks.append([tt, 0, 0, 0, earth_rot(T, tt)])
    return {"earth": ks}


def anchorsB(T):
    ks = []
    for i in range(int((T.dur + 1) / 0.25) + 2):
        tt = i * 0.25
        lon = LON0 + math.radians(earth_rot(T, tt))
        r = 6.08
        ks.append([tt, r * math.cos(LAT) * math.cos(lon), r * math.cos(LAT) * math.sin(lon), r * math.sin(LAT)])
    return {"pin": {"keys": ks, "h": 0.4, "linear": True}}


def drawB(f):
    f.scene.shot.draw_bg(f.ctx, f.gt)


def ovB(f):
    c, t, T = f.ctx, f.t, f.T
    ov(f, vig=0.3)
    x, y, s = f.scene.shot.anchor("pin", f.gt)
    p = f.r(0.3, 0.7)
    if p > 0:  # map pin: YOU ARE HERE
        c.save()
        c.translate(x, y)
        sc = EASES["back"](clamp(p))
        c.scale(sc, sc)
        c.arc(0, 0, 14 + 6 * math.sin(t * 6), 0, 2 * math.pi)
        c.set_source_rgba(1, 0.48, 0.18, 0.5)
        c.fill()
        c.move_to(0, 0)
        c.curve_to(-40, -60, -40, -110, 0, -110)
        c.curve_to(40, -110, 40, -60, 0, 0)
        c.set_source_rgb(*hexc("#ff7a2f"))
        c.fill_preserve()
        c.set_source_rgb(0.05, 0.05, 0.05)
        c.set_line_width(5)
        c.stroke()
        c.arc(0, -78, 13, 0, 2 * math.pi)
        c.set_source_rgb(1, 1, 1)
        c.fill()
        c.restore()
        text_center(c, "YOU", x, y - 140 * sc, 60, "#ffffff", stroke=8)
    tk = T.word(0, "1,670")
    n = int(1670 * EASES["out"](f.r(tk - 0.1, tk + 0.6)))
    if t > tk - 0.1:
        text_center(c, f"{n:,} KM/H", 540, 330, 118, "#ffd23f", stroke=12)
        # curved spin arrow over the planet
        c.save()
        c.set_source_rgba(1, 1, 1, 0.85 * f.r(tk, tk + 0.3))
        c.set_line_width(10)
        a0 = 3.6 + (t * 0.8) % 0.4
        c.arc(540, 1060, 520, a0, a0 + 1.3)
        c.stroke()
        ex_ = 540 + 520 * math.cos(a0 + 1.3)
        ey = 1060 + 520 * math.sin(a0 + 1.3)
        c.translate(ex_, ey)
        c.rotate(a0 + 1.3 + math.pi / 2)
        c.move_to(0, 0)
        c.line_to(-26, -34)
        c.line_to(26, -34)
        c.close_path()
        c.fill()
        c.restore()


# ================================================================= SHOT C: the rooftop (lines 4-6)
YOU_ROOF = (2.0, 0.3, 30.03)


def camC(T):
    ta, tsec, tdont = T.word(0, "air"), T.word(1, "second"), T.word(2, "don't")
    k = [K(0, (0.4, -5.6, 32.0), (2.1, 1.6, 31.0), 24)]
    go(k, ta - 0.2, (0.9, -4.3, 31.75), (2.05, 1.2, 31.0), 24)
    hold(k, T.line(0)[1] + 0.05)
    go(k, tsec - 0.2, (1.45, -2.5, 31.5), (2.0, 0.7, 31.05), 28)  # slow ominous push
    hold(k, T.dur + 1)
    return k


def launch_t(T):
    return T.word(2, "don't") - 0.05


def anchorsC(T):
    tl = launch_t(T)
    x, y, z = YOU_ROOF
    return {"you": {"keys": [[0, x, y, z], [tl, x, y, z], [tl + 0.18, x + 6, y + 0.8, z + 1.6],
                             [tl + 0.6, x + 26, y + 3, z + 4.5], [T.dur + 1, x + 60, y + 6, z + 7]], "h": 1.75,
                    "linear": True}}


def moveC(T):
    tl = launch_t(T)
    props = {"table": ((2.2, 1.6, 30.5), 1.0), "chair1": ((1.0, 1.4, 30.45), 1.4), "chair2": ((3.4, 1.9, 30.45), -1.2),
             "tank": ((-4.5, 4.5, 32.5), 0.4), "ac1": ((-3.5, -4.5, 30.6), 0.7)}
    out = {}
    for i, (n, ((x, y, z), spin)) in enumerate(props.items()):
        d0 = tl - 0.04 + i * 0.03
        ks = [[0, x, y, z, 0, 0, 0], [d0, x, y, z, 0, 0, 0]]
        for j in range(1, 13):
            tt = j * 0.12
            ks.append([d0 + tt, x + 44 * tt ** 1.2, y + 1.5 * tt, z + 2.5 * tt, spin * 120 * tt, spin * 200 * tt,
                       60 * tt])
        ks.append([T.dur + 1] + ks[-1][1:])
        out[n] = ks
    return out


def drawC(f):
    c, t, T = f.ctx, f.t, f.T
    f.scene.shot.draw_bg(c, f.gt)
    k = line_idx(f)
    st = Stage(f)
    tl = launch_t(T)
    if t < tl:
        sip = k == 0 and T.word(0, "coffee") - 0.1 < t < T.word(0, "house")
        pose = SIP if sip else HOLD_MUG
        hand = pose["hand_f_at"]

        def coffee(x, y, s):
            mug(c, x + hand[0] * s + 14 * s, y - hand[1] * s + 22 * s, s * 0.62)
        st.person(YOU, "you", face=1, expr=ex(f, "you"), extra=coffee, look=0.0, **pose)
    else:
        q = f.r(tl, tl + 0.6)

        def coffee(x, y, s):
            mug(c, x + 260 * s, y - 420 * s, s * 0.62, tilt=q * 5, spill=q)
        st.person(YOU, "you", spin=-0.4 - q * 1.2, shadow_a=0, face=1, expr="shock", extra=coffee, **FLAIL)
    st.draw()
    if t > tl:
        streaks(c, t, f.r(tl, tl + 0.2) * (1 - f.r(tl + 1.0, tl + 1.6)))


def ovC(f):
    c, t, T = f.ctx, f.t, f.T
    k = line_idx(f)
    darken = 0.25 * f.r(T.line(1)[0], T.word(1, "second"))  # mood drops before the stop
    ov(f, (0.02, 0.02, 0.06), darken * (1 - f.r(launch_t(T), launch_t(T) + 0.1)))
    ts = T.word(2, "stops")
    flash = pulse(t, ts, 0.25)
    if flash > 0:
        c.rectangle(0, 0, 1080, 1920)
        c.set_source_rgba(1, 1, 1, 0.55 * flash)
        c.fill()
    if k == 2 and t > ts:
        label(c, "STOP.", 540, 320, f.r(ts, ts + 0.12), size=120, color="#ff3b30")


def shakeC(f):
    T = f.T
    ts, tl = T.word(2, "stops"), launch_t(T)
    return dict(shake=26 * pulse(f.t, ts, 0.5) + 12 * pulse(f.t, tl, 0.5))


# ================================================================= SHOT D: the street, supersonic wind (lines 7-9)
def wind_t(T):
    return T.word(1, "air") - 0.1


def camD(T):
    tb, ts, tf = T.word(0, "bullet"), T.word(1, "sound"), T.word(2, "flattened")
    k = [K(0, (-17, 110.0, 2.0), (10, 124, 3.0), 22)]
    go(k, tb - 0.2, (-14, 110.3, 1.7), (10, 124, 2.6), 22)
    hold(k, T.line(0)[1] + 0.05)
    go(k, ts - 0.2, (-13, 110.5, 1.6), (12, 123, 3.2), 21)
    hold(k, T.line(1)[1] + 0.05)
    go(k, tf - 0.2, (-11.5, 110.8, 1.5), (14, 123, 3.6), 20)
    hold(k, T.dur + 1)
    return k


def anchorsD(T):
    tw = wind_t(T)
    tfly = T.word(0, "fly")
    a = {"you": {"keys": [[0, -60, 140, 24], [tfly - 0.1, -60, 140, 24], [tfly + 1.4, 80, 140, 30],
                          [T.dur + 1, 120, 140, 31]], "h": 1.75, "linear": True}}
    for n, (x, y) in (("ped1", (-3.5, 113.6)), ("ped2", (6.0, 113.4))):
        d = 0.0 if n == "ped1" else 0.12
        a[n] = {"keys": [[0, x, y, 0.2], [tw + d, x, y, 0.2], [tw + d + 0.5, x + 9, y + 1.0, 2.8],
                         [tw + d + 1.4, x + 40, y + 3, 6.0], [T.dur + 1, x + 90, y + 4, 8.0]], "h": 1.75,
                "linear": True}
    return a


def moveD(T):
    tw = wind_t(T)
    objs = {"car1": ((-12, 117.2, 0.6), 0, 1.0), "car2": ((4, 122.8, 0.6), 0, -1.0), "car3": ((18, 117.2, 0.6), 0, 1.2),
            "tree1": ((-22, 127.6, 0.2), 0, 0.6), "tree2": ((-6, 127.6, 0.2), 0, -0.8), "tree3": ((10, 127.6, 0.2), 0, 0.7),
            "tree4": ((24, 127.6, 0.2), 0, -0.6), "bin1": ((-9, 126.6, 0.65), 0, 1.5), "bin2": ((12, 126.6, 0.65), 0, -1.3)}
    out = {}
    for i, (n, ((x, y, z), rz, spin)) in enumerate(objs.items()):
        d0 = tw + (i % 4) * 0.07
        tree = n.startswith("tree")
        ks = [[0, x, y, z, rz, 0, 0], [d0, x, y, z, rz, 0, 0]]
        for j in range(1, 16):
            tt = j * 0.15
            if tree:  # trees bend over first, then rip out
                bend = min(1.0, tt / 0.45)
                lift = max(0.0, tt - 0.45)
                ks.append([d0 + tt, x + 30 * lift ** 1.3, y + spin * 2 * lift, z + 4 * lift, rz, 0, 80 * bend + 200 * lift])
            else:
                ks.append([d0 + tt, x + 26 * tt ** 1.25, y + spin * 1.5 * tt, z + 2.2 * tt * (1.2 - tt * 0.3),
                           rz + spin * 50 * tt, spin * 170 * tt, 40 * tt])
        ks.append([T.dur + 1] + ks[-1][1:])
        out[n] = ks
    return out


def drawD(f):
    c, t, T = f.ctx, f.t, f.T
    f.scene.shot.draw_bg(c, f.gt)
    st = Stage(f)
    tw = wind_t(T)
    tfly = T.word(0, "fly")
    if tfly - 0.1 < t < tfly + 1.6:
        st.person(YOU, "you", spin=-1.3, shadow_a=0, face=1, expr="shock", **FLAIL)
    for ch, n, d in ((PED1, "ped1", 0.0), (PED2, "ped2", 0.12)):
        if t < tw + d:
            st.person(ch, n, face=1 if n == "ped1" else -1, expr=ex(f, n), **(POINT if n == "ped1" else REST))
        else:
            q = f.r(tw + d, tw + d + 1.0)
            st.person(ch, n, spin=-0.3 - q * 2.2, shadow_a=0.35 * (1 - q), face=1, expr="worried", **FLAIL)
    st.draw()
    w = f.r(tw, tw + 0.3)
    flying_junk(c, t - tw, w)
    dust(c, t, w)
    streaks(c, t, w * 1.2, seed=3, col=(0.95, 0.85, 0.7))


def ovD(f):
    c, t, T = f.ctx, f.t, f.T
    ov(f, (0.45, 0.28, 0.12), 0.18 * f.r(wind_t(T), wind_t(T) + 0.4))
    k = line_idx(f)
    if k == 0:
        p = f.r(T.word(0, "460") - 0.1, T.word(0, "460") + 0.2) * (1 - f.r(T.line(0)[1] - 0.1, T.line(0)[1] + 0.2))
        if p > 0:
            card(c, p, 540, 470, 880, 400)
            s = EASES["back"](clamp(p))
            c.save()
            c.translate(540, 470)
            c.scale(s, s)
            n = int(460 * EASES["out"](f.r(T.word(0, "460") - 0.1, T.word(0, "460") + 0.5)))
            text_center(c, f"{n} METRES", 0, -80, 104, "#ffd23f", stroke=10)
            text_center(c, "IN 1 SECOND", 0, 20, 56, "#ffffff", stroke=8)
            if t > T.word(0, "bullet") - 0.1:
                text_center(c, "YOU 1,670 km/h  >  BULLET 1,300 km/h", 0, 115, 36, "#ff8a5c", stroke=6)
            c.restore()
    if k == 1:
        tsnd = T.word(1, "sound")
        label(c, "FASTER THAN SOUND", 540, 320, f.r(tsnd, tsnd + 0.15), size=84, color="#ffffff")


def shakeD(f):
    T = f.T
    tw = wind_t(T)
    return dict(shake=(9 if f.t > tw else 0) + 14 * pulse(f.t, T.word(2, "flattened"), 0.4))


# ================================================================= SHOT E: the coast (lines 10-11)
def wave_x(T, t):
    p = clamp(t / max(1e-6, T.dur - 0.3))
    return -140 + 200 * p ** 1.4


def camE(T):
    tl = T.word(1, "land")
    k = [K(0, (172, -27, 16), (30, 0, 7), 22)]
    go(k, tl - 0.25, (160, -24, 14), (30, 0, 15), 20)
    hold(k, T.dur + 1)
    return k


def moveE(T):
    ks = [[i * 0.2, wave_x(T, i * 0.2), 0, -1.0, 0] for i in range(int((T.dur + 1) / 0.2) + 2)]
    return {"wave": ks}


def anchorsE(T):
    return {"ped1": {"keys": [[0, 146, -22, 0.6], [T.dur + 1, 158, -24, 0.6]], "h": 1.75, "linear": True},
            "ped2": {"keys": [[0, 143, -29, 0.6], [T.dur + 1, 156, -30, 0.6]], "h": 1.75, "linear": True}}


def drawE(f):
    c, t, T = f.ctx, f.t, f.T
    f.scene.shot.draw_bg(c, f.gt)
    st = Stage(f)
    st.person(PED1, "ped1", face=1, run=2.6, expr=ex(f, "ped1"), **HANDS_UP)
    st.person(PED2, "ped2", face=1, run=2.4, expr=ex(f, "ped2"), **HANDS_UP)
    st.draw()


def ovE(f):
    c, t, T = f.ctx, f.t, f.T
    ov(f, (0.05, 0.15, 0.2), 0.12)
    tl = T.word(1, "giant")
    label(c, "MEGA-TSUNAMI", 540, 320, f.r(tl, tl + 0.15), size=92, color="#ffffff")


def shakeE(f):
    return dict(shake=3 + 9 * f.r(f.T.line(1)[0], f.T.dur))


# ================================================================= SHOT F: the South Pole (lines 12-14)
YOU_POLE = (0.95, -0.25, 0.0)


def orbit(a, r=3.8, z=1.45):
    return (math.cos(a) * r, math.sin(a) * r, z)


def camF(T):
    tp, tpl, tg = T.word(0, "Pole"), T.word(1, "place"), T.word(2, "grab")
    tgt = (0.55, -0.1, 1.05)
    k = [K(0, orbit(-2.1, 4.6, 2.3), tgt, 24)]
    go(k, tp - 0.2, orbit(-1.75, 4.0, 1.5), tgt, 26)
    hold(k, T.line(0)[1] + 0.05)
    go(k, tpl - 0.2, orbit(-1.25, 3.8, 1.45), tgt, 26)
    hold(k, T.line(1)[1] + 0.05)
    go(k, tg - 0.2, orbit(-1.0, 3.0, 1.4), (0.75, -0.2, 1.1), 30)
    hold(k, T.dur + 1)
    return k


def anchorsF(T):
    return {"you": [*YOU_POLE, 1.75]}


def drawF(f):
    c, t, T = f.ctx, f.t, f.T
    f.scene.shot.draw_bg(c, f.gt)
    k = line_idx(f)
    st = Stage(f)
    if k == 1:  # slowly turning on the spot
        face = 1 if math.sin((t - T.line(1)[0]) * 2.4) >= 0 else -1
        st.person(YOU, "you", face=face, expr=ex(f, "you"), **SHRUG)
    elif k == 2:
        st.person(YOU, "you", face=-1, expr=ex(f, "you"), **THINK)
    else:
        st.person(YOU, "you", face=-1, expr=ex(f, "you"), **REST)
    st.draw()


def ovF(f):
    c, t, T = f.ctx, f.t, f.T
    ov(f, vig=0.35)
    k = line_idx(f)
    if k == 0:
        tp = T.word(0, "South")
        label(c, "SOUTH POLE", 540, 300, f.r(tp, tp + 0.15), size=96, color="#ffffff")
    if k == 1:  # spin arrows round the feet
        x, y, s = f.scene.shot.anchor("you", f.gt)
        c.save()
        c.translate(x, y)
        c.scale(1, 0.28)
        c.set_source_rgba(1, 0.85, 0.25, 0.95 * f.r(T.line(1)[0], T.line(1)[0] + 0.3))
        c.set_line_width(11)
        a0 = t * 2.4
        c.arc(0, 0, 170 * s, a0, a0 + 4.6)
        c.stroke()
        c.restore()
    if k == 2:
        tg = T.word(2, "Comment")
        p = f.r(tg - 0.1, tg + 0.2)
        if p > 0:
            label(c, "COMMENT BELOW", 540, 300, p, size=88, color="#ffd23f")


# ---------------------------------------------------------------- assemble
GAPS = {0: 0.0, 1: 0.25, 2: 0.25, 3: 0.15, 4: 0.2, 5: 0.25, 6: 0.15, 7: 0.25, 8: 0.15, 9: 0.15, 10: 0.25,
        11: 0.1, 12: 0.3, 13: 0.15, 14: 0.3}
LINES = []
for i, txt in enumerate(TEXT):
    ln = N(txt, gap=GAPS.get(i, 0.2))
    ln.audio = edge_voice(txt, VOICE, RATE.get(i, "+0%"), "+0Hz")
    LINES.append(ln)

SCENES = [
    FilmScene("A_hook", LINES[0:2], drawA, "city", "storm", camA, anchorsA, module=M, camera=shakeA, overlay=ovA,
              move=moveA, keywords=[(1, "rewind")], named=[(0, "you", "you")], fstop=4.0, bloom=0.5,
              exprs={"you": ["shock", "worried"]},
              cues=lambda T: [(0.0, "gale", 0.8), (0.0, "whooshbig", 0.9), (0.6, "crash", 0.5),
                              (T.line(1)[0] - 0.12, "scratch", 1.0), (T.line(1)[0] + 0.05, "rewind", 0.8)], pad=0.1),
    FilmScene("B_space", LINES[2:4], drawB, "space", "space", camB, anchorsB, module=M, overlay=ovB, move=moveB,
              keywords=[(0, "spinning"), (1, "too")], bloom=0.9, trans="cut",
              cues=lambda T: [(0.0, "riser", 0.35), (T.word(0, "1,670"), "whoosh", 0.6),
                              (T.word(0, "1,670") + 0.1, "tick", 0.5), (T.word(1, "too"), "ding", 0.3)], pad=0.1),
    FilmScene("C_roof", LINES[4:7], drawC, "city", "sunrise", camC, anchorsC, module=M, overlay=ovC, camera=shakeC,
              move=moveC, keywords=[(0, "air"), (1, "second"), (2, "don't")], named=[(0, "coffee", "you")],
              exprs={"you": ["happy", "worried", "shock"]}, fstop=2.8, bloom=0.7, trans="cut",
              cues=lambda T: [(0.0, "city", 0.6), (T.word(0, "coffee"), "clink", 0.4),
                              (T.line(1)[0], "riser", 0.8), (T.word(2, "stops") - 0.02, "boom", 1.0),
                              (T.word(2, "don't") - 0.05, "whooshbig", 1.0),
                              (T.word(2, "don't") + 0.05, "crash", 0.5)], pad=0.1),
    FilmScene("D_street", LINES[7:10], drawD, "city", "storm", camD, anchorsD, module=M, overlay=ovD, camera=shakeD,
              move=moveD, keywords=[(0, "bullet"), (1, "sound"), (2, "flattened")], named=[(1, "air", "ped1")],
              exprs={"ped1": ["neutral", "worried", "worried"], "ped2": ["neutral", "worried", "worried"]},
              fstop=4.0, bloom=0.5, trans="whip",
              cues=lambda T: [(0.0, "gale", 0.25), (T.word(0, "fly"), "whooshbig", 0.8),
                              (T.word(1, "air") - 0.1, "gale", 1.0), (T.word(1, "air"), "crash", 0.8),
                              (T.word(1, "sound") + 0.2, "crash", 0.6), (T.word(2, "trees"), "crash", 0.6),
                              (T.word(2, "flattened"), "boom", 0.8)], pad=0.1),
    FilmScene("E_coast", LINES[10:12], drawE, "coast", "coast", camE, anchorsE, module=M, overlay=ovE, camera=shakeE,
              move=moveE, keywords=[(1, "land")], named=[(0, "oceans", "ped1")],
              exprs={"ped1": ["worried", "worried"], "ped2": ["worried", "worried"]}, bloom=0.6, trans="cut",
              cues=lambda T: [(0.0, "surge", 1.0), (0.2, "run", 0.6), (T.word(1, "crash"), "boom", 0.7)], pad=0.2),
    FilmScene("F_pole", LINES[12:15], drawF, "pole", "polar", camF, anchorsF, module=M, overlay=ovF,
              keywords=[(0, "Pole"), (1, "place"), (2, "grab")], named=[(0, "safe", "you")],
              exprs={"you": ["neutral", "happy", "smug"]}, exposure=-0.9, fstop=2.8, bloom=0.8, trans="cut",
              cues=lambda T: [(0.0, "polar", 0.7), (T.word(0, "Pole"), "reveal", 0.5),
                              (T.word(2, "Comment"), "ding", 0.5)], pad=0.8),
]

EPISODE = Episode("earth_stops", SCENES, music="epic", music_gain=0.16, caption_style="ricks", caption_y=1440,
                  voice_tempo=1.05)
EPISODE.quality = dict(w=720, h=1280, samples=20)
