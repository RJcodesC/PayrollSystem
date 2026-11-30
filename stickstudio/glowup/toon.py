"""DEX — the flat-cartoon lead of the 30-day glow-up series.

One parametric character drawn with pycairo. `g` (0..1) is the glow-up amount and drives belly, skin,
stubble, hair, posture, muscle and outfit, so every day of the series is the same rig at a new value.
Origin of the local coordinate system = between the feet on the floor; +y is down; ~860 px tall at s=1.
"""
import math
import random

import cairo

INK = (0.13, 0.09, 0.07)
LW = 7.0


def hexc(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def lerp(a, b, t):
    return a + (b - a) * t


def mixc(c1, c2, t):
    a, b = hexc(c1), hexc(c2)
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def fill_stroke(ctx, fill, lw=LW, ink=INK):
    ctx.set_source_rgba(*fill) if len(fill) == 4 else ctx.set_source_rgb(*fill)
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(lw)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()


def ellipse(ctx, x, y, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def tube(ctx, x1, y1, x2, y2, w, fill, lw=LW):
    """Rounded limb segment from (x1,y1) to (x2,y2)."""
    ang = math.atan2(y2 - y1, x2 - x1)
    L = math.hypot(x2 - x1, y2 - y1)
    ctx.save()
    ctx.translate(x1, y1)
    ctx.rotate(ang)
    r = w / 2
    ctx.new_path()
    ctx.arc(0, 0, r, math.pi / 2, 3 * math.pi / 2)
    ctx.arc(L, 0, r, -math.pi / 2, math.pi / 2)
    ctx.close_path()
    ctx.restore()
    fill_stroke(ctx, fill, lw)


SKIN = "#f4b78a"
SKIN_SH = "#e09a6c"

# fixed spot layouts so the face does not flicker between frames
_rng = random.Random(7)
ACNE = [(_rng.uniform(-120, 120), _rng.uniform(-120, 110), _rng.uniform(6, 13)) for _ in range(26)]
ACNE = [(x, y, r) for x, y, r in ACNE if (x / 135) ** 2 + (y / 150) ** 2 < 0.9 and not (abs(abs(x) - 62) < 48 and abs(y + 10) < 46)]
STUB = [(_rng.uniform(-115, 115), _rng.uniform(40, 150)) for _ in range(120)]
STUB = [(x, y) for x, y in STUB if (x / 140) ** 2 + (y / 165) ** 2 < 0.93 and not (abs(x) < 46 and 64 < y < 108)]
BHAIR = [(_rng.uniform(-80, 80), _rng.uniform(-50, 40), _rng.uniform(0, math.pi)) for _ in range(26)]
STAINS = [(-50, -360, 22, 14), (60, -300, 16, 12), (-10, -250, 12, 9), (35, -400, 10, 8)]


def default_pose():
    # arm angles in degrees from straight down; + rotates the arm outward (away from the body)
    return dict(l_up=12, l_lo=8, r_up=12, r_lo=8, lean=0.0, bob=0.0, squash=0.0, hold=None,
                face="tired", mouth=0.0, look=(0.0, 0.0), blink=0.0)


def arm_points(side, sx, sy, up, lo, L1=150, L2=135):
    """side -1 = character's right (screen left). Returns shoulder, elbow, hand."""
    a1 = math.radians(up) * side
    ex = sx + math.sin(a1) * L1
    ey = sy + math.cos(a1) * L1
    a2 = a1 + math.radians(lo) * side
    hx = ex + math.sin(a2) * L2
    hy = ey + math.cos(a2) * L2
    return (sx, sy), (ex, ey), (hx, hy)


def draw_dex(ctx, x, y, s, g=0.0, pose=None, t=0.0):
    p = default_pose()
    if pose:
        p.update(pose)
    belly = clamp(1 - g * 1.25)          # 1 = big belly, 0 = flat
    musc = clamp((g - 0.45) / 0.55)      # muscle comes in during the second half
    skin_bad = clamp(1 - g * 1.6)        # acne fades fast
    tired = clamp(1 - g * 1.4)
    slouch = clamp(1 - g * 1.5)

    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s * (1 - p["squash"] * 0.25))
    ctx.translate(0, p["bob"])

    # ground shadow
    ctx.save()
    ctx.scale(1, 0.18)
    ctx.arc(0, 0, 170 + belly * 30, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.22)
    ctx.fill()

    # ---- legs
    pants = mixc("#7d7f86", "#2f4a73", clamp((g - 0.3) / 0.4))
    hip_y = -175
    for side in (-1, 1):
        hx = side * (52 + belly * 12)
        fx = side * (58 + belly * 10)
        tube(ctx, hx, hip_y, fx, -38, 68 + belly * 10, pants)
    # sweatpant cuffs / shoes
    shoe_main = mixc("#d8d2c4", "#ffffff", g)
    for side in (-1, 1):
        fx = side * (62 + belly * 10)
        ellipse(ctx, fx + side * 8, -20, 58, 26)
        fill_stroke(ctx, shoe_main)
        ctx.new_path()
        ctx.move_to(fx + side * 8 - 52, -12)
        ctx.line_to(fx + side * 8 + 52, -12)
        ctx.set_source_rgba(*hexc("#c94a3a" if g > 0.5 else "#9b9384"))
        ctx.set_line_width(7)
        ctx.stroke()

    lean = p["lean"] + slouch * 0.06
    ctx.save()
    ctx.translate(0, hip_y)
    ctx.rotate(lean * 0.25)
    ctx.translate(0, -hip_y)

    # ---- torso
    sh_y = -455
    sw = 118 + musc * 42 - belly * 4
    ww = 98 + belly * 78 - musc * 10
    top = mixc("#e2a83c", "#2bb3a8", clamp((g - 0.35) / 0.3))   # stained mustard hoodie -> fresh teal tee
    # back arm first
    sx_l, sx_r = -sw + 14, sw - 14
    arms = {}
    for side, key in ((-1, "l"), (1, "r")):
        arms[side] = arm_points(side, side * (sw - 14), sh_y + 20, p[key + "_up"], p[key + "_lo"])

    def draw_arm(side):
        (sx, sy), (ex, ey), (hx, hy) = arms[side]
        w = 50 + musc * 16
        sleeve_end = 0.55 if g < 0.4 else 0.35
        tube(ctx, sx, sy, ex, ey, w, hexc(SKIN))
        tube(ctx, ex, ey, hx, hy, w - 6, hexc(SKIN))
        # sleeve over the upper arm
        mx, my = lerp(sx, ex, sleeve_end), lerp(sy, ey, sleeve_end)
        if g < 0.4:  # hoodie: long sleeves to the wrist
            tube(ctx, sx, sy, ex, ey, w + 14, top)
            tube(ctx, ex, ey, lerp(ex, hx, 0.8), lerp(ey, hy, 0.8), w + 8, top)
        else:
            tube(ctx, sx, sy, mx, my, w + 14, top)
        if musc > 0.3:  # bicep line
            ctx.new_path()
            ctx.arc(lerp(sx, ex, 0.55), lerp(sy, ey, 0.55), w * 0.3, 0.3, 1.6)
            ctx.set_source_rgba(*INK, 0.5)
            ctx.set_line_width(4)
            ctx.stroke()
        ellipse(ctx, hx, hy + 6, 32, 34)
        fill_stroke(ctx, hexc(SKIN))
        return hx, hy

    # torso shape
    ctx.new_path()
    ctx.move_to(-sw, sh_y + 30)
    ctx.curve_to(-sw - 6, sh_y - 8, -sw + 30, sh_y - 22, -60, sh_y - 24)
    ctx.line_to(60, sh_y - 24)
    ctx.curve_to(sw - 30, sh_y - 22, sw + 6, sh_y - 8, sw, sh_y + 30)
    ctx.curve_to(ww + 10, -330, ww + 18, -240, ww - 10 * (1 - belly), -190)
    ctx.curve_to(ww * 0.5, -168, -ww * 0.5, -168, -ww + 10 * (1 - belly), -190)
    ctx.curve_to(-ww - 18, -240, -ww - 10, -330, -sw, sh_y + 30)
    ctx.close_path()
    fill_stroke(ctx, top)

    # belly hanging out under a too-short hoodie
    if belly > 0.55:
        k = (belly - 0.55) / 0.45
        ellipse(ctx, 0, -192 + 8 * k, (ww - 22) * k + 30, 40 * k + 6)
        fill_stroke(ctx, hexc(SKIN))
        ctx.set_source_rgba(*hexc("#5b3a26"))
        for bx, by, ang in BHAIR[: int(18 * k)]:
            px, py = bx * k, -188 + by * 0.5 * k
            ctx.new_path()
            ctx.move_to(px, py)
            ctx.line_to(px + math.cos(ang) * 6, py + math.sin(ang) * 6)
            ctx.set_line_width(2.5)
            ctx.stroke()
        ellipse(ctx, 0, -186, 6, 4)  # navel
        ctx.set_source_rgba(*INK, 0.7)
        ctx.fill()
        # hem line of the hoodie over the belly
        ctx.new_path()
        ctx.move_to(-ww + 8, -214)
        ctx.curve_to(-ww * 0.4, -224, ww * 0.4, -224, ww - 8, -214)
        ctx.set_source_rgba(*top)
        ctx.set_line_width(18)
        ctx.stroke()
    if g < 0.4:
        # hoodie pocket + strings + stains
        ctx.new_path()
        ctx.move_to(-70, -300)
        ctx.line_to(70, -300)
        ctx.line_to(84, -236)
        ctx.line_to(-84, -236)
        ctx.close_path()
        fill_stroke(ctx, mixc("#e2a83c", "#c98f2a", 0.6), lw=5)
        for side in (-1, 1):
            ctx.new_path()
            ctx.move_to(side * 26, sh_y - 14)
            ctx.line_to(side * 30 + math.sin(t * 3 + side) * 3, sh_y + 70)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(5)
            ctx.stroke()
            ellipse(ctx, side * 30 + math.sin(t * 3 + side) * 3, sh_y + 78, 7, 9)
            fill_stroke(ctx, hexc("#ffffff"), lw=3)
        for sx_, sy_, rx, ry in STAINS:
            ellipse(ctx, sx_, sy_, rx * (1 - g), ry * (1 - g))
            ctx.set_source_rgba(*hexc("#8a5a1e", 0.55 * (1 - g * 2.5)))
            ctx.fill()
    else:
        # tee collar
        ctx.new_path()
        ctx.move_to(-48, sh_y - 22)
        ctx.curve_to(-30, sh_y + 22, 30, sh_y + 22, 48, sh_y - 22)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(6)
        ctx.stroke()
        if musc > 0.2:  # chest line
            for side in (-1, 1):
                ctx.new_path()
                ctx.move_to(side * 12, sh_y + 70)
                ctx.curve_to(side * 40, sh_y + 92, side * 80, sh_y + 86, side * (sw - 30), sh_y + 60)
                ctx.set_source_rgba(*INK, 0.45 * musc)
                ctx.set_line_width(5)
                ctx.stroke()

    hands = {}
    for side in (-1, 1):
        hands[side] = draw_arm(side)

    # held prop (drawn by caller-supplied function in hand space)
    if p["hold"]:
        side, fn = p["hold"]
        hx, hy = hands[side]
        ctx.save()
        ctx.translate(hx, hy)
        fn(ctx)
        ctx.restore()

    # ---- neck + head
    head_y = -640 + slouch * 22
    head_x = 0
    tube(ctx, 0, sh_y - 10, head_x, head_y + 120, 62, hexc(SKIN))
    if g < 0.4:  # hood bunched behind the neck
        ctx.new_path()
        ctx.move_to(-92, sh_y - 14)
        ctx.curve_to(-70, sh_y - 64, 70, sh_y - 64, 92, sh_y - 14)
        ctx.curve_to(50, sh_y - 30, -50, sh_y - 30, -92, sh_y - 14)
        ctx.close_path()
        fill_stroke(ctx, mixc("#e2a83c", "#c98f2a", 0.5))
    draw_head(ctx, head_x, head_y, g, p, t, skin_bad, tired)

    ctx.restore()  # lean
    ctx.restore()


def draw_head(ctx, hx, hy, g, p, t, skin_bad, tired):
    ctx.save()
    ctx.translate(hx, hy)
    # ears
    for side in (-1, 1):
        ellipse(ctx, side * 142, 10, 22, 32)
        fill_stroke(ctx, hexc(SKIN))
    # head: slightly egg-shaped, wider jaw when g is low (puffy)
    puff = clamp(1 - g * 1.3)
    ctx.new_path()
    ctx.move_to(0, -170)
    ctx.curve_to(95, -170, 142, -110, 142, -10)
    ctx.curve_to(142 + puff * 12, 95, 85 + puff * 25, 165, 0, 168 + puff * 8)
    ctx.curve_to(-85 - puff * 25, 165, -142 - puff * 12, 95, -142, -10)
    ctx.curve_to(-142, -110, -95, -170, 0, -170)
    ctx.close_path()
    fill_stroke(ctx, hexc(SKIN))
    if g > 0.55:  # jawline shading as the face slims
        k = clamp((g - 0.55) / 0.45)
        for side in (-1, 1):
            ctx.new_path()
            ctx.move_to(side * 118, 70)
            ctx.curve_to(side * 100, 120, side * 60, 150, side * 30, 158)
            ctx.set_source_rgba(*hexc(SKIN_SH, 0.8 * k))
            ctx.set_line_width(8)
            ctx.stroke()

    # stubble
    stub = clamp(1 - g * 1.7)
    if stub > 0:
        ctx.set_source_rgba(*hexc("#4a3426", 0.75 * stub))
        for sx, sy in STUB:
            ctx.arc(sx, sy, 3.2, 0, 2 * math.pi)
            ctx.fill()
    # acne
    n = int(len(ACNE) * skin_bad)
    for ax, ay, r in ACNE[:n]:
        ctx.arc(ax, ay, r, 0, 2 * math.pi)
        ctx.set_source_rgba(*hexc("#e0504a", 0.9))
        ctx.fill()
        ctx.arc(ax - r * 0.25, ay - r * 0.25, r * 0.38, 0, 2 * math.pi)
        ctx.set_source_rgba(*hexc("#ffe6a8", 0.95))
        ctx.fill()
    # cheeks blush when healthy
    if g > 0.6:
        for side in (-1, 1):
            ellipse(ctx, side * 88, 62, 26, 14)
            ctx.set_source_rgba(*hexc("#ff8f7a", 0.35))
            ctx.fill()

    face = p["face"]
    # eyes behind glasses
    lx, ly = p["look"]
    for side in (-1, 1):
        ex, ey = side * 60, -8
        wide = face in ("shock", "scared")
        ellipse(ctx, ex, ey, 30, 32 if not wide else 36)
        fill_stroke(ctx, hexc("#ffffff"), lw=5)
        pr = 13 if not wide else 8
        ctx.arc(ex + lx * 10, ey + ly * 8 + 3, pr, 0, 2 * math.pi)
        ctx.set_source_rgb(*INK)
        ctx.fill()
        ctx.arc(ex + lx * 10 - 4, ey + ly * 8 - 2, 4, 0, 2 * math.pi)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill()
        # eyelids: tired droop, blink
        lid = max(p["blink"], {"tired": 0.42 * tired + 0.1, "sad": 0.4, "angry": 0.3, "determined": 0.28,
                               "happy": 0.12, "smug": 0.38, "shock": 0.0, "scared": 0.0}.get(face, 0.15))
        if lid > 0.02:
            ctx.save()
            ellipse(ctx, ex, ey, 31, 33 if not wide else 37)
            ctx.clip()
            ctx.rectangle(ex - 40, ey - 40, 80, 80 * lid)
            ctx.set_source_rgba(*hexc(SKIN))
            ctx.fill_preserve()
            ctx.restore()
            ctx.new_path()
            ctx.move_to(ex - 30, ey - 34 + 66 * lid)
            ctx.line_to(ex + 30, ey - 34 + 66 * lid)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(5)
            ctx.stroke()
        # eye bags
        if tired > 0.1:
            ctx.new_path()
            ctx.arc(ex, ey + 30, 24, 0.25 * math.pi, 0.75 * math.pi)
            ctx.set_source_rgba(*hexc("#8a5a8c", 0.7 * tired))
            ctx.set_line_width(5)
            ctx.stroke()
    # glasses — thick round frames (the signature); sleeker later
    fw = 9 if g < 0.6 else 6
    fcol = hexc("#1c1c22") if g < 0.6 else hexc("#3a2a20")
    for side in (-1, 1):
        ctx.new_path()
        ctx.arc(side * 60, -8, 48, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.12)
        ctx.fill_preserve()
        ctx.set_source_rgba(*fcol)
        ctx.set_line_width(fw)
        ctx.stroke()
        ctx.new_path()
        ctx.move_to(side * 108, -16)
        ctx.line_to(side * 140, -22)
        ctx.stroke()
        # lens glint
        ctx.new_path()
        ctx.arc(side * 60, -8, 38, -2.4, -1.9)
        ctx.set_source_rgba(1, 1, 1, 0.8)
        ctx.set_line_width(5)
        ctx.stroke()
    ctx.new_path()
    ctx.move_to(-12, -14)
    ctx.curve_to(-6, -22, 6, -22, 12, -14)
    ctx.set_source_rgba(*fcol)
    ctx.set_line_width(fw)
    ctx.stroke()
    if g < 0.3:  # tape on the bridge
        ctx.rectangle(-12, -24, 24, 16)
        fill_stroke(ctx, hexc("#f4f0e0"), lw=3)

    # brows
    bshape = {"tired": (4, 2), "sad": (-14, 6), "angry": (16, -4), "determined": (14, -2), "shock": (-6, -22),
              "scared": (-14, -18), "happy": (0, -8), "smug": (8, -6)}.get(face, (0, 0))
    for side in (-1, 1):
        tilt, lift = bshape
        ctx.new_path()
        ctx.move_to(side * 30, -70 + lift + tilt * 0.6)
        ctx.line_to(side * 92, -70 + lift - tilt * 0.6)
        ctx.set_source_rgba(*hexc("#4a3022"))
        ctx.set_line_width(13)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()

    # nose
    ctx.new_path()
    ctx.move_to(-10, 38)
    ctx.curve_to(-18, 58, 0, 66, 14, 56)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(5)
    ctx.stroke()

    # mouth
    m = clamp(p["mouth"])
    my = 100
    if face in ("shock", "scared"):
        ellipse(ctx, 0, my + 4, 22 + m * 6, 26 + m * 10)
        fill_stroke(ctx, hexc("#5a1e1e"), lw=5)
    elif face in ("happy", "smug") and m < 0.15:
        ctx.new_path()
        if face == "happy":
            ctx.move_to(-46, my - 6)
            ctx.curve_to(-26, my + 34, 26, my + 34, 46, my - 6)
            ctx.close_path()
            fill_stroke(ctx, hexc("#ffffff"), lw=5)
        else:
            ctx.move_to(-34, my + 8)
            ctx.curve_to(-6, my + 22, 22, my + 10, 40, my - 8)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(6)
            ctx.stroke()
    elif face == "determined" and m < 0.15:
        ctx.rectangle(-36, my - 6, 72, 26)
        fill_stroke(ctx, hexc("#ffffff"), lw=5)
        for k in (-12, 12):
            ctx.new_path()
            ctx.move_to(k, my - 6)
            ctx.line_to(k, my + 20)
            ctx.set_line_width(3)
            ctx.stroke()
    else:
        curve = {"sad": -14, "tired": -4, "angry": -10, "happy": 14, "smug": 8}.get(face, 0)
        if m > 0.05:
            ctx.new_path()
            ctx.move_to(-30, my)
            ctx.curve_to(-20, my + 8 + 30 * m, 20, my + 8 + 30 * m, 30, my)
            ctx.curve_to(16, my - 6 - curve * 0.3, -16, my - 6 - curve * 0.3, -30, my)
            ctx.close_path()
            fill_stroke(ctx, hexc("#5a1e1e"), lw=5)
        else:
            ctx.new_path()
            ctx.move_to(-30, my + curve * -0.2)
            ctx.curve_to(-12, my + curve, 12, my + curve, 30, my + curve * -0.2)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(6)
            ctx.stroke()

    draw_hair(ctx, g, t)
    ctx.restore()


def draw_hair(ctx, g, t):
    if g < 0.55:
        # greasy mop, flopping over the forehead
        col = mixc("#3b2a1e", "#5a3e2a", g)
        ctx.new_path()
        ctx.move_to(-150, -20)
        ctx.curve_to(-170, -120, -110, -205, 0, -205)
        ctx.curve_to(110, -205, 172, -120, 150, -20)
        # fringe strands
        pts = [(118, -70), (92, -40), (70, -80), (40, -44), (14, -86), (-20, -50), (-44, -90), (-76, -52),
               (-100, -86), (-130, -40)]
        for i, (px, py) in enumerate(pts):
            ctx.line_to(px, py + math.sin(t * 2 + i) * 2)
        ctx.close_path()
        fill_stroke(ctx, col)
        # grease shine
        ctx.new_path()
        ctx.move_to(-60, -176)
        ctx.curve_to(-20, -190, 30, -190, 66, -172)
        ctx.set_source_rgba(1, 1, 1, 0.35 * (1 - g))
        ctx.set_line_width(9)
        ctx.stroke()
    else:
        # clean textured quiff with faded sides
        col = hexc("#3b2a1e")
        ctx.new_path()
        ctx.move_to(-140, -60)
        ctx.curve_to(-150, -150, -90, -200, -10, -214)
        ctx.curve_to(60, -236, 140, -196, 146, -120)
        ctx.curve_to(148, -90, 144, -70, 140, -60)
        ctx.curve_to(110, -132, 40, -136, -20, -128)
        ctx.curve_to(-80, -122, -120, -104, -140, -60)
        ctx.close_path()
        fill_stroke(ctx, col)
        for side in (-1, 1):  # fade
            ctx.new_path()
            ctx.move_to(side * 140, -60)
            ctx.line_to(side * 143, 0)
            ctx.set_source_rgba(*hexc("#3b2a1e", 0.35))
            ctx.set_line_width(14)
            ctx.stroke()
        ctx.new_path()
        ctx.move_to(-40, -196)
        ctx.curve_to(0, -214, 50, -214, 90, -190)
        ctx.set_source_rgba(1, 1, 1, 0.25)
        ctx.set_line_width(7)
        ctx.stroke()


def draw_stink(ctx, x, y, s, t, amount=1.0, flies=3):
    """Green stink wiggles + buzzing flies around a point (the head)."""
    if amount <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for i, (ox, ph) in enumerate(((-190, 0.0), (190, 1.7), (-230, 3.1), (230, 4.4))):
        ctx.new_path()
        y0 = 120 - ((t * 60 + i * 50) % 200)
        for k in range(14):
            yy = y0 - k * 10
            xx = ox + math.sin(yy * 0.08 + t * 4 + ph) * 12
            (ctx.move_to if k == 0 else ctx.line_to)(xx, yy)
        ctx.set_source_rgba(0.45, 0.72, 0.25, 0.75 * amount)
        ctx.set_line_width(9)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    for i in range(flies):
        a = t * (3.1 + i * 0.7) + i * 2.1
        fx = math.cos(a) * (210 + 30 * math.sin(t * 5 + i))
        fy = math.sin(a * 1.3) * 120 - 60
        for side in (-1, 1):
            ellipse(ctx, fx + side * 9, fy - 9, 9, 6, side * 0.6 + math.sin(t * 60 + i) * 0.4)
            ctx.set_source_rgba(1, 1, 1, 0.8)
            ctx.fill_preserve()
            ctx.set_source_rgba(*INK, 0.8)
            ctx.set_line_width(2)
            ctx.stroke()
        ctx.arc(fx, fy, 7, 0, 2 * math.pi)
        ctx.set_source_rgb(*INK)
        ctx.fill()
    ctx.restore()


def prop_can(ctx, crushed=0.0, col="#2dc653"):
    """Energy drink can in hand space."""
    ctx.save()
    ctx.translate(0, -30)
    ctx.rectangle(-22, -38, 44, 76 - crushed * 20)
    fill_stroke(ctx, hexc(col), lw=5)
    ctx.rectangle(-22, -38, 44, 10)
    fill_stroke(ctx, hexc("#c8c8d0"), lw=4)
    ctx.new_path()
    ctx.move_to(-10, 0)
    ctx.line_to(4, -14)
    ctx.line_to(0, 2)
    ctx.line_to(12, -2)
    ctx.set_source_rgb(0.05, 0.05, 0.05)
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.restore()


def prop_phone(ctx, lit=True):
    ctx.save()
    ctx.translate(0, -40)
    ctx.rectangle(-28, -50, 56, 100)
    fill_stroke(ctx, hexc("#1d1d24"), lw=5)
    if lit:
        ctx.rectangle(-21, -42, 42, 82)
        ctx.set_source_rgba(*hexc("#8fd3ff"))
        ctx.fill()
    ctx.restore()


def prop_card(ctx):
    """The wedding invitation, in hand."""
    ctx.save()
    ctx.translate(0, -70)
    ctx.rotate(-0.12)
    ctx.rectangle(-64, -84, 128, 168)
    fill_stroke(ctx, hexc("#fbf3e4"), lw=5)
    ctx.rectangle(-52, -72, 104, 144)
    ctx.set_source_rgba(*hexc("#d4a84a"))
    ctx.set_line_width(3)
    ctx.stroke()
    # little heart
    ctx.new_path()
    ctx.move_to(0, -20)
    ctx.curve_to(-30, -48, -40, -6, 0, 18)
    ctx.curve_to(40, -6, 30, -48, 0, -20)
    ctx.set_source_rgba(*hexc("#e4566a"))
    ctx.fill()
    ctx.restore()
