"""Extra sets and props for the glow-up series (Day 2+): alarm clock, bed, perspective run street,
dizzy stars, distance meter, more A/B icons."""
import math

import cairo

from .toon import INK, ellipse, fill_stroke, hexc, mixc, clamp, lerp, draw_dex
from .rooms import rrect, rect, W, H
from .hud import text, ICONS, HUD_FONT, ease_out_back


def alarm_clock(ctx, t, x, y, s, hhmm="4:59", ring=0.0):
    """Digital alarm clock; ring 0..1 shakes it and draws vibration lines."""
    ctx.save()
    jx = math.sin(t * 90) * 10 * ring
    ctx.translate(x + jx, y)
    ctx.rotate(math.sin(t * 70) * 0.06 * ring)
    ctx.scale(s, s)
    for side in (-1, 1):  # bells
        ellipse(ctx, side * 150, -190, 70, 56, side * 0.5)
        fill_stroke(ctx, hexc("#c8c8d0"), lw=9, shade=0.25)
    rrect(ctx, -260, -170, 520, 330, 60, hexc("#e8312f"), lw=10)
    rrect(ctx, -210, -120, 420, 200, 26, hexc("#1a0f0f"), lw=6)
    text(ctx, hhmm, 0, -20, 170, "#ff4b3a", stroke=0, font=HUD_FONT)
    for side in (-1, 1):
        rect(ctx, side * 170 - 20, 160, 40, 50, hexc("#8a1f1f"), lw=6)
    ctx.restore()
    if ring > 0:
        for side in (-1, 1):
            for k in range(3):
                r = 320 * s + k * 50 + (t * 200) % 50
                ctx.new_path()
                ctx.arc(x, y - 40 * s, r, -0.5 + (0 if side > 0 else math.pi), 0.5 + (0 if side > 0 else math.pi))
                ctx.set_source_rgba(1, 1, 1, 0.8 * ring * (1 - k / 3))
                ctx.set_line_width(12)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.stroke()


def bed_scene(ctx, t, g, pose, x=540, y=1150, drool=1.0):
    """Dex asleep under a blanket, head on the pillow (rig rotated to lie flat)."""
    rect(ctx, 60, y - 40, 960, 380, hexc("#3c3050"))
    rrect(ctx, 90, y - 170, 340, 170, 60, hexc("#f2efe6"), lw=7)
    ctx.save()
    ctx.translate(x - 260, y - 60)
    ctx.rotate(-math.pi / 2)
    draw_dex(ctx, 0, 620, 0.85, g, dict(pose, shadow=False, breathe=False), t)
    ctx.restore()
    # blanket over the body
    ctx.new_path()
    ctx.move_to(560, y - 130)
    ctx.curve_to(520, y - 210 + math.sin(t * 2.4) * 10, 780, y - 200, 1000, y - 110)
    ctx.line_to(1020, y + 120)
    ctx.line_to(560, y + 120)
    ctx.close_path()
    fill_stroke(ctx, hexc("#6b7fa8"), lw=8, shade=0.25)
    for k in range(4):
        ctx.new_path()
        ctx.move_to(640 + k * 100, y - 160)
        ctx.curve_to(660 + k * 100, y - 60, 650 + k * 100, y, 670 + k * 100, y + 100)
        ctx.set_source_rgba(*INK, 0.25)
        ctx.set_line_width(5)
        ctx.stroke()
    if drool > 0:  # drool puddle on the pillow
        ellipse(ctx, 400, y - 40, 40 * drool, 16 * drool)
        ctx.set_source_rgba(0.6, 0.85, 1, 0.7)
        ctx.fill()


