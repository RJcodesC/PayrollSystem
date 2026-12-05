"""SIDE-VIEW DEX — a profile rig with real joints and 2-bone IK, so he can actually grip a bar, do push-ups,
run and walk with feet planted on the ground.

Everything is in world (screen) coordinates. A pose solver returns a joint dict J; draw_side(ctx, J, ...) renders
it in the same flat cel-shaded style as the front rig (toon.py). Facing +1 = looking right (+x).
"""
import math
import random

import cairo

from .toon import INK, SHADE, hexc, mixc, clamp, lerp, ellipse, fill_stroke, tube, dot

# segment lengths at s=1
TORSO, NECK, HEAD_R = 270, 40, 150
UA, FA = 140, 130          # upper arm, forearm
TH, SH = 165, 160          # thigh, shin


# ------------------------------------------------------------------ vector helpers
def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def mul(a, k):
    return (a[0] * k, a[1] * k)


def length(a):
    return math.hypot(a[0], a[1])


def unit(a):
    n = length(a) or 1e-9
    return (a[0] / n, a[1] / n)


def rot(v, ang):
    c, s = math.cos(ang), math.sin(ang)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def front_of(u, facing):
    """Front normal of a torso pointing along u (hip->neck)."""
    return (-u[1] * facing, u[0] * facing)


def ik2(a, target, l1, l2, bend):
    """2-bone IK: joint position for a chain a -> joint -> target. bend = +1/-1 chooses the elbow/knee side."""
    d = sub(target, a)
    dist = clamp(length(d), 1e-3, l1 + l2 - 1e-3)
    base = math.atan2(d[1], d[0])
    cos_a = clamp((l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist), -1, 1)
    ang = base + bend * math.acos(cos_a)
    return (a[0] + math.cos(ang) * l1, a[1] + math.sin(ang) * l1)


def reach(a, target, l):
    """Clamp a target so a chain of total length l can reach it."""
    d = sub(target, a)
    if length(d) > l * 0.999:
        return add(a, mul(unit(d), l * 0.999))
    return target


# ------------------------------------------------------------------ pose solvers
def _upper(hip, u, facing, s, head_tilt=0.0):
    f = front_of(u, facing)
    neck = add(hip, mul(u, TORSO * s))
    uh = rot(u, head_tilt * facing)
    head = add(neck, mul(uh, (NECK + HEAD_R * 0.9) * s))
    sh = add(add(neck, mul(u, -30 * s)), mul(f, -10 * s))
    return neck, head, uh, sh, f


def _legs(J, hip, feet, knee_bend, s, foot_dirs):
    for side, (ft, fd) in zip(("n", "f"), zip(feet, foot_dirs)):
        ft = reach(hip, ft, (TH + SH) * s)
        J["kn_" + side] = ik2(hip, ft, TH * s, SH * s, knee_bend)
        J["ft_" + side] = ft
        J["fd_" + side] = fd


def _arms(J, sh, hands, elbow_bend, s):
    for side, ha in zip(("n", "f"), hands):
        ha = reach(sh, ha, (UA + FA) * s)
        J["el_" + side] = ik2(sh, ha, UA * s, FA * s, elbow_bend)
        J["ha_" + side] = ha


def pose_stand(x, gy, facing=1, s=1.0, t=0.0):
    hip = (x, gy - (TH + SH) * 0.97 * s + math.sin(t * 2.4) * 2 * s)
    u = (0.0, -1.0)
    neck, head, uh, sh, f = _upper(hip, u, facing, s)
    J = dict(hip=hip, neck=neck, head=head, uh=uh, sh=sh, u=u, facing=facing, s=s)
    _legs(J, hip, [(x + 18 * facing * s, gy), (x - 12 * facing * s, gy)], -facing, s, [(facing, 0), (facing, 0)])
    _arms(J, sh, [add(sh, (8 * facing * s, (UA + FA) * 0.95 * s)), add(sh, (-6 * facing * s, (UA + FA) * 0.95 * s))],
          facing, s)
    return J


