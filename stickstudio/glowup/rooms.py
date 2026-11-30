"""Flat vector sets for the glow-up series (1080x1920 world, floor line at y=FLOOR)."""
import math
import random

import cairo

from .toon import INK, ellipse, fill_stroke, hexc, mixc, prop_can, clamp

W, H = 1080, 1920
FLOOR = 1240

_r = random.Random(3)
FLOOR_CANS = [(_r.uniform(40, 1040), _r.uniform(FLOOR + 40, 1880), _r.uniform(-1.6, 1.6),
               _r.choice(["#2dc653", "#3a7bd5", "#e94f37", "#2dc653"])) for _ in range(22)]
CRUMBS = [(_r.uniform(0, W), _r.uniform(FLOOR + 20, H), _r.uniform(4, 9)) for _ in range(60)]


def rect(ctx, x, y, w, h, fill, lw=6):
    ctx.rectangle(x, y, w, h)
    fill_stroke(ctx, fill, lw)


def rrect(ctx, x, y, w, h, r, fill, lw=6):
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()
    fill_stroke(ctx, fill, lw)


def bedroom(ctx, t, mess=1.0, cans_left=None, day_light=0.0):
    """Gamer bedroom. mess 1 = disaster, 0 = clean. cans_left: how many floor cans remain (None = all)."""
    wall = mixc("#2a2350", "#5d6fb0", day_light)
    ctx.rectangle(0, 0, W, FLOOR)
    ctx.set_source_rgba(*wall)
    ctx.fill()
    # wall stripes
    for i in range(0, W, 120):
        ctx.rectangle(i, 0, 60, FLOOR)
        ctx.set_source_rgba(1, 1, 1, 0.025)
        ctx.fill()
    # skirting + floor
    ctx.rectangle(0, FLOOR, W, H - FLOOR)
    ctx.set_source_rgba(*mixc("#4a3426", "#7a5a3e", day_light))
    ctx.fill()
    for i in range(8):
        y = FLOOR + 30 + i * 90
        ctx.new_path()
        ctx.move_to(0, y)
        ctx.line_to(W, y)
        ctx.set_source_rgba(0, 0, 0, 0.18)
        ctx.set_line_width(4)
        ctx.stroke()
    rect(ctx, -10, FLOOR - 24, W + 20, 30, mixc("#1e1838", "#3b4778", day_light))

    # window with moon / day sky
    wx, wy, ww, wh = 640, 260, 300, 360
    rect(ctx, wx - 16, wy - 16, ww + 32, wh + 32, hexc("#d8d0c0"))
    sky = mixc("#101830", "#8fd0ff", day_light)
    rect(ctx, wx, wy, ww, wh, sky, lw=5)
    if day_light < 0.5:
        ctx.arc(wx + 210, wy + 100, 42, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 0.96, 0.8, 1 - day_light * 2)
        ctx.fill()
        for sx, sy in ((wx + 60, wy + 70), (wx + 120, wy + 200), (wx + 250, wy + 260), (wx + 40, wy + 300)):
            ctx.arc(sx, sy, 3.5 + 1.5 * math.sin(t * 3 + sx), 0, 2 * math.pi)
            ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - day_light * 2))
            ctx.fill()
    ctx.new_path()
    ctx.move_to(wx + ww / 2, wy)
    ctx.line_to(wx + ww / 2, wy + wh)
    ctx.move_to(wx, wy + wh / 2)
    ctx.line_to(wx + ww, wy + wh / 2)
    ctx.set_source_rgb(*hexc("#d8d0c0")[:3])
    ctx.set_line_width(14)
    ctx.stroke()
    # curtains (one fallen off the rail when messy)
    rect(ctx, wx - 70, wy - 50, 70, wh + 120, mixc("#6b2f4f", "#e8b04a", day_light))
    if mess < 0.5:
        rect(ctx, wx + ww, wy - 50, 70, wh + 120, mixc("#6b2f4f", "#e8b04a", day_light))

    # poster (torn when messy)
    ctx.save()
    ctx.translate(120, 520)
    ctx.rotate(-0.06 if mess > 0.5 else 0)
    rect(ctx, 0, 0, 200, 260, hexc("#e8473f"))
    ctx.arc(100, 110, 52, 0, 2 * math.pi)
    ctx.set_source_rgba(*hexc("#ffd23f"))
    ctx.fill()
    ctx.select_font_face("Anton")
    ctx.set_font_size(46)
    ctx.move_to(22, 236)
    ctx.set_source_rgb(1, 1, 1)
    ctx.show_text("LEVEL UP")
    if mess > 0.5:
        ctx.new_path()
        ctx.move_to(230, 0)
        ctx.line_to(170, 0)
        ctx.line_to(230, 70)
        ctx.close_path()
        ctx.set_source_rgba(*wall)
        ctx.fill()
    ctx.restore()

    # bed (left)
    rect(ctx, -40, 980, 420, 260, hexc("#3c3050"))
    sheet = mixc("#8a8f7a", "#eef2f8", 1 - mess)
    ctx.new_path()
    ctx.move_to(-40, 990)
    for i in range(9):
        x = -40 + i * 52
        ctx.line_to(x + 26, 960 + (math.sin(i * 1.7) * 26 * mess))
        ctx.line_to(x + 52, 990)
    ctx.line_to(380, 1110)
    ctx.line_to(-40, 1110)
    ctx.close_path()
    fill_stroke(ctx, sheet)
    rrect(ctx, 20, 920, 150, 70, 30, hexc("#f2efe6"))

    # desk + monitor (right)
    rect(ctx, 700, 960, 360, 30, hexc("#5a3e2a"))
    rect(ctx, 720, 990, 26, 250, hexc("#4a3426"))
    rect(ctx, 1010, 990, 26, 250, hexc("#4a3426"))
    rect(ctx, 760, 760, 260, 170, hexc("#1d1d24"))
    glow = 0.6 + 0.4 * math.sin(t * 7) * mess
    rect(ctx, 774, 774, 232, 142, mixc("#3fe0c5", "#6bd3ff", 1 - mess), lw=3)
    ctx.set_source_rgba(1, 1, 1, 0.12 * glow)
    ctx.rectangle(774, 774, 232, 142)
    ctx.fill()
    rect(ctx, 870, 930, 40, 30, hexc("#1d1d24"))
    # pizza box + cans on the desk
    if mess > 0.3:
        rect(ctx, 720, 935, 140, 26, hexc("#d9a55b"), lw=5)
        for i, cx in enumerate((900, 940, 980)):
            ctx.save()
            ctx.translate(cx, 955)
            ctx.scale(0.7, 0.7)
            prop_can(ctx, col=["#2dc653", "#3a7bd5", "#2dc653"][i])
            ctx.restore()

    # floor junk
    n = len(FLOOR_CANS) if cans_left is None else max(0, min(len(FLOOR_CANS), cans_left))
    if mess > 0.05:
        for x, y, r in CRUMBS[: int(len(CRUMBS) * mess)]:
            ctx.arc(x, y, r, 0, 2 * math.pi)
            ctx.set_source_rgba(*hexc("#d9a55b", 0.8))
            ctx.fill()
        # socks
        for sx, sy, a in ((420, 1300, 0.3), (180, 1700, -0.5)):
            ctx.save()
            ctx.translate(sx, sy)
            ctx.rotate(a)
            rrect(ctx, -40, -14, 80, 28, 14, hexc("#efefef"), lw=5)
            ctx.restore()
    for x, y, a, col in FLOOR_CANS[:n]:
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(a)
        ctx.scale(0.8, 0.8)
        prop_can(ctx, crushed=0.4, col=col)
        ctx.restore()


