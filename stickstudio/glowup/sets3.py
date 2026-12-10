"""Day 5 sets/props: barbershop, barber chair + cape, gloved hands, clippers, tweezers + chip, razor,
falling hair, sparkles, shirt icon."""
import math
import random

import cairo

from .toon import INK, hexc, mixc, clamp, lerp, ellipse, fill_stroke, tube
from .rooms import rrect, rect, W, H
from .hud import text, HUD_FONT, ICONS, ease_out_back


def barbershop(ctx, t):
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(*hexc("#bfe3d6"))
    ctx.fill()
    for x in range(0, W, 90):  # wainscot stripes
        ctx.rectangle(x, 1080, 45, 160)
        ctx.set_source_rgba(1, 1, 1, 0.25)
        ctx.fill()
    rect(ctx, -10, 1060, W + 20, 26, hexc("#2a5a4a"), lw=6)
    # big mirror
    rect(ctx, 60, 300, 960, 640, hexc("#dfeff6"), lw=10)
    for k in range(4):
        ctx.new_path()
        ctx.move_to(140 + k * 240, 320)
        ctx.line_to(300 + k * 240, 920)
        ctx.set_source_rgba(1, 1, 1, 0.35)
        ctx.set_line_width(40)
        ctx.stroke()
    # shelf with bottles
    rect(ctx, 80, 960, 920, 22, hexc("#7a5a3e"), lw=6)
    for k, col in enumerate(("#e8312f", "#2f80ff", "#3ee07a", "#ffd23f", "#c08aff", "#ff9a3c", "#2f80ff")):
        x = 130 + k * 125
        rrect(ctx, x, 880, 46, 80, 12, hexc(col), lw=5)
        rect(ctx, x + 14, 860, 18, 22, hexc("#ffffff"), lw=4)
    # barber pole with moving stripes
    px, py = 950, 120
    rrect(ctx, px - 40, py, 80, 150, 30, hexc("#ffffff"), lw=7)
    ctx.save()
    ctx.rectangle(px - 34, py + 6, 68, 138)
    ctx.clip()
    off = (t * 80) % 60
    for k in range(-4, 8):
        y = py + k * 30 + off
        ctx.new_path()
        ctx.move_to(px - 40, y)
        ctx.line_to(px + 40, y - 40)
        ctx.line_to(px + 40, y - 25)
        ctx.line_to(px - 40, y + 15)
        ctx.close_path()
        ctx.set_source_rgba(*hexc("#e8312f" if k % 2 else "#2f80ff"))
        ctx.fill()
    ctx.restore()
    # sign
    rrect(ctx, 90, 140, 340, 110, 16, hexc("#1d1d24"), lw=6)
    text(ctx, "FRESH CUTS", 260, 196, 56, "#ffd23f", stroke=0, font=HUD_FONT)
    # checker floor
    ctx.rectangle(0, 1240, W, H - 1240)
    ctx.set_source_rgba(1, 1, 1, 1)
    ctx.fill()
    for y in range(1240, H, 90):
        for x in range(0, W, 90):
            if ((x // 90) + (y // 90)) % 2:
                ctx.rectangle(x, y, 90, 90)
                ctx.set_source_rgba(0.1, 0.1, 0.12, 1)
                ctx.fill()


def chair_base(ctx, x, y, s=1.0):
    """Chrome pedestal + footrest under the barber chair (drawn before Dex)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ellipse(ctx, 0, 40, 220, 40)
    fill_stroke(ctx, hexc("#9aa3b0"), lw=7)
    rect(ctx, -30, -120, 60, 160, hexc("#c8ccd4"), lw=7)
    rrect(ctx, -250, -470, 500, 360, 60, hexc("#7a1f2a"), lw=8)   # backrest (behind him)
    ctx.restore()


def cape(ctx, x, y, s=1.0, col="#2a2a32", hair_on=0.0, t=0.0):
    """Barber cape from the neck down, snug at the collar (drawn over Dex's body)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-70, -470)
    ctx.curve_to(-160, -460, -300, -300, -320, -60)
    ctx.line_to(320, -60)
    ctx.curve_to(300, -300, 160, -460, 70, -470)
    ctx.curve_to(40, -440, -40, -440, -70, -470)
    ctx.close_path()
    fill_stroke(ctx, hexc(col), lw=8, shade=0.2)
    for k in range(5):  # folds
        xx = -220 + k * 110
        ctx.new_path()
        ctx.move_to(xx * 0.5, -380)
        ctx.curve_to(xx * 0.8, -260, xx, -160, xx * 1.1, -70)
        ctx.set_source_rgba(1, 1, 1, 0.08)
        ctx.set_line_width(10)
        ctx.stroke()
    rrect(ctx, -80, -488, 160, 36, 16, hexc("#ffffff"), lw=6)   # paper collar
    rr = random.Random(3)
    for k in range(int(70 * hair_on)):  # cut hair resting on the cape
        hx, hy = rr.uniform(-260, 260), rr.uniform(-380, -90)
        a = rr.uniform(0, 3)
        ctx.new_path()
        ctx.move_to(hx, hy)
        ctx.line_to(hx + math.cos(a) * 14, hy + math.sin(a) * 14)
        ctx.set_source_rgba(0.2, 0.14, 0.1, 0.9)
        ctx.set_line_width(4)
        ctx.stroke()
    ctx.restore()


def glove_hand(ctx, x, y, s=1.0, ang=0.0, col="#4aa8ff"):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    tube(ctx, 0, 0, 0, 240, 90, hexc("#1d1d24"))           # black sleeve
    rrect(ctx, -70, -110, 140, 130, 50, hexc(col), lw=7)
    for k in range(4):
        rrect(ctx, -64 + k * 34, -190, 28, 100, 14, hexc(col), lw=6)
    rrect(ctx, 56, -90, 30, 80, 14, hexc(col), lw=6)
    ctx.restore()


def clippers(ctx, x, y, s=1.0, t=0.0, on=1.0):
    ctx.save()
    jx = math.sin(t * 90) * 3 * on
    ctx.translate(x + jx, y)
    ctx.scale(s, s)
    rrect(ctx, -46, -150, 92, 250, 40, hexc("#2a2a32"), lw=7)
    rect(ctx, -50, -170, 100, 26, hexc("#c8ccd4"), lw=6)
    for k in range(6):
        ctx.new_path()
        ctx.move_to(-44 + k * 17, -170)
        ctx.line_to(-44 + k * 17, -186)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(4)
        ctx.stroke()
    ctx.restore()
    if on > 0:
        for k in range(3):
            r = 110 + k * 30 + (t * 300) % 30
            ctx.new_path()
            ctx.arc(x, y - 60 * s, r * s, -0.4, 0.4)
            ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - k / 3))
            ctx.set_line_width(7)
            ctx.stroke()
        glove_hand(ctx, x + 10 * s, y + 140 * s, 0.7 * s, 0.1)


def tweezers_chip(ctx, x, y, s=1.0, t=0.0, chip=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.rotate(0.15 * math.sin(t * 3))
    for side in (-1, 1):
        ctx.new_path()
        ctx.move_to(side * 30, 260)
        ctx.line_to(side * 6, 0)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(22)
        ctx.stroke()
        ctx.new_path()
        ctx.move_to(side * 30, 260)
        ctx.line_to(side * 6, 0)
        ctx.set_source_rgb(0.8, 0.82, 0.86)
        ctx.set_line_width(12)
        ctx.stroke()
    if chip:
        ctx.new_path()
        ctx.move_to(-90, -70)
        ctx.line_to(90, -110)
        ctx.line_to(20, 40)
        ctx.close_path()
        fill_stroke(ctx, hexc("#ff9a1a"), lw=7, shade=0.15)
        rr = random.Random(5)
        for k in range(14):
            ctx.arc(rr.uniform(-40, 50), rr.uniform(-80, 0), 5, 0, 2 * math.pi)
            ctx.set_source_rgba(0.85, 0.35, 0.05, 0.9)
            ctx.fill()
    ctx.restore()


def razor(ctx, x, y, s=1.0, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    rrect(ctx, -20, 0, 40, 260, 16, hexc("#2f80ff"), lw=7)
    rrect(ctx, -90, -40, 180, 50, 14, hexc("#d8dde6"), lw=7)
    ctx.restore()


def falling_hair(ctx, t, x, y, amount=1.0, spread=260):
    if amount <= 0:
        return
    rr = random.Random(7)
    for k in range(int(40 * amount)):
        ph = (t * (0.6 + rr.random() * 0.6) + rr.random()) % 1.0
        hx = x + rr.uniform(-spread, spread) + math.sin(t * 3 + k) * 20
        hy = y + ph * 700
        a = t * 4 + k
        ctx.new_path()
        ctx.move_to(hx, hy)
        ctx.line_to(hx + math.cos(a) * 16, hy + math.sin(a) * 16)
        ctx.set_source_rgba(0.2, 0.14, 0.1, 0.9 * (1 - ph))
        ctx.set_line_width(5)
        ctx.stroke()


def sparkles(ctx, t, pts, s=1.0):
    for i, (x, y) in enumerate(pts):
        k = 0.6 + 0.4 * math.sin(t * 8 + i * 1.7)
        r = 34 * s * k
        ctx.new_path()
        for j in range(8):
            a = j * math.pi / 4
            rad = r if j % 2 == 0 else r * 0.3
            (ctx.move_to if j == 0 else ctx.line_to)(x + math.cos(a) * rad, y + math.sin(a) * rad)
        ctx.close_path()
        ctx.set_source_rgba(1, 1, 0.85, 0.95)
        ctx.fill_preserve()
        ctx.set_source_rgba(1, 0.8, 0.2, 1)
        ctx.set_line_width(3)
        ctx.stroke()


def neck_foam(ctx, x, y, s=1.0, amount=1.0):
    if amount <= 0:
        return
    rr = random.Random(12)
    for k in range(int(26 * amount)):
        ctx.arc(x + rr.uniform(-110, 110) * s, y + rr.uniform(-30, 60) * s, rr.uniform(16, 30) * s, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.95)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.7, 0.8, 0.9, 0.9)
        ctx.set_line_width(3)
        ctx.stroke()


def _icon_shirt(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-40, -80)
    ctx.line_to(-110, -40)
    ctx.line_to(-80, 10)
    ctx.line_to(-60, 0)
    ctx.line_to(-60, 90)
    ctx.line_to(60, 90)
    ctx.line_to(60, 0)
    ctx.line_to(80, 10)
    ctx.line_to(110, -40)
    ctx.line_to(40, -80)
    ctx.curve_to(20, -50, -20, -50, -40, -80)
    ctx.close_path()
    fill_stroke(ctx, hexc("#ffffff"), lw=8, ink=(0, 0, 0))
    text(ctx, "NEW", 0, 25, 40, "#ff9a3c", stroke=0, font=HUD_FONT)
    ctx.restore()


ICONS.update({"shirt": _icon_shirt})


# ------------------------------------------------------------------ Day 6: wardrobe, mall, fitting room
def wardrobe(ctx, t, open_p=1.0):
    """Open wardrobe crammed with identical stained mustard hoodies."""
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(*hexc("#2a2350"))
    ctx.fill()
    rect(ctx, 90, 260, 900, 1300, hexc("#7a5a3e"), lw=9)
    rect(ctx, 120, 290, 840, 1240, hexc("#3a2a20"), lw=6)
    rect(ctx, 120, 360, 840, 18, hexc("#c8ccd4"), lw=5)   # rail
    for k in range(11):
        x = 170 + k * 74
        sway = math.sin(t * 2 + k) * 0.03
        ctx.save()
        ctx.translate(x, 370)
        ctx.rotate(sway)
        ctx.new_path()
        ctx.arc(0, -6, 12, math.pi, 0)
        ctx.set_source_rgb(0.8, 0.8, 0.85)
        ctx.set_line_width(5)
        ctx.stroke()
        ctx.new_path()
        ctx.move_to(-58, 30)
        ctx.line_to(58, 30)
        ctx.line_to(66, 560)
        ctx.line_to(-66, 560)
        ctx.close_path()
        fill_stroke(ctx, hexc("#d9a23a"), lw=6, shade=0.2)
        ellipse(ctx, -10 + (k % 3) * 10, 200 + (k % 4) * 60, 22, 14)
        ctx.set_source_rgba(0.55, 0.35, 0.1, 0.6)
        ctx.fill()
        ctx.restore()
    for side in (-1, 1):  # doors swung open
        w_ = 120 * open_p
        x0 = 90 if side < 0 else 990 - w_
        rect(ctx, x0 - (w_ if side < 0 else -0) * 0 + (-w_ if side < 0 else w_) * 0, 260, w_, 1300, hexc("#8a6a4a"), lw=7)


def nugget(ctx, x, y, s=1.0, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(0.2 * math.sin(t * 3))
    ctx.scale(s, s)
    ctx.new_path()
    for k in range(14):
        a = k * 2 * math.pi / 14
        r = 80 + 12 * math.sin(k * 2.3)
        (ctx.move_to if k == 0 else ctx.line_to)(math.cos(a) * r * 1.2, math.sin(a) * r * 0.85)
    ctx.close_path()
    fill_stroke(ctx, hexc("#d99a3a"), lw=7, shade=0.25)
    rr = random.Random(2)
    for k in range(12):
        ctx.arc(rr.uniform(-70, 70), rr.uniform(-45, 45), 5, 0, 2 * math.pi)
        ctx.set_source_rgba(0.7, 0.45, 0.15, 0.9)
        ctx.fill()
    # green fuzz (it is OLD)
    for k in range(6):
        ctx.arc(rr.uniform(-60, 60), rr.uniform(-40, 40), rr.uniform(10, 18), 0, 2 * math.pi)
        ctx.set_source_rgba(0.45, 0.7, 0.3, 0.75)
        ctx.fill()
    ctx.restore()


def mall(ctx, t):
    """Shopping-mall storefront: glossy floor, shop window with mannequins, neon SALE sign."""
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.95, 0.93, 0.98)
    g.add_color_stop_rgb(1, 0.8, 0.82, 0.9)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    rect(ctx, 40, 240, 1000, 150, hexc("#1d1d24"), lw=8)
    text(ctx, "FRESH FITS", 540, 316, 100, "#ffffff", stroke=0, font=HUD_FONT)
    rect(ctx, 60, 420, 960, 820, hexc("#cfe6f2"), lw=10)
    for k, col in enumerate(("#e8312f", "#22304f", "#3ee07a")):  # mannequins
        x = 230 + k * 310
        ctx.arc(x, 620, 52, 0, 2 * math.pi)
        fill_stroke(ctx, hexc("#e8e2d2"), lw=6)
        rrect(ctx, x - 90, 680, 180, 300, 40, hexc(col), lw=7)
        rect(ctx, x - 8, 980, 16, 200, hexc("#9aa3b0"), lw=5)
    for k in range(5):
        ctx.new_path()
        ctx.move_to(100 + k * 220, 440)
        ctx.line_to(260 + k * 220, 1220)
        ctx.set_source_rgba(1, 1, 1, 0.25)
        ctx.set_line_width(40)
        ctx.stroke()
    gl = 0.8 + 0.2 * math.sin(t * 9)
    text(ctx, "SALE", 880, 500, 80, "#ff4b8a", stroke=8, font=HUD_FONT, stroke_col=(1, 0.85, 0.92))
    ctx.rectangle(0, 1240, W, H - 1240)
    ctx.set_source_rgba(0.85, 0.85, 0.9, 1)
    ctx.fill()
    for y in range(1240, H, 120):
        ctx.rectangle(0, y, W, 4)
        ctx.set_source_rgba(0, 0, 0, 0.06)
        ctx.fill()


def fitting_room(ctx, t, open_p=0.0, behind=None):
    """Fitting room: draw `behind` (a callable) then the curtain sliding open (open_p 0 closed -> 1 open)."""
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(*hexc("#e9e2f2"))
    ctx.fill()
    rect(ctx, 0, 1300, W, H - 1300, hexc("#cdbfe0"), lw=0.01)
    rect(ctx, 120, 300, 840, 1300, hexc("#f7f3fb"), lw=8)
    if behind:
        behind()
    rect(ctx, 100, 260, 880, 26, hexc("#9aa3b0"), lw=6)
    w_ = 840 * (1 - open_p) + 60
    for k in range(int(w_ / 70) + 1):
        x = 120 + k * 70
        if x > 120 + w_:
            break
        ctx.new_path()
        ctx.move_to(x, 286)
        ctx.curve_to(x + 30, 900, x - 20, 1300, x + 10, 1620)
        ctx.line_to(x + 70, 1620)
        ctx.curve_to(x + 50, 1300, x + 100, 900, x + 70, 286)
        ctx.close_path()
        fill_stroke(ctx, hexc("#7a3aa8" if k % 2 else "#6a2a98"), lw=5)


# ------------------------------------------------------------------ Day 7: power-up, crowd, icons
def silhouette_of(ctx, draw_fn, rim=(1.0, 0.25, 0.3), dark=(0.04, 0.03, 0.08)):
    """Render anything drawn by draw_fn as a black silhouette with a glowing rim (Tyler is always a shadow)."""
    ctx.push_group()
    draw_fn()
    pat = ctx.pop_group()
    for r, a in ((14, 0.18), (8, 0.35), (4, 0.8)):
        for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r)):
            ctx.save()
            ctx.translate(dx, dy)
            ctx.set_source_rgba(*rim, a)
            ctx.mask(pat)
            ctx.restore()
    ctx.set_source_rgb(*dark)
    ctx.mask(pat)


