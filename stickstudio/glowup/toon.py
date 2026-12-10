"""DEX — the flat-cartoon lead of the 30-day glow-up series.

One parametric character drawn with pycairo, cel-shaded (lit from screen-left). `g` (0..1) is the glow-up
amount and drives everything: belly, sallow/oily skin, acne + whiteheads, neckbeard, double chin, unibrow,
greasy hair + dandruff, eye bags, yellow teeth, the holey stained hoodie, posture, muscle and outfit.
Origin = between the feet on the floor; +y is down; ~860 px tall at s=1.
"""
import math
import random

import cairo

INK = (0.13, 0.09, 0.07)
LW = 7.0
SHADE = 0.24          # cel shadow strength
_SK = None            # current skin colour (set per draw from g)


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


def _sk():
    return _SK or hexc("#f4b78a")


def fill_stroke(ctx, fill, lw=LW, ink=INK, shade=0.0):
    """Fill + optional cel shadow on the right side (hard step) + soft rim light on the left, then ink."""
    ctx.set_source_rgba(*fill) if len(fill) == 4 else ctx.set_source_rgb(*fill)
    ctx.fill_preserve()
    if shade > 0:
        x0, y0, x1, y1 = ctx.path_extents()
        g = cairo.LinearGradient(x0, y0, x1, y1 * 0.3 + y0 * 0.7)
        g.add_color_stop_rgba(0.0, 1, 1, 1, 0.16 * shade / SHADE)
        g.add_color_stop_rgba(0.14, 1, 1, 1, 0.0)
        g.add_color_stop_rgba(0.60, 0.25, 0.1, 0.2, 0.0)
        g.add_color_stop_rgba(0.63, 0.25, 0.1, 0.2, shade)
        g.add_color_stop_rgba(1.0, 0.25, 0.1, 0.2, shade * 1.25)
        ctx.set_source(g)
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


def tube(ctx, x1, y1, x2, y2, w, fill, lw=LW, shade=SHADE):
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
    fill_stroke(ctx, fill, lw, shade=shade)


def dot(ctx, x, y, r, col):
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source_rgba(*col)
    ctx.fill()


# fixed spot layouts so nothing flickers between frames
_rng = random.Random(7)
ACNE = [(_rng.uniform(-125, 125), _rng.uniform(-125, 120), _rng.uniform(6, 14)) for _ in range(60)]
ACNE = [(x, y, r) for x, y, r in ACNE if (x / 138) ** 2 + (y / 155) ** 2 < 0.9
        and not (abs(abs(x) - 62) < 50 and abs(y + 10) < 50) and not (abs(x) < 40 and 80 < y < 125)][:34]
BIG_ZITS = [(22, 50, 17), (-96, 40, 15), (70, -110, 13), (-30, 140, 13)]   # nose, cheek, forehead, chin
STUB = [(_rng.uniform(-125, 125), _rng.uniform(30, 175)) for _ in range(220)]
STUB = [(x, y) for x, y in STUB if (x / 145) ** 2 + (y / 175) ** 2 < 0.95 and not (abs(x) < 48 and 72 < y < 120)]
NECKBEARD = [(_rng.uniform(-60, 60), _rng.uniform(150, 215), _rng.uniform(-0.6, 0.6)) for _ in range(40)]
BHAIR = [(_rng.uniform(-80, 80), _rng.uniform(-50, 40), _rng.uniform(0, math.pi)) for _ in range(30)]
DANDRUFF = [(_rng.uniform(-150, 150), _rng.uniform(-470, -400)) for _ in range(26)]
STAINS = [(-50, -360, 26, 16, "#8a5a1e"), (60, -300, 18, 13, "#c0392b"), (-10, -250, 14, 10, "#8a5a1e"),
          (38, -405, 12, 9, "#d4a017"), (-80, -290, 10, 14, "#6b8e23")]
HOLES = [(78, -350, 13, 10), (-62, -230, 10, 8)]