def sky_dawn(ctx, k):
    """k 0 = night, 1 = sunrise."""
    g = cairo.LinearGradient(0, 0, 0, 1100)
    top = mixc("#0b0d24", "#3a5fa8", k)
    mid = mixc("#1a1840", "#ff9a5a", k)
    bot = mixc("#2a2050", "#ffd29a", k)
    g.add_color_stop_rgba(0, *top)
    g.add_color_stop_rgba(0.65, *mid)
    g.add_color_stop_rgba(1, *bot)
    ctx.rectangle(0, 0, W, 1100)
    ctx.set_source(g)
    ctx.fill()
    if k > 0.2:
        sy = lerp(1150, 860, (k - 0.2) / 0.8)
        gs = cairo.RadialGradient(W / 2, sy, 20, W / 2, sy, 500)
        gs.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.9 * k)
        gs.add_color_stop_rgba(1, 1, 0.6, 0.3, 0)
        ctx.rectangle(0, 0, W, 1100)
        ctx.set_source(gs)
        ctx.fill()
        ctx.arc(W / 2, sy, 90, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 0.92, 0.6, k)
        ctx.fill()
    else:
        for i in range(30):
            sx, sy = (i * 197) % W, (i * 113) % 800
            ctx.arc(sx, sy, 2.5, 0, 2 * math.pi)
            ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - k * 4))
            ctx.fill()


def street_run(ctx, t, speed=1.0, dawn=0.0, travel=None):
    """Perspective road running toward camera; houses and lamp posts stream past.
    travel = distance scroll (world units); defaults to t*speed."""
    hz = 1000  # horizon
    sky_dawn(ctx, dawn)
    trav = (t * 6 * speed) if travel is None else travel
    # distant houses silhouette
    for i in range(12):
        x = i * 100 - 20
        h = 60 + (i * 37) % 70
        rect(ctx, x, hz - h, 96, h, mixc("#1b1838", "#7a5a7a", dawn), lw=0.01)
        for wx in range(x + 14, x + 90, 30):
            if (i + wx) % 3 == 0:
                ctx.rectangle(wx, hz - h + 16, 12, 14)
                ctx.set_source_rgba(1, 0.85, 0.4, 0.9 * (1 - dawn))
                ctx.fill()
    # ground
    ctx.rectangle(0, hz, W, H - hz)
    ctx.set_source_rgba(*mixc("#2b3a2a", "#6a8a4a", dawn))
    ctx.fill()
    # road trapezoid
    ctx.new_path()
    ctx.move_to(W / 2 - 40, hz)
    ctx.line_to(W / 2 + 40, hz)
    ctx.line_to(W + 260, H)
    ctx.line_to(-260, H)
    ctx.close_path()
    ctx.set_source_rgba(*mixc("#34343e", "#6a6a74", dawn))
    ctx.fill()
    # pavement edges
    for side in (-1, 1):
        ctx.new_path()
        ctx.move_to(W / 2 + side * 40, hz)
        ctx.line_to(W / 2 + side * 800, H)
        ctx.set_source_rgba(*mixc("#8a8a98", "#c8c8d0", dawn))
        ctx.set_line_width(18)
        ctx.stroke()

    def proj(z):  # z: 0 at horizon .. 1 at bottom of screen (nonlinear depth)
        return hz + (H - hz) * z

    # centre dashes moving toward camera
    for k in range(10):
        z = ((k / 10) + trav * 0.05) % 1.0
        z2 = min(1.0, z + 0.03)
        y1, y2 = proj(z ** 2), proj(z2 ** 2)
        w1, w2 = 4 + 40 * z ** 2, 4 + 40 * z2 ** 2
        ctx.new_path()
        ctx.move_to(W / 2 - w1, y1)
        ctx.line_to(W / 2 + w1, y1)
        ctx.line_to(W / 2 + w2, y2)
        ctx.line_to(W / 2 - w2, y2)
        ctx.close_path()
        ctx.set_source_rgba(0.95, 0.95, 0.85, 0.9)
        ctx.fill()
    # lamp posts both sides, streaming out
    items = []
    for k in range(6):
        z = ((k / 6) + trav * 0.05) % 1.0
        for side in (-1, 1):
            items.append((z, side, k))
    items.sort()
    for z, side, k in items:
        zz = z ** 2
        y = proj(zz)
        x = W / 2 + side * (60 + 1000 * zz)
        sc = 0.08 + 1.6 * zz
        hgt = 620 * sc
        rect(ctx, x - 9 * sc, y - hgt, 18 * sc, hgt, hexc("#1d1d24"), lw=max(1, 4 * sc))
        ctx.new_path()
        ctx.arc(x, y - hgt, 30 * sc, 0, 2 * math.pi)
        fill_stroke(ctx, hexc("#fff2b0") if dawn < 0.6 else hexc("#d8d8d8"), lw=max(1, 4 * sc))
        if dawn < 0.7:
            gl = cairo.RadialGradient(x, y - hgt, 5, x, y - hgt, 260 * sc)
            gl.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.5 * (1 - dawn))
            gl.add_color_stop_rgba(1, 1, 0.95, 0.6, 0)
            ctx.rectangle(x - 300 * sc, y - hgt - 300 * sc, 600 * sc, 600 * sc)
            ctx.set_source(gl)
            ctx.fill()
        # bushes at the kerb
        ellipse(ctx, x + side * 120 * sc, y - 20 * sc, 110 * sc, 60 * sc)
        fill_stroke(ctx, mixc("#1f3a24", "#3f7a3a", dawn), lw=max(1, 5 * sc), shade=0.2)