def pose_gait(x, gy, phase, facing=1, s=1.0, amp=1.0, lean=0.12):
    """Run (amp ~1) / walk (amp ~0.45) cycle. Planted foot slides backward = moving forward over ground."""
    bob = 14 * amp * abs(math.cos(phase)) * s
    hip = (x, gy - (TH + SH) * (0.93 - 0.03 * amp) * s - bob)
    u = rot((0.0, -1.0), lean * amp * facing)
    neck, head, uh, sh, f = _upper(hip, u, facing, s, head_tilt=-lean * amp * 0.6)
    J = dict(hip=hip, neck=neck, head=head, uh=uh, sh=sh, u=u, facing=facing, s=s)
    feet, fds = [], []
    for i in range(2):
        psi = phase + i * math.pi
        fx = x + facing * s * 115 * amp * math.cos(psi)
        lift = max(0.0, -math.sin(psi)) * 120 * amp * s       # lifted while swinging forward
        feet.append((fx, gy - lift))
        fds.append(unit((facing, -0.25 * max(0.0, -math.sin(psi)))))
    _legs(J, hip, feet, -facing, s, fds)
    hands = []
    for i in range(2):  # arms swing opposite to the same-side leg, elbows bent ~90 deg
        psi = phase + i * math.pi + math.pi
        th1 = 0.75 * amp * math.cos(psi)
        el = add(sh, (math.sin(th1) * UA * s * facing, math.cos(th1) * UA * s))
        th2 = th1 + 1.2 + 0.4 * amp
        hands.append(add(el, (math.sin(th2) * FA * s * facing, math.cos(th2) * FA * s)))
    _arms(J, sh, hands, facing, s)
    return J


def pose_pushup(kx, gy, down, facing=1, s=1.0, knees=True):
    """Knee push-up in profile. Pivot = knees on the floor; hands planted under the 'up' shoulder position."""
    reach_len = (UA + FA) * 0.97 * s
    body = (TH + TORSO - 24) * s
    b_up = math.asin(clamp(reach_len / body, 0, 0.99))
    b_dn = math.asin(clamp(85 * s / body, 0, 0.99))
    beta = lerp(b_up, b_dn, clamp(down))
    knee = (kx, gy - 22 * s)
    d = (facing * math.cos(beta), -math.sin(beta))
    hip = add(knee, mul(d, TH * s))
    u = d
    neck, head, uh, sh, f = _upper(hip, u, facing, s, head_tilt=-0.35)
    J = dict(hip=hip, neck=neck, head=head, uh=uh, sh=sh, u=u, facing=facing, s=s)
    # hands fixed on the floor where the shoulders sit at the top of the rep
    d_up = (facing * math.cos(b_up), -math.sin(b_up))
    neck_up = add(add(knee, mul(d_up, TH * s)), mul(d_up, TORSO * s))
    f_up = front_of(d_up, facing)
    sh_up = add(add(neck_up, mul(d_up, -30 * s)), mul(f_up, -10 * s))
    d_dn = (facing * math.cos(b_dn), -math.sin(b_dn))
    neck_dn = add(knee, mul(d_dn, (TH + TORSO) * s))
    sh_dn = add(add(neck_dn, mul(d_dn, -30 * s)), mul(front_of(d_dn, facing), -10 * s))
    hand = (lerp(sh_up[0], sh_dn[0], 0.45), gy - 26 * s)
    _arms(J, sh, [hand, (hand[0] - 14 * facing * s, hand[1])], facing, s)   # elbows point back/up
    # shins flat on the floor behind the knees, feet raised a little
    J["kn_n"] = J["kn_f"] = knee
    J["ft_n"] = (kx - facing * SH * s, gy - 40 * s)
    J["ft_f"] = (kx - facing * (SH - 16) * s, gy - 34 * s)
    J["fd_n"] = J["fd_f"] = (-facing * 0.2, -1)
    J["legs_from_knee"] = True
    return J