def default_pose():
    # arm angles in degrees from straight down; + rotates the arm outward (away from the body)
    return dict(l_up=12, l_lo=8, r_up=12, r_lo=8, lean=0.0, bob=0.0, squash=0.0, hold=None,
                face="tired", mouth=0.0, look=(0.0, 0.0), blink=0.0, breathe=True, l_leg=0.0, r_leg=0.0,
                shadow=True, red=0.0, mask=0.0, foam=0.0, hands=None, arm_len=1.0, no_legs=False,
                no_torso=False, leg_spread=0.0, elbow="out", hair="auto", shave=0.0,
                unibrow=True, outfit="auto")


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
    global _SK
    p = default_pose()
    if pose:
        p.update(pose)
    belly = clamp(1 - g * 1.25)          # 1 = big belly, 0 = flat
    musc = clamp((g - 0.45) / 0.55)      # muscle comes in during the second half
    skin_bad = clamp(1 - g * 1.6)        # acne fades fast
    tired = clamp(1 - g * 1.4)
    slouch = clamp(1 - g * 1.5)
    gross = clamp(1 - g * 2.2)           # the worst stuff (holes, neckbeard, unibrow) goes first
    _SK = mixc("#f4b78a", "#d8c08c", 0.55 * gross)   # sallow, no-sunlight skin early on
    if p["breathe"]:
        p["bob"] += math.sin(t * 2.4) * 4
    if p["face"] not in ("shock", "scared") and ((t + 1.7) % 3.9) < 0.11:
        p["blink"] = 1.0
    outfit = p["outfit"]
    hoodie = (g < 0.4) if outfit == "auto" else (outfit == "hoodie")
    long_sleeves = hoodie or outfit in ("fresh", "neon", "suit")
    top = {"hoodie": hexc("#d9a23a"), "neon": hexc("#9dff2e"), "fresh": hexc("#22304f"), "suit": hexc("#1b1b22")}.get(
        outfit, mixc("#d9a23a", "#2bb3a8", clamp((g - 0.35) / 0.3)))   # stained mustard hoodie -> fresh teal tee

    world = ctx.get_matrix()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s * (1 - p["squash"] * 0.25))

    # ground contact shadow
    ctx.save()
    if not p["shadow"]:
        ctx.scale(0.0001, 0.0001)
    ctx.scale(1, 0.16)
    gsh = cairo.RadialGradient(0, 0, 40, 0, 0, 220 + belly * 30)
    gsh.add_color_stop_rgba(0, 0, 0, 0, 0.45)
    gsh.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.arc(0, 0, 220 + belly * 30, 0, 2 * math.pi)
    ctx.set_source(gsh)
    ctx.fill()
    ctx.restore()
    ctx.translate(0, p["bob"] * 0.3)

    # ---- legs
    pants = {"fresh": hexc("#2a3550"), "neon": hexc("#ff4fb0"), "hoodie": hexc("#7d7f86"), "suit": hexc("#1b1b22")}.get(
        outfit, mixc("#7d7f86", "#2f4a73", clamp((g - 0.3) / 0.4)))
    hip_y = -175
    for side in ((-1, 1) if not p["no_legs"] else ()):
        lift = p["l_leg" if side < 0 else "r_leg"]   # 0 = standing, 1 = knee up (running)
        hx = side * (52 + belly * 12)
        fx = side * (58 + belly * 10)
        fy = -38 - lift * 120
        if p["leg_spread"] > 0:  # lying on a bench seen from above: knees out, feet planted wide
            sp = p["leg_spread"]
            fx = side * (58 + sp)
            kx, ky = side * (60 + sp * 0.75), hip_y + 70 - lift * 40
            tube(ctx, hx, hip_y, kx, ky, 72 + belly * 12, pants)
            tube(ctx, kx, ky, fx, fy, 64 + belly * 10, pants)
        elif lift > 0.02:  # bent leg: thigh to a knee pushed out/forward, shin back down
            kx, ky = hx + side * 30 * lift, hip_y + 80 - lift * 40
            tube(ctx, hx, hip_y, kx, ky, 70 + belly * 12, pants)
            tube(ctx, kx, ky, fx, fy, 64 + belly * 10, pants)
        else:
            tube(ctx, hx, hip_y, fx, fy, 70 + belly * 12, pants)
        if gross > 0.3 and side == 1:  # sweatpant stain
            ellipse(ctx, fx - 4, -110 - lift * 60, 16, 22)
            ctx.set_source_rgba(*hexc("#5a5040", 0.5 * gross))
            ctx.fill()
    # socks (mismatched when gross) + shoes (crusty slides -> clean sneakers)
    for side in ((-1, 1) if not p["no_legs"] else ()):
        fx = side * (62 + belly * 10 + (p["leg_spread"] - 4 if p["leg_spread"] > 0 else 0))
        dy = -p["l_leg" if side < 0 else "r_leg"] * 120
        if gross > 0.3:
            ctx.rectangle(fx - 28, -52 + dy, 56, 26)
            fill_stroke(ctx, hexc("#e8e8e8" if side < 0 else "#e04a8a"), lw=5)
        ellipse(ctx, fx + side * 8, -20 + dy, 60, 26)
        fill_stroke(ctx, hexc("#ffffff") if outfit == "fresh" else (hexc("#101014") if outfit == "suit" else
                    mixc("#4a4a52", "#ffffff", g)), shade=SHADE)
        ctx.new_path()
        ctx.move_to(fx + side * 8 - 54, -10 + dy)
        ctx.line_to(fx + side * 8 + 54, -10 + dy)
        ctx.set_source_rgba(*hexc("#c94a3a" if (g > 0.5 or outfit == "fresh") else "#2a2a30"))
        ctx.set_line_width(7)
        ctx.stroke()

    lean = p["lean"] + slouch * 0.06
    ctx.save()
    ctx.translate(0, hip_y)
    ctx.rotate(lean * 0.25)
    ctx.translate(0, -hip_y)
    ctx.translate(0, p["bob"] * 0.7)

    # ---- torso
    sh_y = -455 + slouch * 14
    sw = 118 + musc * 42 - belly * 4 - slouch * 8
    ww = 98 + belly * 92 - musc * 10
    arms = {}
    L1, L2 = 150 * p["arm_len"], 135 * p["arm_len"]
    for side, key in ((-1, "l"), (1, "r")):
        sx, sy = side * (sw - 14), sh_y + 24
        if p["hands"] and side in p["hands"]:
            # world-space hand target -> local, then 2-bone IK with the elbow flared outward
            wx, wy = p["hands"][side]
            dx, dy = world.transform_point(wx, wy)
            tx, ty = ctx.device_to_user(dx, dy)
            vx, vy = tx - sx, ty - sy
            dist = max(1e-3, min(math.hypot(vx, vy), L1 + L2 - 1e-3))
            base = math.atan2(vy, vx)
            ca = max(-1, min(1, (L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist)))
            best = None
            for bend in (1, -1):
                a = base + bend * math.acos(ca)
                ex, ey = sx + math.cos(a) * L1, sy + math.sin(a) * L1
                score = ex * side + (ey * 1.5 if p["elbow"] == "down" else 0)
                if best is None or score > best[2]:
                    best = (ex, ey, score)
            ex, ey = best[0], best[1]
            hx_, hy_ = sx + math.cos(base) * dist, sy + math.sin(base) * dist
            arms[side] = ((sx, sy), (ex, ey), (hx_, hy_))
        else:
            arms[side] = arm_points(side, sx, sy, p[key + "_up"], p[key + "_lo"], L1, L2)

    def draw_arm(side):
        (sx, sy), (ex, ey), (hx, hy) = arms[side]
        w = 52 + musc * 16 + belly * 6
        tube(ctx, sx, sy, ex, ey, w, _sk())
        tube(ctx, ex, ey, hx, hy, w - 6, _sk())
        if long_sleeves:  # long sleeves to the wrist
            tube(ctx, sx, sy, ex, ey, w + 16, top)
            tube(ctx, ex, ey, lerp(ex, hx, 0.8), lerp(ey, hy, 0.8), w + 10, top)
            if gross > 0.3:  # sweat patch near the armpit
                ellipse(ctx, lerp(sx, ex, 0.25), lerp(sy, ey, 0.25) + 10, 20, 26)
                ctx.set_source_rgba(0.35, 0.25, 0.05, 0.35 * gross)
                ctx.fill()
        else:
            tube(ctx, sx, sy, lerp(sx, ex, 0.35), lerp(sy, ey, 0.35), w + 16, top)
        if musc > 0.3:  # bicep line
            ctx.new_path()
            ctx.arc(lerp(sx, ex, 0.55), lerp(sy, ey, 0.55), w * 0.3, 0.3, 1.6)
            ctx.set_source_rgba(*INK, 0.5)
            ctx.set_line_width(4)
            ctx.stroke()
        ellipse(ctx, hx, hy + 6, 33, 35)
        fill_stroke(ctx, _sk(), shade=SHADE)
        if gross > 0.3:  # cheese-dust fingertips
            for k in range(3):
                dot(ctx, hx - 14 + k * 14, hy + 32, 8, hexc("#ff8c1a", 0.9 * gross))
        return hx, hy

    if not p["no_torso"]:
        # torso shape
        ctx.new_path()
        ctx.move_to(-sw, sh_y + 30)
        ctx.curve_to(-sw - 6, sh_y - 8, -sw + 30, sh_y - 22, -60, sh_y - 24)
        ctx.line_to(60, sh_y - 24)
        ctx.curve_to(sw - 30, sh_y - 22, sw + 6, sh_y - 8, sw, sh_y + 30)
        ctx.curve_to(ww + 10, -330, ww + 20, -240, ww - 10 * (1 - belly), -190)
        ctx.curve_to(ww * 0.5, -168, -ww * 0.5, -168, -ww + 10 * (1 - belly), -190)
        ctx.curve_to(-ww - 20, -240, -ww - 10, -330, -sw, sh_y + 30)
        ctx.close_path()
        fill_stroke(ctx, top, shade=SHADE)
        if outfit == "fresh":
            ctx.new_path()  # white tee showing between the open jacket
            ctx.move_to(-46, sh_y - 20)
            ctx.curve_to(-30, sh_y + 14, 30, sh_y + 14, 46, sh_y - 20)
            ctx.line_to(60, -196)
            ctx.line_to(-60, -196)
            ctx.close_path()
            fill_stroke(ctx, hexc("#f4f6fa"), lw=6)
            for side in (-1, 1):  # jacket edges + zip line
                ctx.new_path()
                ctx.move_to(side * 46, sh_y - 20)
                ctx.line_to(side * 60, -196)
                ctx.set_source_rgba(0.75, 0.78, 0.85, 1)
                ctx.set_line_width(6)
                ctx.stroke()
            ctx.rectangle(-ww - 6, -214, ww * 2 + 12, 22)   # ribbed hem
            ctx.set_source_rgba(0.1, 0.13, 0.25, 1)
            ctx.fill()
        if outfit == "suit":
            ctx.new_path()  # white shirt V between the lapels
            ctx.move_to(-50, sh_y - 20)
            ctx.line_to(50, sh_y - 20)
            ctx.line_to(0, -300)
            ctx.close_path()
            fill_stroke(ctx, hexc("#f6f7fb"), lw=6)
            ctx.new_path()  # red tie
            ctx.move_to(-14, sh_y - 10)
            ctx.line_to(14, sh_y - 10)
            ctx.line_to(22, -330)
            ctx.line_to(0, -300)
            ctx.line_to(-22, -330)
            ctx.close_path()
            fill_stroke(ctx, hexc("#d42a3a"), lw=5)
            for side in (-1, 1):  # lapels
                ctx.new_path()
                ctx.move_to(side * 50, sh_y - 20)
                ctx.line_to(side * 80, sh_y + 60)
                ctx.line_to(side * 10, -290)
                ctx.set_source_rgba(0.35, 0.35, 0.42, 1)
                ctx.set_line_width(6)
                ctx.stroke()
            for k in range(2):  # buttons
                ctx.arc(0, -270 + k * 40, 7, 0, 2 * math.pi)
                ctx.set_source_rgba(0.6, 0.6, 0.68, 1)
                ctx.fill()
        if outfit == "neon":
            for side in (-1, 1):
                ctx.new_path()
                ctx.move_to(side * (sw - 30), sh_y + 30)
                ctx.line_to(side * (ww - 16), -200)
                ctx.set_source_rgba(1, 0.3, 0.7, 1)
                ctx.set_line_width(14)
                ctx.stroke()

        if hoodie:
            # fabric folds
            for fy in (-330, -280):
                ctx.new_path()
                ctx.move_to(ww * 0.45, fy)
                ctx.curve_to(ww * 0.7, fy + 8, ww * 0.85, fy + 4, ww * 0.95, fy - 10)
                ctx.set_source_rgba(*INK, 0.35)
                ctx.set_line_width(4)
                ctx.stroke()
            # pocket + strings
            ctx.new_path()
            ctx.move_to(-74, -300)
            ctx.line_to(74, -300)
            ctx.line_to(88, -236)
            ctx.line_to(-88, -236)
            ctx.close_path()
            fill_stroke(ctx, mixc("#d9a23a", "#b5821f", 0.6), lw=5)
            for side in (-1, 1):
                sx2 = side * 30 + math.sin(t * 3 + side) * 3
                ctx.new_path()
                ctx.move_to(side * 26, sh_y - 14)
                ctx.line_to(sx2, sh_y + 70 + (12 if side > 0 else 0) * gross)
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(5)
                ctx.stroke()
                ellipse(ctx, sx2, sh_y + 78 + (12 if side > 0 else 0) * gross, 7, 9)
                fill_stroke(ctx, hexc("#ffffff"), lw=3)
            for sx_, sy_, rx, ry, col in STAINS:
                k = clamp(1 - g * 2.5)
                if k < 0.02:
                    continue
                ellipse(ctx, sx_, sy_, rx * k, ry * k)
                ctx.set_source_rgba(*hexc(col, 0.55 * k))
                ctx.fill()
                ellipse(ctx, sx_ + rx * 0.5 * k, sy_ + ry * 0.9 * k, rx * 0.3 * k, ry * 0.3 * k)
                ctx.fill()
            for hx_, hy_, rx, ry in HOLES:  # holes showing skin
                if gross > 0.2:
                    ellipse(ctx, hx_, hy_, rx * gross, ry * gross)
                    fill_stroke(ctx, _sk(), lw=4)
        else:
            ctx.new_path()
            ctx.move_to(-48, sh_y - 22)
            ctx.curve_to(-30, sh_y + 22, 30, sh_y + 22, 48, sh_y - 22)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(6)
            ctx.stroke()
            if musc > 0.2:
                for side in (-1, 1):
                    ctx.new_path()
                    ctx.move_to(side * 12, sh_y + 70)
                    ctx.curve_to(side * 40, sh_y + 92, side * 80, sh_y + 86, side * (sw - 30), sh_y + 60)
                    ctx.set_source_rgba(*INK, 0.45 * musc)
                    ctx.set_line_width(5)
                    ctx.stroke()

        # belly hanging out under a too-short hoodie
        if belly > 0.55:
            k = (belly - 0.55) / 0.45
            ellipse(ctx, 0, -190 + 10 * k, (ww - 18) * k + 30, 46 * k + 6)
            fill_stroke(ctx, _sk(), shade=SHADE)
            ctx.set_source_rgba(*hexc("#5b3a26"))
            for bx, by, ang in BHAIR[: int(26 * k)]:
                px, py = bx * k * 1.1, -186 + by * 0.6 * k
                ctx.new_path()
                ctx.move_to(px, py)
                ctx.curve_to(px + 3, py - 3, px + math.cos(ang) * 8, py + math.sin(ang) * 4, px + math.cos(ang) * 9,
                             py + math.sin(ang) * 7)
                ctx.set_line_width(2.6)
                ctx.stroke()
            ellipse(ctx, 0, -182, 7, 5)
            ctx.set_source_rgba(*INK, 0.75)
            ctx.fill()
            ctx.new_path()  # hem riding up over the belly
            ctx.move_to(-ww + 6, -214)
            ctx.curve_to(-ww * 0.4, -226, ww * 0.4, -226, ww - 6, -214)
            ctx.set_source_rgba(*top)
            ctx.set_line_width(20)
            ctx.stroke()
            ctx.new_path()
            ctx.move_to(-ww + 6, -204)
            ctx.curve_to(-ww * 0.4, -216, ww * 0.4, -216, ww - 6, -204)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(5)
            ctx.stroke()

    hands = {}
    for side in (-1, 1):
        hands[side] = draw_arm(side)
    if p["hold"]:
        side, fn = p["hold"]
        hx, hy = hands[side]
        ctx.save()
        ctx.translate(hx, hy)
        fn(ctx)
        ctx.restore()

    # ---- neck + head (head pushed forward/down by the slouch)
    head_y = -640 + slouch * 30
    tube(ctx, 0, sh_y - 10, 0, head_y + 120, 70 + gross * 14, _sk())
    if hoodie:  # hood bunched behind the neck
        ctx.new_path()
        ctx.move_to(-96, sh_y - 14)
        ctx.curve_to(-72, sh_y - 66, 72, sh_y - 66, 96, sh_y - 14)
        ctx.curve_to(50, sh_y - 30, -50, sh_y - 30, -96, sh_y - 14)
        ctx.close_path()
        fill_stroke(ctx, mixc("#d9a23a", "#b5821f", 0.5), shade=SHADE)
        if gross > 0.2:  # dandruff on the shoulders
            for dx, dy in DANDRUFF[: int(len(DANDRUFF) * gross)]:
                dot(ctx, dx, dy + (sh_y + 455), 3.4, (1, 1, 1, 0.95))
    draw_head(ctx, 0, head_y, g, p, t, skin_bad, tired, gross)

    ctx.restore()  # lean
    ctx.restore()