def rays(ctx, t, c1="#3d1f6e", c2="#5a2fa0", n=16, cx=W / 2, cy=H * 0.55):
    """Purple sunburst for reveals and the top-comment end card."""
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(*hexc(c1))
    ctx.fill()
    a0 = t * 0.25
    for i in range(n):
        a = a0 + i * 2 * math.pi / n
        ctx.new_path()
        ctx.move_to(cx, cy)
        ctx.line_to(cx + math.cos(a) * 3000, cy + math.sin(a) * 3000)
        ctx.line_to(cx + math.cos(a + math.pi / n) * 3000, cy + math.sin(a + math.pi / n) * 3000)
        ctx.close_path()
        ctx.set_source_rgba(*hexc(c2))
        ctx.fill()
    # vignette
    g = cairo.RadialGradient(cx, cy, 200, cx, cy, 1300)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()


def street(ctx, t, scroll=0.0):
    """Night street for the walk: parallax houses and lamps scroll left as Dex walks."""
    ctx.rectangle(0, 0, W, H)
    g = cairo.LinearGradient(0, 0, 0, FLOOR)
    g.add_color_stop_rgb(0, 0.10, 0.09, 0.24)
    g.add_color_stop_rgb(1, 0.36, 0.22, 0.42)
    ctx.set_source(g)
    ctx.fill()
    ctx.arc(820, 300, 60, 0, 2 * math.pi)
    ctx.set_source_rgba(1, 0.96, 0.8, 1)
    ctx.fill()
    off = -(scroll * 0.4) % 520
    for k in range(-1, 4):
        x = off + k * 520 - 100
        rect(ctx, x, 760, 380, 480, hexc("#2c2a48"))
        ctx.new_path()
        ctx.move_to(x - 30, 770)
        ctx.line_to(x + 190, 600)
        ctx.line_to(x + 410, 770)
        ctx.close_path()
        fill_stroke(ctx, hexc("#3b2a4a"))
        for wxx in (x + 50, x + 230):
            rect(ctx, wxx, 860, 100, 110, hexc("#ffd36b"), lw=5)
        rect(ctx, x + 150, 1060, 80, 180, hexc("#5a3e2a"))
    ctx.rectangle(0, FLOOR, W, H - FLOOR)
    ctx.set_source_rgba(*hexc("#4a4a58"))
    ctx.fill()
    rect(ctx, -10, FLOOR, W + 20, 60, hexc("#8a8a98"))
    off2 = -(scroll) % 600
    for k in range(-1, 3):
        x = off2 + k * 600
        rect(ctx, x, 700, 22, 540, hexc("#1d1d24"))
        ellipse(ctx, x + 11, 690, 40, 22)
        fill_stroke(ctx, hexc("#fff2b0"))
        gg = cairo.RadialGradient(x + 11, 700, 10, x + 11, 900, 420)
        gg.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.35)
        gg.add_color_stop_rgba(1, 1, 0.95, 0.6, 0)
        ctx.rectangle(x - 420, 680, 860, 700)
        ctx.set_source(gg)
        ctx.fill()
    off3 = -(scroll * 1.0) % 160
    for k in range(-1, 8):
        rect(ctx, off3 + k * 160, 1500, 90, 16, hexc("#e8e8e8"), lw=0.01)