def pose_bench(hx, bench_y, bar, s=1.0, struggle=0.0, t=0.0, kick=0.0):
    """Lying on the back on a bench, head to the LEFT, facing up. Hands grip the bar at `bar` (x, y)."""
    facing = 1
    hip = (hx, bench_y - 96 * s)
    u = (-1.0, 0.0)
    neck, head, uh, sh, f = _upper(hip, u, facing, s, head_tilt=0.42 + 0.12 * math.sin(t * 9) * struggle)
    J = dict(hip=hip, neck=neck, head=head, uh=uh, sh=sh, u=u, facing=facing, s=s)
    _arms(J, sh, [bar, (bar[0] + 8 * s, bar[1] + 4 * s)], 1, s)   # elbows drop toward the bench
    floor = bench_y + 300 * s
    feet = []
    for i in range(2):
        k = math.sin(t * 13 + i * math.pi) * kick
        feet.append((hx + (210 + 40 * i) * s + 30 * k * s, floor - max(0, k) * 120 * s))
    _legs(J, hip, feet, -1, s, [(1, 0), (1, 0)])
    return J


# ------------------------------------------------------------------ drawing
_r = random.Random(21)
ACNE_S = [(_r.uniform(15, 135), _r.uniform(-10, 130), _r.uniform(7, 14)) for _ in range(24)]
STUB_S = [(_r.uniform(-10, 140), _r.uniform(60, 165)) for _ in range(90)]


def _shade(c, k=0.25):
    return tuple(list(lerp(x, 0, k) for x in c[:3]) + [c[3] if len(c) > 3 else 1.0])