def draw_head(ctx, hx, hy, g, p, t, skin_bad, tired, gross):
    ctx.save()
    ctx.translate(hx, hy)
    for side in (-1, 1):  # ears
        ellipse(ctx, side * 142, 10, 22, 32)
        fill_stroke(ctx, _sk(), shade=SHADE * 0.6)
    puff = clamp(1 - g * 1.3)
    # double chin first (behind the face)
    if puff > 0.3:
        ellipse(ctx, 0, 168 + 16 * puff, 92 * puff, 34 * puff)
        fill_stroke(ctx, _sk(), shade=SHADE)
    ctx.new_path()
    ctx.move_to(0, -170)
    ctx.curve_to(95, -170, 142, -110, 142, -10)
    ctx.curve_to(142 + puff * 14, 95, 85 + puff * 28, 165, 0, 168 + puff * 8)
    ctx.curve_to(-85 - puff * 28, 165, -142 - puff * 14, 95, -142, -10)
    ctx.curve_to(-142, -110, -95, -170, 0, -170)
    ctx.close_path()
    fill_stroke(ctx, _sk(), shade=SHADE)
    if g > 0.55:  # jawline as the face slims
        k = clamp((g - 0.55) / 0.45)
        for side in (-1, 1):
            ctx.new_path()
            ctx.move_to(side * 118, 70)
            ctx.curve_to(side * 100, 120, side * 60, 150, side * 30, 158)
            ctx.set_source_rgba(*hexc("#c98a60", 0.8 * k))
            ctx.set_line_width(8)
            ctx.stroke()
    # oily T-zone shine
    if gross > 0.1:
        for ex_, ey_, rx, ry in ((-20, -120, 34, 12), (18, 52, 10, 7), (-70, 46, 14, 7)):
            ellipse(ctx, ex_, ey_, rx, ry, -0.2)
            ctx.set_source_rgba(1, 1, 0.9, 0.55 * gross)
            ctx.fill()

    # stubble + neckbeard
    stub = clamp(1 - g * 1.7) * (1 - clamp(p["shave"]))
    if stub > 0:
        for sx, sy in STUB:
            dot(ctx, sx, sy, 3.3, hexc("#3f2c20", 0.8 * stub))
        if gross > 0.2 and p["shave"] < 0.5:
            ctx.set_source_rgba(*hexc("#3f2c20", 0.9 * gross))
            for nx, ny, a in NECKBEARD:
                ctx.new_path()
                ctx.move_to(nx, ny)
                ctx.line_to(nx + math.sin(a) * 10, ny + 14)
                ctx.set_line_width(3)
                ctx.stroke()
    # acne: field + a few big whiteheads
    n = int(len(ACNE) * skin_bad)
    for ax, ay, r in ACNE[:n]:
        dot(ctx, ax, ay, r * 1.5, hexc("#e0504a", 0.28))
        dot(ctx, ax, ay, r, hexc("#d9443d", 0.95))
        dot(ctx, ax - r * 0.25, ay - r * 0.25, r * 0.36, hexc("#ffe6a8", 0.95))
    if gross > 0.2:
        for ax, ay, r in BIG_ZITS:
            r = r * gross
            dot(ctx, ax, ay, r * 1.7, hexc("#e0504a", 0.35))
            ctx.new_path()
            ctx.arc(ax, ay, r, 0, 2 * math.pi)
            fill_stroke(ctx, hexc("#e8574e"), lw=3)
            dot(ctx, ax, ay - r * 0.2, r * 0.55, hexc("#fff4c8"))
    if p["red"] > 0:  # exertion flush
        ellipse(ctx, 0, 30, 130, 120)
        rg = cairo.RadialGradient(0, 40, 20, 0, 40, 140)
        rg.add_color_stop_rgba(0, 0.95, 0.15, 0.1, 0.45 * p["red"])
        rg.add_color_stop_rgba(1, 0.95, 0.15, 0.1, 0.0)
        ctx.set_source(rg)
        ctx.fill()
    if g > 0.6:
        for side in (-1, 1):
            ellipse(ctx, side * 88, 62, 26, 14)
            ctx.set_source_rgba(*hexc("#ff8f7a", 0.35))
            ctx.fill()

    if p["mask"] > 0:  # green clay face mask (cracks as it dries)
        ctx.save()
        ctx.new_path()
        ellipse(ctx, 0, 10, 134 * p["mask"] ** 0.3, 150 * p["mask"] ** 0.3)
        ctx.set_source_rgba(0.55, 0.78, 0.42, 0.96)
        ctx.fill()
        ctx.set_source_rgba(0.3, 0.5, 0.25, 0.7)
        ctx.set_line_width(3)
        for (x1, y1, x2, y2, x3, y3) in ((-90, -60, -60, -30, -70, 10), (70, 40, 100, 70, 90, 110),
                                         (-40, 120, -10, 100, 20, 130), (40, -110, 70, -90, 60, -60)):
            ctx.new_path()
            ctx.move_to(x1, y1)
            ctx.line_to(x2, y2)
            ctx.line_to(x3, y3)
            ctx.stroke()
        ctx.restore()

    face = p["face"]
    lx, ly = p["look"]
    for side in (-1, 1):
        ex, ey = side * 60, -8
        wide = face in ("shock", "scared")
        ellipse(ctx, ex, ey, 30, 32 if not wide else 36)
        fill_stroke(ctx, mixc("#ffffff", "#f6e7d8", gross), lw=5)
        if gross > 0.3:  # bloodshot
            for k in range(3):
                a = side * 0.6 + k * 0.9
                ctx.new_path()
                ctx.move_to(ex + math.cos(a) * 28, ey + math.sin(a) * 28)
                ctx.line_to(ex + math.cos(a) * 16, ey + math.sin(a) * 15 + 3)
                ctx.set_source_rgba(0.85, 0.2, 0.2, 0.7 * gross)
                ctx.set_line_width(2)
                ctx.stroke()
        pr = 13 if not wide else 8
        dot(ctx, ex + lx * 10, ey + ly * 8 + 3, pr, (*INK, 1))
        dot(ctx, ex + lx * 10 - 4, ey + ly * 8 - 2, 4, (1, 1, 1, 1))
        lid = max(p["blink"], {"tired": 0.42 * tired + 0.12, "sad": 0.4, "angry": 0.3, "determined": 0.28,
                               "happy": 0.12, "smug": 0.38, "shock": 0.0, "scared": 0.0}.get(face, 0.15))
        if lid > 0.02:
            ctx.save()
            ellipse(ctx, ex, ey, 31, 33 if not wide else 37)
            ctx.clip()
            ctx.rectangle(ex - 40, ey - 40, 80, 80 * lid)
            ctx.set_source_rgba(*_sk())
            ctx.fill()
            ctx.restore()
            ctx.new_path()
            ctx.move_to(ex - 30, ey - 34 + 66 * lid)
            ctx.line_to(ex + 30, ey - 34 + 66 * lid)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(5)
            ctx.stroke()
        if tired > 0.1:  # double eye bags
            for k, a in ((0, 0.8), (1, 0.45)):
                ctx.new_path()
                ctx.arc(ex, ey + 30 + k * 12, 24 + k * 4, 0.25 * math.pi, 0.75 * math.pi)
                ctx.set_source_rgba(*hexc("#7a4a80", a * tired))
                ctx.set_line_width(6 - k)
                ctx.stroke()
    fw = 10 if g < 0.6 else 6
    fcol = hexc("#1c1c22") if g < 0.6 else hexc("#3a2a20")
    for side in (-1, 1):  # glasses (smudged when gross)
        ctx.new_path()
        ctx.arc(side * 60, -8, 48, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.12)
        ctx.fill_preserve()
        ctx.set_source_rgba(*fcol)
        ctx.set_line_width(fw)
        ctx.stroke()
        if gross > 0.3:
            ellipse(ctx, side * 60 + 14, 6, 16, 10, 0.5)
            ctx.set_source_rgba(0.9, 0.85, 0.7, 0.35 * gross)
            ctx.fill()
        ctx.new_path()
        ctx.move_to(side * 108, -16)
        ctx.line_to(side * 140, -22)
        ctx.stroke()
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
    if g < 0.3:
        ctx.rectangle(-13, -25, 26, 18)
        fill_stroke(ctx, hexc("#f4f0e0"), lw=3)

    bshape = {"tired": (4, 2), "sad": (-14, 6), "angry": (16, -4), "determined": (14, -2), "shock": (-6, -22),
              "scared": (-14, -18), "happy": (0, -8), "smug": (8, -6)}.get(face, (0, 0))
    tilt, lift = bshape
    bcol = hexc("#3f2a1e")
    for side in (-1, 1):
        ctx.new_path()
        ctx.move_to(side * 30, -70 + lift + tilt * 0.6)
        ctx.line_to(side * 92, -70 + lift - tilt * 0.6)
        ctx.set_source_rgba(*bcol)
        ctx.set_line_width(14 + 4 * gross)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    if gross > 0.4 and p["unibrow"]:  # unibrow
        ctx.new_path()
        ctx.move_to(-30, -70 + lift + tilt * 0.6)
        ctx.curve_to(-10, -78 + lift, 10, -78 + lift, 30, -70 + lift + tilt * 0.6)
        ctx.set_source_rgba(*bcol[:3], 0.9 * gross)
        ctx.set_line_width(9)
        ctx.stroke()

    ctx.new_path()  # nose
    ctx.move_to(-10, 38)
    ctx.curve_to(-18, 58, 0, 66, 14, 56)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(5)
    ctx.stroke()

    m = clamp(p["mouth"])
    my = 102
    teeth = mixc("#ffffff", "#e8d27a", gross)
    if face in ("shock", "scared"):
        ellipse(ctx, 0, my + 4, 22 + m * 6, 26 + m * 10)
        fill_stroke(ctx, hexc("#5a1e1e"), lw=5)
    elif face in ("happy", "smug") and m < 0.15:
        ctx.new_path()
        if face == "happy":
            ctx.move_to(-46, my - 6)
            ctx.curve_to(-26, my + 34, 26, my + 34, 46, my - 6)
            ctx.close_path()
            fill_stroke(ctx, teeth, lw=5)
            if gross > 0.3:  # missing/crooked tooth gap
                ctx.rectangle(8, my - 4, 12, 14)
                ctx.set_source_rgba(0.3, 0.1, 0.1, 1)
                ctx.fill()
        else:
            ctx.move_to(-34, my + 8)
            ctx.curve_to(-6, my + 22, 22, my + 10, 40, my - 8)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(6)
            ctx.stroke()
    elif face == "determined" and m < 0.15:
        ctx.rectangle(-36, my - 6, 72, 26)
        fill_stroke(ctx, teeth, lw=5)
        for k in (-12, 12):
            ctx.new_path()
            ctx.move_to(k, my - 6)
            ctx.line_to(k + (3 if gross > 0.3 else 0), my + 20)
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
            if m > 0.3:  # top teeth
                ctx.rectangle(-18, my - 2, 36, 9)
                ctx.set_source_rgba(*teeth)
                ctx.fill()
        else:
            ctx.new_path()
            ctx.move_to(-30, my + curve * -0.2)
            ctx.curve_to(-12, my + curve, 12, my + curve, 30, my + curve * -0.2)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(6)
            ctx.stroke()
    if p["foam"] > 0:  # soap foam bubbles all over
        rr = random.Random(11)
        for k in range(int(40 * p["foam"])):
            bx, by = rr.uniform(-130, 130), rr.uniform(-120, 160)
            r = rr.uniform(12, 30)
            ctx.new_path()
            ctx.arc(bx + math.sin(t * 3 + k) * 3, by, r, 0, 2 * math.pi)
            ctx.set_source_rgba(1, 1, 1, 0.92)
            ctx.fill_preserve()
            ctx.set_source_rgba(0.6, 0.75, 0.9, 0.9)
            ctx.set_line_width(3)
            ctx.stroke()
    if gross > 0.4 and p["shave"] < 0.5:  # crumbs in the stubble
        for cx, cy in ((-40, 132), (26, 140), (50, 124)):
            dot(ctx, cx, cy, 4.5, hexc("#e2b04a"))

    draw_hair(ctx, g, t, gross, p["hair"])
    ctx.restore()


