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