def draw_side(ctx, J, g=0.0, face="tired", mouth=0.0, t=0.0, red=0.0, blink=0.0):
    s = J["s"]
    facing = J["facing"]
    gross = clamp(1 - g * 2.2)
    belly = clamp(1 - g * 1.25)
    skin = mixc("#f4b78a", "#d8c08c", 0.55 * gross)
    top = mixc("#d9a23a", "#2bb3a8", clamp((g - 0.35) / 0.3))
    pants = mixc("#7d7f86", "#2f4a73", clamp((g - 0.3) / 0.4))
    shoe = mixc("#4a4a52", "#ffffff", g)
    hip, neck, sh = J["hip"], J["neck"], J["sh"]
    u = J["u"]
    f = front_of(u, facing)

    def arm(side):
        dark = side == "f"
        el, ha = J["el_" + side], J["ha_" + side]
        tcol = _shade(top) if dark else top
        scol = _shade(skin) if dark else skin
        tube(ctx, sh[0], sh[1], el[0], el[1], 60 * s, tcol, lw=LWs)
        tube(ctx, el[0], el[1], ha[0], ha[1], 54 * s, tcol, lw=LWs)
        ctx.new_path()
        ctx.arc(ha[0], ha[1], 30 * s, 0, 2 * math.pi)
        fill_stroke(ctx, scol, lw=LWs, shade=SHADE)
        if gross > 0.3:
            for k in range(3):
                a = k * 0.8 - 0.8
                dot(ctx, ha[0] + math.cos(a) * 26 * s, ha[1] + math.sin(a) * 26 * s, 7 * s,
                    hexc("#ff8c1a", 0.9 * gross))

    def leg(side):
        dark = side == "f"
        kn, ft, fd = J["kn_" + side], J["ft_" + side], J["fd_" + side]
        pc = _shade(pants) if dark else pants
        if not J.get("legs_from_knee"):
            tube(ctx, hip[0], hip[1], kn[0], kn[1], (74 + 12 * belly) * s, pc, lw=LWs)
        else:  # push-up: thigh hip->knee, shin knee->foot
            tube(ctx, hip[0], hip[1], kn[0], kn[1], (74 + 12 * belly) * s, pc, lw=LWs)
        tube(ctx, kn[0], kn[1], ft[0], ft[1], 66 * s, pc, lw=LWs)
        ang = math.atan2(fd[1], fd[0])
        cx, cy = ft[0] + fd[0] * 26 * s, ft[1] + fd[1] * 26 * s
        ellipse(ctx, cx, cy, 64 * s, 28 * s, ang)
        fill_stroke(ctx, _shade(shoe) if dark else shoe, lw=LWs, shade=SHADE)

    def P(tt, off):
        """point along the torso at fraction tt, offset along the front normal."""
        return add(add(hip, mul(u, TORSO * s * tt)), mul(f, off * s))

    LWs = max(3.0, 7.0 * s)
    arm("f")
    leg("f")

    # ---- torso (hoodie) with belly bulge on the front
    keys_t = [0.0, 0.2, 0.45, 0.75, 1.0]
    hem = 0.2 if belly > 0.55 else 0.0
    frt = [100 + 30 * belly, 118 + 90 * belly, 112 + 60 * belly, 96, 54]
    bck = [104, 102, 98, 84, 52]

    def interp(keys, vals, x):
        for (a, va), (b, vb) in zip(zip(keys, vals), zip(keys[1:], vals[1:])):
            if a <= x <= b:
                k = (x - a) / (b - a)
                k = k * k * (3 - 2 * k)
                return lerp(va, vb, k)
        return vals[-1]

    if belly > 0.55:  # belly hangs out below the hoodie (drawn first so the hem overlaps it)
        k = (belly - 0.55) / 0.45
        bx, by = P(0.1, 70 + 55 * k)
        ellipse(ctx, bx, by, (88 + 36 * k) * s, (86 + 34 * k) * s, math.atan2(u[1], u[0]))
        fill_stroke(ctx, skin, lw=LWs, shade=SHADE)
        for i in range(int(16 * k)):
            hx_, hy_ = add((bx, by), rot((math.cos(i * 1.7) * 60 * s, math.sin(i * 2.3) * 55 * s), 0))
            ctx.new_path()
            ctx.move_to(hx_, hy_)
            ctx.line_to(hx_ + 5 * s, hy_ + 6 * s)
            ctx.set_source_rgba(*hexc("#5b3a26"))
            ctx.set_line_width(2.5 * s)
            ctx.stroke()
        nx, ny = P(0.06, 100 + 80 * k)
        dot(ctx, nx, ny, 6 * s, (*INK, 0.8))
    ctx.new_path()
    n = 14
    t0 = hem
    for i in range(n + 1):
        tt = t0 + (1 - t0) * i / n
        x, y = P(tt, interp(keys_t, frt, tt))
        (ctx.move_to if i == 0 else ctx.line_to)(x, y)
    for i in range(n, -1, -1):
        tt = i / n
        x, y = P(tt, -interp(keys_t, bck, tt))
        ctx.line_to(x, y)
    if hem > 0:
        x, y = P(hem * 0.5, 30)
        ctx.line_to(x, y)
    ctx.close_path()
    fill_stroke(ctx, top, lw=LWs, shade=SHADE)
    if g < 0.4:
        for (tt, off, rx, ry, col) in ((0.5, 40, 22, 15, "#8a5a1e"), (0.3, 70, 16, 12, "#c0392b"),
                                       (0.65, -20, 14, 10, "#8a5a1e")):
            x, y = P(tt, off)
            ellipse(ctx, x, y, rx * s, ry * s)
            ctx.set_source_rgba(*hexc(col, 0.5 * gross))
            ctx.fill()
        # hood bunched at the back of the neck
        x, y = P(0.95, -55)
        ellipse(ctx, x, y, 48 * s, 36 * s, math.atan2(u[1], u[0]))
        fill_stroke(ctx, mixc("#d9a23a", "#b5821f", 0.5), lw=LWs, shade=SHADE)
    leg("n")

    # ---- neck + head
    head, uh = J["head"], J["uh"]
    tube(ctx, neck[0], neck[1], lerp(neck[0], head[0], 0.55), lerp(neck[1], head[1], 0.55), (70 + 14 * gross) * s,
         skin, lw=LWs)
    ctx.save()
    ctx.translate(*head)
    ctx.rotate(math.atan2(uh[1], uh[0]) + math.pi / 2)
    ctx.scale(facing * s, s)
    _head(ctx, g, gross, skin, face, mouth, t, red, blink)
    ctx.restore()

    arm("n")