def draw_hair(ctx, g, t, gross=0.0, style="auto"):
    """style: auto (by g) | mop | fade | half (mop on screen-left, fresh fade on screen-right)."""
    if style == "half":
        for clip_x, st in ((-400, "mop"), (0, "fade")):
            ctx.save()
            ctx.rectangle(clip_x, -400, 400, 500)
            ctx.clip()
            draw_hair(ctx, g, t, gross, st)
            ctx.restore()
        ctx.new_path()
        ctx.move_to(0, -236)
        ctx.line_to(0, -120)
        ctx.set_source_rgba(*INK, 0.6)
        ctx.set_line_width(5)
        ctx.stroke()
        return
    clean = (g >= 0.55) if style == "auto" else (style == "fade")
    if not clean:
        col = mixc("#33241a", "#5a3e2a", g)
        ctx.new_path()
        ctx.move_to(-150, -10)
        ctx.curve_to(-172, -120, -110, -208, 0, -208)
        ctx.curve_to(110, -208, 174, -120, 152, -10)
        pts = [(124, -60), (100, -30), (80, -76), (50, -34), (22, -84), (-12, -40), (-40, -88), (-72, -44),
               (-98, -84), (-128, -26)]
        for i, (px, py) in enumerate(pts):  # greasy clumped strands
            ctx.line_to(px, py + math.sin(t * 2 + i) * 2 + (10 if i % 3 == 0 else 0) * gross)
        ctx.close_path()
        fill_stroke(ctx, col, shade=SHADE)
        # clump lines
        for x0 in (-80, -20, 40, 96):
            ctx.new_path()
            ctx.move_to(x0, -180)
            ctx.curve_to(x0 + 6, -130, x0 - 6, -100, x0 + 4, -60)
            ctx.set_source_rgba(*INK, 0.5)
            ctx.set_line_width(4)
            ctx.stroke()
        # grease shine
        for (a, b, c, d) in ((-70, -176, -20, -192), (20, -192, 70, -174)):
            ctx.new_path()
            ctx.move_to(a, b)
            ctx.curve_to(a + 20, b - 10, c - 10, d - 4, c, d)
            ctx.set_source_rgba(1, 1, 1, 0.45 * (1 - g))
            ctx.set_line_width(10)
            ctx.stroke()
        # stray hairs sticking up + dandruff flakes
        if gross > 0.2:
            for sx, ang in ((-30, -0.3), (10, 0.2), (40, 0.5)):
                ctx.new_path()
                ctx.move_to(sx, -204)
                ctx.curve_to(sx + 10 * ang, -230, sx + 30 * ang, -240, sx + 40 * ang, -246)
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(4)
                ctx.stroke()
            for k in range(10):
                dot(ctx, -110 + k * 24, -150 + (k * 37 % 50), 3.2, (1, 1, 1, 0.9 * gross))
    else:
        col = hexc("#33241a")
        ctx.new_path()
        ctx.move_to(-140, -60)
        ctx.curve_to(-150, -150, -90, -200, -10, -214)
        ctx.curve_to(60, -236, 140, -196, 146, -120)
        ctx.curve_to(148, -90, 144, -70, 140, -60)
        ctx.curve_to(110, -132, 40, -136, -20, -128)
        ctx.curve_to(-80, -122, -120, -104, -140, -60)
        ctx.close_path()
        fill_stroke(ctx, col, shade=SHADE)
        for side in (-1, 1):
            ctx.new_path()
            ctx.move_to(side * 140, -60)
            ctx.line_to(side * 143, 0)
            ctx.set_source_rgba(*hexc("#33241a", 0.35))
            ctx.set_line_width(14)
            ctx.stroke()
        ctx.new_path()
        ctx.move_to(-40, -196)
        ctx.curve_to(0, -214, 50, -214, 90, -190)
        ctx.set_source_rgba(1, 1, 1, 0.25)
        ctx.set_line_width(7)
        ctx.stroke()


