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
    # floor planks: alternating tone + nail dots
    for i in range(8):
        y = FLOOR + 30 + i * 90
        off = (i * 230) % 400
        for x in range(-400 + off, W, 400):
            ctx.new_path()
            ctx.move_to(x, y)
            ctx.line_to(x, y + 90)
            ctx.set_source_rgba(0, 0, 0, 0.15)
            ctx.set_line_width(4)
            ctx.stroke()
        if i % 2:
            ctx.rectangle(0, y, W, 90)
            ctx.set_source_rgba(1, 1, 1, 0.025)
            ctx.fill()
    # wall: top-down darkening + ambient occlusion where wall meets floor
    gw = cairo.LinearGradient(0, 0, 0, FLOOR)
    gw.add_color_stop_rgba(0, 0, 0, 0, 0.35)
    gw.add_color_stop_rgba(0.5, 0, 0, 0, 0.0)
    gw.add_color_stop_rgba(0.92, 0, 0, 0, 0.0)
    gw.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    ctx.rectangle(0, 0, W, FLOOR)
    ctx.set_source(gw)
    ctx.fill()
    gf = cairo.LinearGradient(0, FLOOR, 0, FLOOR + 160)
    gf.add_color_stop_rgba(0, 0, 0, 0, 0.45)
    gf.add_color_stop_rgba(1, 0, 0, 0, 0.0)
    ctx.rectangle(0, FLOOR, W, 160)
    ctx.set_source(gf)
    ctx.fill()
    rect(ctx, -10, FLOOR - 24, W + 20, 30, mixc("#1e1838", "#3b4778", day_light))
    # gamer LED strip under the ceiling (purple/pink cycle), half of it dead when messy
    led = (0.75 + 0.25 * math.sin(t * 2), 0.25, 0.95)
    for x in range(0, W, 40):
        dead = mess > 0.5 and 300 < x < 520
        ctx.rectangle(x + 4, 18, 30, 12)
        ctx.set_source_rgba(*(led if not dead else (0.2, 0.2, 0.25)), 1)
        ctx.fill()
    gl = cairo.LinearGradient(0, 0, 0, 260)
    gl.add_color_stop_rgba(0, *led, 0.35)
    gl.add_color_stop_rgba(1, *led, 0.0)
    ctx.rectangle(0, 0, W, 260)
    ctx.set_source(gl)
    ctx.fill()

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
    if mess > 0.3:
        # laundry pile, floor pizza box, noodle cups
        ctx.save()
        ctx.translate(880, 1420)
        for k, (dx, dy, rx, ry, c) in enumerate(((-60, 0, 90, 46, "#4a6fa5"), (40, -10, 80, 50, "#a54a4a"),
                                                  (-10, -40, 70, 40, "#3a3a44"), (60, -50, 40, 26, "#e8e8e8"))):
            ellipse(ctx, dx, dy, rx, ry, 0.1 * k)
            fill_stroke(ctx, hexc(c), lw=5, shade=0.2)
        ctx.restore()
        ctx.save()
        ctx.translate(560, 1820)
        ctx.rotate(-0.12)
        rect(ctx, -150, -40, 300, 60, hexc("#d9a55b"), lw=6)
        ctx.new_path()
        ctx.move_to(-150, -40)
        ctx.line_to(-110, -150)
        ctx.line_to(190, -150)
        ctx.line_to(150, -40)
        ctx.close_path()
        fill_stroke(ctx, hexc("#e8b86a"), lw=6)
        ellipse(ctx, 20, -95, 70, 28)
        ctx.set_source_rgba(*hexc("#c0392b", 0.8))
        ctx.fill()
        ctx.restore()
        for cx, cy in ((330, 1350), (720, 1700)):
            ctx.new_path()
            ctx.move_to(cx - 34, cy - 50)
            ctx.line_to(cx + 34, cy - 50)
            ctx.line_to(cx + 24, cy + 20)
            ctx.line_to(cx - 24, cy + 20)
            ctx.close_path()
            fill_stroke(ctx, hexc("#f4f0e6"), lw=5, shade=0.2)
            ctx.rectangle(cx - 30, cy - 34, 60, 14)
            ctx.set_source_rgba(*hexc("#e4566a"))
            ctx.fill()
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


_GRAIN = None


def grain(ctx, t, amount=0.05):
    """Animated film grain + vignette over the finished frame."""
    global _GRAIN
    if _GRAIN is None:
        import numpy as np
        rng = np.random.default_rng(1)
        n = (rng.random((512, 512)) * 255).astype(np.uint8)
        arr = np.dstack([n, n, n, np.full_like(n, 255)])
        _GRAIN = cairo.ImageSurface.create_for_data(bytearray(arr.tobytes()), cairo.FORMAT_ARGB32, 512, 512)
    pat = cairo.SurfacePattern(_GRAIN)
    pat.set_extend(cairo.EXTEND_REPEAT)
    m = cairo.Matrix()
    k = int(t * 24)
    m.translate((k * 137) % 512, (k * 291) % 512)
    pat.set_matrix(m)
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_OVERLAY)
    ctx.set_source(pat)
    ctx.paint_with_alpha(amount)
    ctx.restore()
    g = cairo.RadialGradient(W / 2, H * 0.48, 500, W / 2, H * 0.48, 1250)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.42)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()


def bedroom_fx(ctx, t, mess=1.0, day_light=0.0):
    """Light pass drawn OVER the character: monitor glow, moon beam, floating dust."""
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_SCREEN)
    flick = 0.85 + 0.15 * math.sin(t * 9) * math.sin(t * 2.3)
    g = cairo.RadialGradient(890, 850, 40, 890, 850, 620)
    g.add_color_stop_rgba(0, 0.25, 0.9, 0.8, 0.38 * flick)
    g.add_color_stop_rgba(1, 0.25, 0.9, 0.8, 0.0)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()
    if day_light < 0.6:
        ctx.new_path()
        ctx.move_to(640, 260)
        ctx.line_to(940, 260)
        ctx.line_to(700, 1900)
        ctx.line_to(140, 1900)
        ctx.close_path()
        gb = cairo.LinearGradient(0, 260, 0, 1900)
        gb.add_color_stop_rgba(0, 0.55, 0.6, 1.0, 0.16 * (1 - day_light))
        gb.add_color_stop_rgba(1, 0.55, 0.6, 1.0, 0.0)
        ctx.set_source(gb)
        ctx.fill()
    for k in range(18):  # dust motes drifting in the beam
        x = 300 + ((k * 97 + t * (8 + k % 5)) % 560)
        y = 500 + ((k * 211 - t * (5 + k % 3) * 6) % 1200)
        ctx.arc(x, y, 2 + k % 3, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.35 * mess)
        ctx.fill()
    ctx.restore()