def _head(ctx, g, gross, skin, face, mouth, t, red, blink):
    lw = 7
    puff = clamp(1 - g * 1.3)
    if puff > 0.3:  # double chin
        ellipse(ctx, 50, 158, 72, 30 * puff + 8, 0.15)
        fill_stroke(ctx, skin, lw=lw, shade=SHADE)
    ctx.new_path()
    ctx.move_to(0, -160)
    ctx.curve_to(-90, -160, -150, -90, -148, 0)
    ctx.curve_to(-146, 80, -110, 140, -60, 150)
    ctx.curve_to(0, 168 + 10 * puff, 70, 170, 112, 140)
    ctx.curve_to(138, 120, 142, 100, 140, 86)
    ctx.curve_to(150, 70, 150, 56, 144, 46)
    ctx.curve_to(170, 44, 186, 34, 182, 22)     # nose tip
    ctx.curve_to(178, 6, 160, 0, 148, -4)
    ctx.curve_to(150, -60, 120, -150, 0, -160)
    ctx.close_path()
    fill_stroke(ctx, skin, lw=lw, shade=SHADE)
    # ear
    ellipse(ctx, -34, 18, 26, 38)
    fill_stroke(ctx, skin, lw=lw)
    ctx.new_path()
    ctx.arc(-34, 18, 12, -1.2, 1.4)
    ctx.set_source_rgba(*INK, 0.6)
    ctx.set_line_width(4)
    ctx.stroke()
    # oily shine
    if gross > 0.1:
        ellipse(ctx, 70, -110, 36, 12, -0.3)
        ctx.set_source_rgba(1, 1, 0.9, 0.5 * gross)
        ctx.fill()
    # stubble + acne
    stub = clamp(1 - g * 1.7)
    for sx, sy in STUB_S:
        dot(ctx, sx, sy, 3.3, hexc("#3f2c20", 0.8 * stub))
    skin_bad = clamp(1 - g * 1.6)
    for ax, ay, r in ACNE_S[: int(len(ACNE_S) * skin_bad)]:
        dot(ctx, ax, ay, r * 1.5, hexc("#e0504a", 0.28))
        dot(ctx, ax, ay, r, hexc("#d9443d", 0.95))
        dot(ctx, ax - r * 0.25, ay - r * 0.25, r * 0.36, hexc("#ffe6a8", 0.95))
    if gross > 0.2:  # whitehead on the nose
        dot(ctx, 168, 24, 13 * gross, hexc("#e8574e"))
        dot(ctx, 168, 21, 7 * gross, hexc("#fff4c8"))
    if red > 0:
        ellipse(ctx, 70, 40, 100, 100)
        rg = cairo.RadialGradient(80, 50, 10, 80, 50, 130)
        rg.add_color_stop_rgba(0, 0.95, 0.15, 0.1, 0.5 * red)
        rg.add_color_stop_rgba(1, 0.95, 0.15, 0.1, 0)
        ctx.set_source(rg)
        ctx.fill()
    # eye
    wide = face in ("shock", "scared")
    ex, ey = 96, -10
    ellipse(ctx, ex, ey, 22, 26 if not wide else 30)
    fill_stroke(ctx, mixc("#ffffff", "#f6e7d8", gross), lw=5)
    dot(ctx, ex + 8, ey + 3, 10 if not wide else 6, (*INK, 1))
    dot(ctx, ex + 5, ey - 1, 3, (1, 1, 1, 1))
    lid = max(blink, {"tired": 0.45 * (1 - g) + 0.1, "sad": 0.4, "angry": 0.3, "determined": 0.3, "happy": 0.15,
                      "smug": 0.4, "shock": 0.0, "scared": 0.0, "strain": 0.55}.get(face, 0.2))
    if lid > 0.02:
        ctx.save()
        ellipse(ctx, ex, ey, 23, 31)
        ctx.clip()
        ctx.rectangle(ex - 30, ey - 34, 60, 64 * lid)
        ctx.set_source_rgba(*skin)
        ctx.fill()
        ctx.restore()
        ctx.new_path()
        ctx.move_to(ex - 22, ey - 30 + 60 * lid)
        ctx.line_to(ex + 22, ey - 30 + 60 * lid)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(5)
        ctx.stroke()
    if gross > 0.1:
        ctx.new_path()
        ctx.arc(ex, ey + 30, 20, 0.25 * math.pi, 0.8 * math.pi)
        ctx.set_source_rgba(*hexc("#7a4a80", 0.8 * (1 - g)))
        ctx.set_line_width(6)
        ctx.stroke()
    # glasses: lens + temple arm to the ear
    ctx.new_path()
    ctx.arc(ex + 4, ey, 44, 0, 2 * math.pi)
    ctx.set_source_rgba(1, 1, 1, 0.12)
    ctx.fill_preserve()
    ctx.set_source_rgba(*hexc("#1c1c22"))
    ctx.set_line_width(10 if g < 0.6 else 6)
    ctx.stroke()
    ctx.new_path()
    ctx.move_to(ex - 40, ey - 6)
    ctx.line_to(-30, ey + 4)
    ctx.stroke()
    ctx.new_path()
    ctx.arc(ex + 4, ey, 34, -2.4, -1.9)
    ctx.set_source_rgba(1, 1, 1, 0.8)
    ctx.set_line_width(5)
    ctx.stroke()
    # brow
    tilt, lift = {"tired": (4, 2), "sad": (-14, 6), "angry": (16, -4), "determined": (14, -2), "shock": (-6, -22),
                  "scared": (-14, -18), "happy": (0, -8), "smug": (8, -6), "strain": (18, 0)}.get(face, (0, 0))
    ctx.new_path()
    ctx.move_to(58, -66 + lift - tilt * 0.5)
    ctx.line_to(136, -62 + lift + tilt * 0.6)
    ctx.set_source_rgba(*hexc("#3f2a1e"))
    ctx.set_line_width(15)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    # mouth
    m = clamp(mouth)
    if face in ("shock", "scared") or m > 0.08:
        ellipse(ctx, 124, 104, 16 + 4 * m, 10 + 22 * max(m, 0.4 if face in ("shock", "scared") else 0))
        fill_stroke(ctx, hexc("#5a1e1e"), lw=5)
    elif face == "strain":
        ctx.rectangle(100, 96, 40, 18)
        fill_stroke(ctx, mixc("#ffffff", "#e8d27a", gross), lw=4)
    else:
        curve = {"sad": 8, "happy": -10, "smug": -6, "angry": 6}.get(face, 2)
        ctx.new_path()
        ctx.move_to(104, 100)
        ctx.curve_to(118, 100 + curve, 130, 100 + curve, 140, 96)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(6)
        ctx.stroke()
    # hair: greasy mop with a forward fringe (clean quiff later)
    col = mixc("#33241a", "#5a3e2a", g) if g < 0.55 else hexc("#33241a")
    ctx.new_path()
    ctx.move_to(150, -40)
    ctx.curve_to(150, -150, 60, -200, -40, -186)
    ctx.curve_to(-140, -170, -175, -60, -150, 50)
    ctx.line_to(-118, 46)
    ctx.curve_to(-120, -40, -90, -110, -10, -118)
    for i, (px, py) in enumerate(((40, -90), (60, -120), (86, -70), (104, -112), (128, -56), (140, -96))):
        ctx.line_to(px, py + math.sin(t * 2 + i) * 2)
    ctx.close_path()
    fill_stroke(ctx, col, lw=lw, shade=SHADE)
    ctx.new_path()
    ctx.move_to(-60, -170)
    ctx.curve_to(-10, -186, 50, -180, 96, -150)
    ctx.set_source_rgba(1, 1, 1, 0.4 * (1 - g))
    ctx.set_line_width(10)
    ctx.stroke()
    if gross > 0.2:
        for k in range(8):
            dot(ctx, -100 + k * 26, -150 + (k * 37 % 40), 3.2, (1, 1, 1, 0.9 * gross))