def draw_stink(ctx, x, y, s, t, amount=1.0, flies=4):
    """Green stink wiggles + buzzing flies around a point (the head)."""
    if amount <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for i, (ox, ph) in enumerate(((-190, 0.0), (190, 1.7), (-235, 3.1), (235, 4.4), (-150, 2.2), (150, 5.1))):
        ctx.new_path()
        y0 = 160 - ((t * 60 + i * 50) % 240)
        for k in range(16):
            yy = y0 - k * 10
            xx = ox + math.sin(yy * 0.08 + t * 4 + ph) * 13
            (ctx.move_to if k == 0 else ctx.line_to)(xx, yy)
        fade = clamp((y0 + 80) / 120) * clamp((240 - (160 - y0)) / 80)
        ctx.set_source_rgba(0.45, 0.72, 0.25, 0.8 * amount * fade)
        ctx.set_line_width(10)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    for i in range(flies):
        a = t * (3.1 + i * 0.7) + i * 2.1
        fx = math.cos(a) * (210 + 30 * math.sin(t * 5 + i))
        fy = math.sin(a * 1.3) * 130 - 60
        for side in (-1, 1):
            ellipse(ctx, fx + side * 10, fy - 10, 10, 6, side * 0.6 + math.sin(t * 60 + i) * 0.5)
            ctx.set_source_rgba(0.85, 0.95, 1, 0.8)
            ctx.fill_preserve()
            ctx.set_source_rgba(*INK, 0.8)
            ctx.set_line_width(2)
            ctx.stroke()
        ctx.arc(fx, fy, 8, 0, 2 * math.pi)
        ctx.set_source_rgb(*INK)
        ctx.fill()
        dot(ctx, fx + 3, fy - 3, 3, (0.8, 0.2, 0.2, 1))
    ctx.restore()