def aura(ctx, t, x, y, s=1.0, k=1.0):
    """Anime power-up: golden glow, flame tongues rising, lightning sparks."""
    if k <= 0:
        return
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_SCREEN)
    g = cairo.RadialGradient(x, y, 30 * s, x, y, 520 * s)
    g.add_color_stop_rgba(0, 1, 0.95, 0.5, 0.9 * k)
    g.add_color_stop_rgba(0.5, 1, 0.75, 0.15, 0.45 * k)
    g.add_color_stop_rgba(1, 1, 0.6, 0.1, 0)
    ctx.rectangle(x - 600 * s, y - 700 * s, 1200 * s, 1400 * s)
    ctx.set_source(g)
    ctx.fill()
    for i in range(14):  # flame tongues
        a = -math.pi / 2 + (i - 6.5) * 0.22
        ph = (t * 3 + i * 0.37) % 1.0
        r0 = 220 * s
        r1 = r0 + (180 + 120 * math.sin(i * 1.7 + t * 9)) * s
        x0, y0 = x + math.cos(a) * r0, y + math.sin(a) * r0 * 1.2
        x1, y1 = x + math.cos(a) * r1, y + math.sin(a) * r1 * 1.2 - ph * 60 * s
        ctx.new_path()
        ctx.move_to(x0 - 24 * s, y0)
        ctx.curve_to(x0, y0 - 40 * s, x1 - 10 * s, y1 + 30 * s, x1, y1)
        ctx.curve_to(x1 + 10 * s, y1 + 30 * s, x0, y0 - 40 * s, x0 + 24 * s, y0)
        ctx.close_path()
        ctx.set_source_rgba(1, 0.85, 0.3, 0.7 * k)
        ctx.fill()
    rr = random.Random(int(t * 12))
    for i in range(4):  # lightning
        ctx.new_path()
        px, py = x + rr.uniform(-380, 380) * s, y + rr.uniform(-500, 200) * s
        ctx.move_to(px, py)
        for _ in range(5):
            px += rr.uniform(-40, 40) * s
            py += rr.uniform(20, 60) * s
            ctx.line_to(px, py)
        ctx.set_source_rgba(0.8, 0.95, 1, 0.9 * k)
        ctx.set_line_width(6 * s)
        ctx.stroke()
    ctx.restore()