# ------------------------------------------------------------------ side-view props
def barbell_side(ctx, x, y, s=1.0, spin=0.0, col="#e8312f"):
    """Barbell seen end-on (side view): far plate peeking behind, near plate, sleeve hub."""
    for k, (dx, dy, c) in enumerate(((-14, -10, _shade(hexc(col), 0.35)), (0, 0, hexc(col)))):
        ctx.new_path()
        ctx.arc(x + dx * s, y + dy * s, 78 * s, 0, 2 * math.pi)
        fill_stroke(ctx, c, lw=7 * s)
    ctx.new_path()
    ctx.arc(x, y, 60 * s, 0, 2 * math.pi)
    ctx.set_source_rgba(0, 0, 0, 0.18)
    ctx.set_line_width(5 * s)
    ctx.stroke()
    for k in range(3):  # spin marks so rolling reads
        a = spin + k * 2.1
        ctx.new_path()
        ctx.move_to(x + math.cos(a) * 30 * s, y + math.sin(a) * 30 * s)
        ctx.line_to(x + math.cos(a) * 66 * s, y + math.sin(a) * 66 * s)
        ctx.set_source_rgba(1, 1, 1, 0.35)
        ctx.set_line_width(7 * s)
        ctx.stroke()
    ctx.new_path()
    ctx.arc(x, y, 18 * s, 0, 2 * math.pi)
    fill_stroke(ctx, hexc("#d8dde6"), lw=5 * s)