def speed_lines(ctx, t, amount=1.0):
    if amount <= 0:
        return
    for k in range(16):
        a = k * 2 * math.pi / 16 + 0.2
        r0 = 620 + ((t * 2400 + k * 137) % 500)
        ctx.new_path()
        ctx.move_to(W / 2 + math.cos(a) * r0, H * 0.5 + math.sin(a) * r0)
        ctx.line_to(W / 2 + math.cos(a) * (r0 + 220), H * 0.5 + math.sin(a) * (r0 + 220))
        ctx.set_source_rgba(1, 1, 1, 0.5 * amount)
        ctx.set_line_width(8)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()


def dizzy(ctx, t, x, y, s=1.0):
    """Stars orbiting a head."""
    for k in range(5):
        a = t * 4 + k * 2 * math.pi / 5
        px, py = x + math.cos(a) * 170 * s, y + math.sin(a) * 50 * s
        ctx.save()
        ctx.translate(px, py)
        ctx.rotate(t * 3 + k)
        ctx.new_path()
        for i in range(10):
            r = (30 if i % 2 == 0 else 13) * s
            aa = i * math.pi / 5 - math.pi / 2
            (ctx.move_to if i == 0 else ctx.line_to)(math.cos(aa) * r, math.sin(aa) * r)
        ctx.close_path()
        fill_stroke(ctx, hexc("#ffd23f"), lw=5 * s, ink=(0, 0, 0))
        ctx.restore()


def distance_bar(ctx, metres, goal=1000, y=330, alpha=1.0, fail=False):
    """Run tracker under the HUD: '420 / 1000 m' with a bar."""
    ctx.save()
    ctx.push_group()
    rrect(ctx, 140, y, 800, 120, 22, hexc("#15151c", 0.9), lw=0.01)
    text(ctx, "DISTANCE", 190, y + 36, 30, "#ffffff", stroke=0, font=HUD_FONT, anchor="l")
    col = "#ff4b4b" if fail else "#ffd23f"
    text(ctx, f"{int(metres)} / {goal} m", 900, y + 36, 40, col, stroke=0, font=HUD_FONT, anchor="r")
    rrect(ctx, 180, y + 72, 720, 22, 11, hexc("#33333d"), lw=0.01)
    if metres > 0:
        rrect(ctx, 180, y + 72, max(22, 720 * min(1, metres / goal)), 22, 11, hexc(col), lw=0.01)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