def confetti(ctx, t, t0=0.0, n=80):
    if t < t0:
        return
    rr = random.Random(5)
    cols = ["#ff4b4b", "#ffd23f", "#3ee07a", "#5aa0ff", "#ff7ab0", "#c08aff"]
    for i in range(n):
        x0 = rr.uniform(0, W)
        v = rr.uniform(300, 700)
        y = -50 + (t - t0) * v + rr.uniform(-400, 0)
        x = x0 + math.sin((t - t0) * 3 + i) * 40
        if y > H or y < -60:
            continue
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate((t - t0) * 6 + i)
        ctx.rectangle(-10, -5, 20, 10)
        ctx.set_source_rgba(*hexc(cols[i % len(cols)]))
        ctx.fill()
        ctx.restore()


def timer_badge(ctx, secs, y=520, col="#e8312f"):
    w = 420
    rrect(ctx, W / 2 - w / 2, y - 90, w, 180, 26, hexc("#15151c"), lw=8, )
    text(ctx, f"{int(secs // 60)}:{int(secs % 60):02d}", W / 2, y, 150, col, stroke=0, font=HUD_FONT)


def _icon_check(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-70, 0)
    ctx.line_to(-20, 55)
    ctx.line_to(80, -60)
    ctx.set_source_rgb(0, 0, 0)
    ctx.set_line_width(40)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke_preserve()
    ctx.set_source_rgb(0.25, 0.9, 0.45)
    ctx.set_line_width(24)
    ctx.stroke()
    ctx.restore()