def bench_side(ctx, x1, x2, y, floor):
    """Flat bench in profile plus the rack uprights at the head (left) end."""
    from .rooms import rrect, rect
    for px in (x1 + 60, x2 - 60):
        rect(ctx, px - 14, y + 30, 28, floor - y - 30, hexc("#55555e"), lw=6)
    rect(ctx, x1 + 20, floor - 20, x2 - x1 - 40, 20, hexc("#3a3a44"), lw=6)
    rrect(ctx, x1, y - 10, x2 - x1, 50, 18, hexc("#2a2a34"), lw=7)
    rect(ctx, x1 - 70, y - 430, 34, floor - y + 430, hexc("#6a6a74"), lw=6)   # upright
    rect(ctx, x1 - 70, y - 330, 90, 22, hexc("#6a6a74"), lw=5)                # J-hook


def treadmill_side(ctx, t, x1, x2, deck_y, speed=1.0, facing=1, minutes=0.0):
    """Treadmill in profile: deck, belt (top surface moves opposite to the walker), console at the front."""
    from .rooms import rrect, rect
    from .hud import text, HUD_FONT
    rrect(ctx, x1, deck_y, x2 - x1, 70, 30, hexc("#2a2a32"), lw=8)
    off = (t * 260 * speed) % 60
    for k in range(int((x2 - x1) / 60) + 2):
        xx = x1 + 20 + ((k * 60 - off * facing) % (x2 - x1 - 40))
        ctx.rectangle(xx, deck_y + 4, 6, 14)
        ctx.set_source_rgba(1, 1, 1, 0.25)
        ctx.fill()
    fx = x2 - 60 if facing > 0 else x1 + 60
    rect(ctx, fx - 14, deck_y - 560, 28, 560, hexc("#9aa3b0"), lw=6)
    rect(ctx, fx - (160 if facing > 0 else -20), deck_y - 380, 160, 22, hexc("#9aa3b0"), lw=5)  # handle
    rrect(ctx, fx - 110, deck_y - 660, 220, 120, 22, hexc("#1d1d24"), lw=7)
    rrect(ctx, fx - 80, deck_y - 640, 160, 70, 10, hexc("#0e2a12"), lw=4)
    text(ctx, f"{int(minutes):02d}:{int((minutes % 1) * 60):02d}", fx, deck_y - 604, 50, "#3ee07a", stroke=0,
         font=HUD_FONT)


class Bar:
    """Simple barbell physics: gravity, a damped bounce on a surface, rolling spin."""
    G = 2600.0

    @staticmethod
    def drop(y0, y_rest, t, e=0.32):
        """Free fall from y0 to y_rest starting at t=0, then one or two damped bounces. Returns y."""
        if t <= 0:
            return y0
        h = y_rest - y0
        t1 = math.sqrt(2 * h / Bar.G)
        if t < t1:
            return y0 + 0.5 * Bar.G * t * t
        v = Bar.G * t1 * e
        tt = t - t1
        for _ in range(3):
            tb = 2 * v / Bar.G
            if tt < tb:
                return y_rest - (v * tt - 0.5 * Bar.G * tt * tt)
            tt -= tb
            v *= e
        return y_rest