def silhouette(ctx, x, y, s, g, pose, t, rim=(0.3, 0.9, 1.0)):
    """Mystery 'Day 30' Dex: solid black with a glowing rim."""
    ctx.push_group()
    draw_dex(ctx, x, y, s, g, pose, t)
    pat = ctx.pop_group()
    for r, a in ((14, 0.18), (8, 0.35), (4, 0.8)):
        for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r)):
            ctx.save()
            ctx.translate(dx, dy)
            ctx.set_source_rgba(*rim, a)
            ctx.mask(pat)
            ctx.restore()
    ctx.set_source_rgb(0.04, 0.03, 0.08)
    ctx.mask(pat)


def prop_can(ctx, crushed=0.0, col="#2dc653"):
    """Energy drink can in hand space."""
    ctx.save()
    ctx.translate(0, -30)
    ctx.rectangle(-22, -38, 44, 76 - crushed * 20)
    fill_stroke(ctx, hexc(col), lw=5, shade=0.2)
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
    ctx.new_path()
    ctx.move_to(0, -20)
    ctx.curve_to(-30, -48, -40, -6, 0, 18)
    ctx.curve_to(40, -6, 30, -48, 0, -20)
    ctx.set_source_rgba(*hexc("#e4566a"))
    ctx.fill()
    ctx.restore()