def story_card(ctx, t, p, lines, x=W / 2, y=860):
    """Instagram-style story on a phone: gradient photo area + caption lines."""
    k = ease_out_back(p)
    ctx.save()
    ctx.translate(x, y + (1 - k) * 700)
    rrect(ctx, -330, -560, 660, 1120, 70, hexc("#1d1d24"), lw=9)
    ctx.save()
    ctx.rectangle(-300, -520, 600, 1040)
    ctx.clip()
    g = cairo.LinearGradient(0, -520, 0, 520)
    g.add_color_stop_rgb(0, 1.0, 0.55, 0.35)
    g.add_color_stop_rgb(1, 0.55, 0.25, 0.65)
    ctx.rectangle(-300, -520, 600, 1040)
    ctx.set_source(g)
    ctx.fill()
    # progress bars + avatar
    for i in range(3):
        rrect(ctx, -280 + i * 190, -500, 180, 8, 4, hexc("#ffffff", 0.9 if i == 0 else 0.4), lw=0.01)
    ctx.arc(-240, -440, 34, 0, 2 * math.pi)
    fill_stroke(ctx, hexc("#e4566a"), lw=4, ink=(1, 1, 1))
    text(ctx, "J", -240, -438, 36, "#ffffff", stroke=0, font=HUD_FONT)
    text(ctx, "jess.xo", -190, -440, 36, "#ffffff", stroke=0, font=HUD_FONT, anchor="l")
    # sun + running path silhouette as the 'photo'
    ctx.arc(0, -60, 120, 0, 2 * math.pi)
    ctx.set_source_rgba(1, 0.92, 0.6, 1)
    ctx.fill()
    ctx.new_path()
    ctx.move_to(-300, 120)
    ctx.curve_to(-100, 40, 100, 160, 300, 60)
    ctx.line_to(300, 520)
    ctx.line_to(-300, 520)
    ctx.close_path()
    ctx.set_source_rgba(0.2, 0.12, 0.3, 1)
    ctx.fill()
    for i, l in enumerate(lines):
        rrect(ctx, -250, 230 + i * 100, 500, 84, 18, hexc("#ffffff", 0.92), lw=0.01)
        text(ctx, l, 0, 272 + i * 100, 50, "#15151c", stroke=0, font=HUD_FONT)
    ctx.restore()
    ctx.restore()


def _icon_nosugar(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    ctx.new_path()
    ctx.arc(0, 0, 62, 0, 2 * math.pi)
    ctx.arc_negative(0, 0, 22, 2 * math.pi, 0)
    fill_stroke(ctx, hexc("#ff8fb8"), lw=7, ink=(0, 0, 0))
    for k in range(8):
        a = k * 0.8
        ctx.new_path()
        ctx.move_to(math.cos(a) * 40, math.sin(a) * 40)
        ctx.line_to(math.cos(a) * 40 + 8, math.sin(a) * 40 + 4)
        ctx.set_source_rgb(1, 1, 1)
        ctx.set_line_width(6)
        ctx.stroke()
    ctx.new_path()
    ctx.arc(0, 0, 82, 0, 2 * math.pi)
    ctx.move_to(-58, -58)
    ctx.line_to(58, 58)
    ctx.set_source_rgb(0, 0, 0)
    ctx.set_line_width(22)
    ctx.stroke_preserve()
    ctx.set_source_rgb(0.95, 0.2, 0.2)
    ctx.set_line_width(12)
    ctx.stroke()
    ctx.restore()


def _icon_skincare(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    rrect(ctx, -40, -40, 80, 120, 18, hexc("#bfe8ff"), lw=7)
    rect(ctx, -14, -70, 28, 30, hexc("#ffffff"), lw=6)
    rect(ctx, -6, -86, 46, 14, hexc("#ffffff"), lw=5)
    rrect(ctx, -28, 0, 56, 40, 8, hexc("#ffffff"), lw=4)
    for k, (dx, dy) in enumerate(((60, -50), (72, -10), (52, 20))):
        ctx.new_path()
        ctx.arc(dx, dy, 10 - k * 2, 0, 2 * math.pi)
        ctx.set_source_rgba(0.7, 0.92, 1, 1)
        ctx.fill()
    ctx.restore()


ICONS.update({"nosugar": _icon_nosugar, "skincare": _icon_skincare})