def _icon_cross(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    for a, b in (((-60, -60), (60, 60)), ((60, -60), (-60, 60))):
        ctx.new_path()
        ctx.move_to(*a)
        ctx.line_to(*b)
        ctx.set_source_rgb(0, 0, 0)
        ctx.set_line_width(40)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke_preserve()
        ctx.set_source_rgb(1, 0.3, 0.3)
        ctx.set_line_width(24)
        ctx.stroke()
    ctx.restore()


ICONS.update({"check": _icon_check, "cross": _icon_cross})


def _icon_dog(ctx, s=1.0):
    from .props import draw_dog
    ctx.save()
    ctx.scale(s, s)
    draw_dog(ctx, 0, 110, 0.32, 0.0, "happy")
    ctx.restore()


ICONS.update({"dog": _icon_dog})


def paper_ball(ctx, x, y, r=40, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.new_path()
    for k in range(10):
        a = k * 2 * math.pi / 10
        rr = r * (0.8 + 0.25 * ((k * 7) % 3) / 2)
        (ctx.move_to if k == 0 else ctx.line_to)(math.cos(a) * rr, math.sin(a) * rr)
    ctx.close_path()
    fill_stroke(ctx, hexc("#f4f4ee"), lw=5)
    for k in range(3):
        ctx.new_path()
        ctx.move_to(-r * 0.5, -r * 0.3 + k * r * 0.3)
        ctx.line_to(r * 0.4, -r * 0.1 + k * r * 0.25)
        ctx.set_source_rgba(0.5, 0.5, 0.5, 0.6)
        ctx.set_line_width(3)
        ctx.stroke()
    ctx.restore()


def speech_card(ctx, t, x, y, s=1.0, strike=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(-0.05)
    ctx.scale(s, s)
    rrect(ctx, -300, -200, 600, 400, 12, hexc("#fffdf4"), lw=8)
    for k in range(5):
        ctx.rectangle(-270, -120 + k * 70, 540, 3)
        ctx.set_source_rgba(0.6, 0.7, 0.9, 0.6)
        ctx.fill()
    text(ctx, "BEST MAN SPEECH", 0, -160, 44, "#d42a3a", stroke=0, font=HUD_FONT)
    text(ctx, "Jess, you invited me", 0, -80, 50, "#1d3fbf", stroke=0, font="Bangers")
    text(ctx, "as a joke...", 0, -10, 50, "#1d3fbf", stroke=0, font="Bangers")
    if strike > 0:
        ctx.new_path()
        ctx.move_to(-250, -70)
        ctx.line_to(-250 + 500 * min(1, strike), 0)
        ctx.set_source_rgba(0.85, 0.1, 0.1, 0.9)
        ctx.set_line_width(12)
        ctx.stroke()
    text(ctx, "DRAFT 47", 160, 140, 50, "#ff4b4b", stroke=0, font=HUD_FONT)
    ctx.restore()
