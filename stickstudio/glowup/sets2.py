"""Home sets for full-day montages: bathroom mirror POV, crime tape, kitchen fridge, sink pour, frying pan,
shower with steam, time-lapse overlay, snooze slam."""
import math
import random

import cairo

from .toon import INK, ellipse, fill_stroke, hexc, mixc, clamp, lerp, tube, prop_can
from .rooms import rrect, rect, W, H
from .hud import text, HUD_FONT, ease_out_back


# ------------------------------------------------------------------ bathroom
def bathroom(ctx, t, light=1.0):
    """Tiled bathroom wall with a window letting in harsh morning light."""
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(*mixc("#2c4a52", "#9fd3d8", light))
    ctx.fill()
    for y in range(0, H, 90):
        for x in range(-45 * ((y // 90) % 2), W, 90):
            ctx.rectangle(x + 3, y + 3, 84, 84)
            ctx.set_source_rgba(1, 1, 1, 0.12)
            ctx.fill()
    # window + god rays
    rect(ctx, 760, 180, 240, 300, hexc("#fff6d8"), lw=10)
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_SCREEN)
    ctx.new_path()
    ctx.move_to(760, 180)
    ctx.line_to(1000, 180)
    ctx.line_to(700, 1900)
    ctx.line_to(100, 1900)
    ctx.close_path()
    g = cairo.LinearGradient(0, 180, 0, 1900)
    g.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.45 * light)
    g.add_color_stop_rgba(1, 1, 0.95, 0.7, 0.0)
    ctx.set_source(g)
    ctx.fill()
    ctx.restore()
    # towel rail
    rect(ctx, 60, 520, 260, 16, hexc("#c8c8d0"), lw=5)
    ctx.new_path()
    ctx.move_to(90, 528)
    ctx.line_to(290, 528)
    ctx.line_to(280, 820)
    ctx.line_to(100, 820)
    ctx.close_path()
    fill_stroke(ctx, hexc("#e4566a"), shade=0.2)


def mirror_frame(ctx, t, crack=0.0):
    """Overlay that turns the whole frame into a mirror: thick frame, glass streaks, toothpaste spots."""
    ctx.new_path()
    fw = 70
    for (x, y, w, h) in ((0, 0, W, fw + 200), (0, H - fw - 120, W, fw + 120), (0, 0, fw, H), (W - fw, 0, fw, H)):
        ctx.rectangle(x, y, w, h)
        ctx.set_source_rgba(*hexc("#e8e2d2"))
        ctx.fill()
    rrect(ctx, fw, fw + 200, W - 2 * fw, H - 2 * fw - 320, 30, hexc("#000000", 0.0), lw=12)
    for k in range(4):  # glass streaks
        ctx.new_path()
        x0 = 150 + k * 260
        ctx.move_to(x0, 320)
        ctx.line_to(x0 + 220, 320 + 220)
        ctx.set_source_rgba(1, 1, 1, 0.12)
        ctx.set_line_width(40)
        ctx.stroke()
    rr = random.Random(4)
    for k in range(14):  # toothpaste spots
        ctx.arc(rr.uniform(120, 960), rr.uniform(380, 1600), rr.uniform(4, 10), 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.75)
        ctx.fill()
    # sink edge at the bottom
    rrect(ctx, 40, H - 170, W - 80, 120, 40, hexc("#f4f4f6"), lw=8)


def crime_tape(ctx, t, p):
    """Two diagonal 'DO NOT CROSS' tapes slapped across the screen."""
    if p <= 0:
        return
    for k, (ang, y, delay) in enumerate(((-0.22, 760, 0.0), (0.18, 1240, 0.2))):
        pp = ease_out_back(clamp((p - delay) / 0.5))
        if pp <= 0:
            continue
        ctx.save()
        ctx.translate(W / 2, y)
        ctx.rotate(ang)
        ctx.translate((1 - pp) * (-1400 if k == 0 else 1400), 0)
        ctx.rectangle(-900, -70, 1800, 140)
        fill_stroke(ctx, hexc("#ffd23f"), lw=8, ink=(0, 0, 0))
        for i in range(-3, 4):
            text(ctx, "DO NOT CROSS", i * 520, 2, 74, "#15151c", stroke=0, font=HUD_FONT)
        ctx.restore()


# ------------------------------------------------------------------ kitchen
def kitchen(ctx, t):
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(*hexc("#e8c46a"))
    ctx.fill()
    for x in range(0, W, 100):
        ctx.rectangle(x, 0, 50, 1180)
        ctx.set_source_rgba(1, 1, 1, 0.08)
        ctx.fill()
    # cabinets
    for x in range(40, W - 40, 250):
        rect(ctx, x, 140, 230, 300, hexc("#7a9e5a"), lw=7)
        ctx.arc(x + 200, 300, 10, 0, 2 * math.pi)
        fill_stroke(ctx, hexc("#d8d8d8"), lw=4)
    # counter
    rect(ctx, -10, 1180, W + 20, 60, hexc("#d8d0c0"))
    rect(ctx, -10, 1240, W + 20, 700, hexc("#6a8a4a"))
    for x in range(40, W, 250):
        rect(ctx, x, 1290, 220, 560, hexc("#7a9e5a"), lw=6)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.25)
    g.add_color_stop_rgba(0.5, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.3)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g)
    ctx.fill()


def fridge(ctx, t, open_p=1.0, lemon=True, cans=1.0, x=540, y=1000, s=1.0):
    """Fridge stuffed with energy drinks (and one sad lemon). open_p swings the door."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rrect(ctx, -330, -620, 660, 1240, 40, hexc("#eef2f6"), lw=10)
    rrect(ctx, -300, -590, 600, 1180, 24, hexc("#cfe6f2"), lw=6)
    # inner light
    g = cairo.RadialGradient(0, -500, 20, 0, -300, 800)
    g.add_color_stop_rgba(0, 1, 1, 0.9, 0.8 * open_p)
    g.add_color_stop_rgba(1, 1, 1, 0.9, 0.0)
    ctx.rectangle(-300, -590, 600, 1180)
    ctx.set_source(g)
    ctx.fill()
    cols = ["#2dc653", "#3a7bd5", "#2dc653", "#e94f37"]
    for r, sy in enumerate((-420, -150, 120, 390)):
        rect(ctx, -300, sy + 60, 600, 14, hexc("#ffffff", 0.9), lw=4)
        n = int(7 * cans + 0.999) if cans > 0 else 0
        for i in range(n):
            ctx.save()
            ctx.translate(-250 + i * 82, sy + 70)
            ctx.scale(1.4, 1.4)
            prop_can(ctx, 0.0, cols[(i + r) % 4])
            ctx.restore()
    if lemon:
        ellipse(ctx, 190, 520, 44, 34, 0.2)
        fill_stroke(ctx, hexc("#f4e04a"), lw=6, shade=0.25)
        ctx.new_path()  # sad face
        ctx.arc(176, 512, 4, 0, 2 * math.pi)
        ctx.arc(204, 512, 4, 0, 2 * math.pi)
        ctx.set_source_rgb(*INK)
        ctx.fill()
        ctx.new_path()
        ctx.arc(190, 540, 12, 1.2 * math.pi, 1.8 * math.pi)
        ctx.set_line_width(3)
        ctx.stroke()
    # door swinging open (drawn as a skewed panel on the right)
    if open_p < 1:
        w = 640 * (1 - open_p)
        rrect(ctx, -330, -620, max(20, w), 1240, 30, hexc("#f4f6f8"), lw=10)
    else:
        ctx.new_path()
        ctx.move_to(330, -620)
        ctx.line_to(430, -560)
        ctx.line_to(430, 560)
        ctx.line_to(330, 620)
        ctx.close_path()
        fill_stroke(ctx, hexc("#dfe4ea"), lw=8)
    ctx.restore()


def sink_pour(ctx, t, p, x=540, y=1200):
    """Can tipped over a sink, green stream pouring out."""
    rrect(ctx, x - 340, y - 40, 680, 220, 50, hexc("#c8ccd4"), lw=9)
    rrect(ctx, x - 300, y - 20, 600, 150, 40, hexc("#8a8e96"), lw=6)
    ctx.arc(x, y + 60, 26, 0, 2 * math.pi)
    fill_stroke(ctx, hexc("#3a3a40"), lw=5)
    # tap
    tube(ctx, x + 220, y - 40, x + 220, y - 260, 40, hexc("#c8ccd4"))
    tube(ctx, x + 220, y - 260, x + 100, y - 260, 40, hexc("#c8ccd4"))
    # tilted can pouring
    ctx.save()
    ctx.translate(x - 80, y - 360)
    ctx.rotate(2.2 + 0.1 * math.sin(t * 8))
    ctx.scale(3.0, 3.0)
    prop_can(ctx, 0.0, "#2dc653")
    ctx.restore()
    for k in range(10):  # stream
        yy = y - 300 + ((t * 900 + k * 40) % 360)
        ctx.arc(x - 30 + math.sin(yy * 0.05) * 6, yy, 16, 0, 2 * math.pi)
        ctx.set_source_rgba(0.35, 0.95, 0.35, 0.85)
        ctx.fill()
    ellipse(ctx, x, y + 60, 120 * p + 30, 30 * p + 10)
    ctx.set_source_rgba(0.35, 0.95, 0.35, 0.7)
    ctx.fill()


def frying_pan(ctx, t, x=540, y=1150, s=1.0, done=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    # stove
    rect(ctx, -420, 40, 840, 90, hexc("#2a2a30"), lw=8)
    for k in range(3):  # flames
        fx = -120 + k * 120
        ctx.new_path()
        ctx.move_to(fx - 30, 40)
        ctx.curve_to(fx - 30, 10 - 20 * math.sin(t * 20 + k), fx + 30, 10, fx + 30, 40)
        ctx.set_source_rgba(0.3, 0.6, 1, 0.9)
        ctx.fill()
    tube(ctx, 300, -10, 560, -60, 50, hexc("#2a2a30"))
    ellipse(ctx, 0, -10, 320, 90)
    fill_stroke(ctx, hexc("#3a3a42"), lw=9)
    ellipse(ctx, 0, -20, 280, 70)
    ctx.set_source_rgba(*hexc("#55555e"))
    ctx.fill()
    for ex in (-90, 100):  # two eggs
        ctx.new_path()
        for i in range(12):
            a = i * math.pi / 6
            r = 95 + 12 * math.sin(i * 2.7)
            (ctx.move_to if i == 0 else ctx.line_to)(ex + math.cos(a) * r, -20 + math.sin(a) * r * 0.42)
        ctx.close_path()
        fill_stroke(ctx, hexc("#ffffff"), lw=5)
        ellipse(ctx, ex + 6, -26, 36, 24)
        fill_stroke(ctx, mixc("#ffcf3a", "#ff9a1a", done), lw=5, shade=0.25)
    for k in range(5):  # steam
        ph = (t * 0.7 + k / 5) % 1
        ctx.new_path()
        sx = -160 + k * 80
        for i in range(10):
            yy = -60 - ph * 300 - i * 14
            (ctx.move_to if i == 0 else ctx.line_to)(sx + math.sin(yy * 0.05 + k) * 14, yy)
        ctx.set_source_rgba(1, 1, 1, 0.55 * (1 - ph))
        ctx.set_line_width(10)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    ctx.restore()


def shower(ctx, t, steam=1.0):
    """Shower stall: tiles, curtain on a rail, falling water, rising steam."""
    bathroom(ctx, t, light=0.6)
    rect(ctx, 100, 220, 880, 16, hexc("#c8c8d0"), lw=5)
    for k in range(9):  # curtain folds
        x = 110 + k * 98
        ctx.new_path()
        ctx.move_to(x, 236)
        ctx.curve_to(x + 30, 900, x - 20, 1300, x + 10, 1800)
        ctx.line_to(x + 98, 1800)
        ctx.curve_to(x + 78, 1300, x + 128, 900, x + 98, 236)
        ctx.close_path()
        fill_stroke(ctx, hexc("#7fd6c8" if k % 2 else "#5fc0b4"), lw=5)
    for k in range(5):  # ducks print
        ctx.arc(200 + k * 170, 900 + (k % 2) * 260, 26, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 0.85, 0.2, 0.8)
        ctx.fill()


def steam_fog(ctx, t, amount=1.0):
    if amount <= 0:
        return
    for k in range(14):
        x = (k * 173 + t * 40) % (W + 400) - 200
        y = 300 + (k * 241) % 1300 - (t * 60) % 200
        r = 220 + (k * 37) % 160
        g = cairo.RadialGradient(x, y, 10, x, y, r)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.35 * amount)
        g.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.set_source(g)
        ctx.fill()


def music_notes(ctx, t, x, y):
    for k in range(3):
        ph = (t * 0.9 + k / 3) % 1
        nx = x + k * 70 + math.sin(t * 3 + k) * 20
        ny = y - ph * 260
        ctx.save()
        ctx.translate(nx, ny)
        ellipse(ctx, 0, 0, 20, 15, -0.4)
        ctx.set_source_rgba(0.1, 0.1, 0.15, 1 - ph)
        ctx.fill()
        ctx.rectangle(14, -70, 7, 70)
        ctx.fill()
        ctx.restore()


def timelapse(ctx, t, speed="8X"):
    """Fast-forward overlay: >> 8X badge + REC-style frame corners."""
    ctx.save()
    ctx.translate(W - 230, 420)
    for i in range(2):
        ctx.new_path()
        ctx.move_to(i * 50 - 40, -36)
        ctx.line_to(i * 50, 0)
        ctx.line_to(i * 50 - 40, 36)
        ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 1)
        ctx.fill()
    text(ctx, speed, 70, 0, 80, "#ffffff", stroke=12, font=HUD_FONT, anchor="l")
    ctx.restore()
    for cx, cy, sx, sy in ((60, 340, 1, 1), (W - 60, 340, -1, 1), (60, H - 260, 1, -1), (W - 60, H - 260, -1, -1)):
        ctx.new_path()
        ctx.move_to(cx, cy + 80 * sy)
        ctx.line_to(cx, cy)
        ctx.line_to(cx + 80 * sx, cy)
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.set_line_width(10)
        ctx.stroke()


def slam_hand(ctx, t, p, x=540, y=760):
    """A big mitten hand slamming down from the top of frame (p 0..1 = down)."""
    from .toon import _sk
    yy = lerp(-200, y, clamp(p))
    tube(ctx, x + 40, -300, x, yy - 60, 110, hexc("#d9a23a"))
    ellipse(ctx, x, yy, 120, 95)
    fill_stroke(ctx, _sk(), shade=0.25)


# ------------------------------------------------------------------ Day 3 props
def big_x(ctx, p, x=W / 2, y=900, s=1.0):
    """Huge red X that slams in (p 0..1)."""
    if p <= 0:
        return
    k = ease_out_back(clamp(p))
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k * s, k * s)
    for a in (0.78, -0.78):
        ctx.save()
        ctx.rotate(a)
        rrect(ctx, -60, -330, 120, 660, 40, hexc("#ff2e2e"), lw=12)
        ctx.restore()
    ctx.restore()


def dish_soap(ctx, x, y, s=1.0, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    rrect(ctx, -70, -160, 140, 300, 40, hexc("#ffd23f"), lw=8)
    rect(ctx, -22, -220, 44, 64, hexc("#e8312f"), lw=6)
    rrect(ctx, -55, -60, 110, 110, 14, hexc("#ffffff"), lw=5)
    text(ctx, "DISH", 0, -20, 40, "#2f80ff", stroke=0, font=HUD_FONT)
    text(ctx, "SOAP", 0, 22, 40, "#2f80ff", stroke=0, font=HUD_FONT)
    ctx.restore()


def cleanser(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rrect(ctx, -60, -150, 120, 280, 30, hexc("#bfe8ff"), lw=8)
    rect(ctx, -18, -200, 36, 50, hexc("#ffffff"), lw=6)
    rect(ctx, -10, -226, 60, 20, hexc("#ffffff"), lw=5)
    rrect(ctx, -46, -40, 92, 90, 12, hexc("#ffffff"), lw=5)
    text(ctx, "FACE", 0, -10, 32, "#1fa85a", stroke=0, font=HUD_FONT)
    text(ctx, "WASH", 0, 24, 32, "#1fa85a", stroke=0, font=HUD_FONT)
    ctx.restore()


def pillowcase(ctx, t, x=W / 2, y=980, s=1.0, alive=0.0, clean=0.0):
    """The horror pillowcase. alive 0..1 makes it wobble and breathe; clean 0..1 washes it."""
    ctx.save()
    ctx.translate(x + math.sin(t * 23) * 8 * alive, y)
    ctx.scale(s * (1 + 0.04 * math.sin(t * 6) * alive), s * (1 - 0.04 * math.sin(t * 6) * alive))
    rrect(ctx, -380, -240, 760, 480, 120, mixc("#b8a878", "#f4f6fa", clean), lw=10)
    if clean < 0.9:
        rr = random.Random(9)
        for k in range(16):
            ellipse(ctx, rr.uniform(-300, 300), rr.uniform(-170, 170), rr.uniform(25, 70), rr.uniform(18, 45),
                    rr.uniform(0, 3))
            ctx.set_source_rgba(0.45, 0.32, 0.12, 0.55 * (1 - clean))
            ctx.fill()
        # drool outline of a face
        ellipse(ctx, -60, 20, 150, 110)
        ctx.set_source_rgba(0.5, 0.45, 0.2, 0.35 * (1 - clean))
        ctx.set_line_width(14)
        ctx.stroke()
        if alive > 0:  # it has eyes now
            for ex in (-120, 120):
                ellipse(ctx, ex, -60, 36, 44)
                fill_stroke(ctx, hexc("#ffffff"), lw=6)
                ctx.arc(ex + 6 * math.sin(t * 2), -50, 15, 0, 2 * math.pi)
                ctx.set_source_rgb(0.05, 0.05, 0.05)
                ctx.fill()
    ctx.restore()


def washing_machine(ctx, t, x=W / 2, y=1000, s=1.0, spin=1.0, contents="#b8a878"):
    ctx.save()
    ctx.translate(x + math.sin(t * 40) * 6 * spin, y)
    ctx.scale(s, s)
    rrect(ctx, -360, -460, 720, 920, 40, hexc("#f2f4f8"), lw=10)
    rect(ctx, -360, -460, 720, 150, hexc("#dfe3ea"), lw=8)
    for k in range(3):
        ctx.arc(-240 + k * 80, -385, 22, 0, 2 * math.pi)
        fill_stroke(ctx, hexc("#9aa3b0"), lw=5)
    rrect(ctx, 120, -420, 180, 70, 12, hexc("#1d2a1d"), lw=5)
    text(ctx, "HOT 90", 210, -384, 40, "#ff4b3a", stroke=0, font=HUD_FONT)
    ctx.arc(0, 90, 270, 0, 2 * math.pi)
    fill_stroke(ctx, hexc("#c8ccd4"), lw=10)
    ctx.save()
    ctx.arc(0, 90, 220, 0, 2 * math.pi)
    ctx.clip()
    ctx.rectangle(-230, -140, 460, 460)
    ctx.set_source_rgba(0.55, 0.75, 0.95, 1)
    ctx.fill()
    ctx.translate(0, 90)
    ctx.rotate(t * 9 * spin)
    for k in range(5):
        ctx.save()
        ctx.rotate(k * 1.25)
        ellipse(ctx, 110, 0, 90, 50)
        ctx.set_source_rgba(*hexc(contents))
        ctx.fill()
        ctx.restore()
    for k in range(14):
        a = k * 0.45
        ctx.arc(math.cos(a) * 160, math.sin(a) * 160, 14, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.85)
        ctx.fill()
    ctx.restore()
    ctx.new_path()
    ctx.arc(-80, 0, 180, 3.6, 4.3)
    ctx.set_source_rgba(1, 1, 1, 0.6)
    ctx.set_line_width(18)
    ctx.stroke()
    ctx.restore()


def tip_icon(ctx, kind, x, y, s=1.0):
    """Moisturiser / sunscreen / water / sleep icons for the rapid-tip montage."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    if kind == "moist":
        rrect(ctx, -110, -60, 220, 150, 40, hexc("#ffffff"), lw=9)
        rrect(ctx, -120, -110, 240, 60, 20, hexc("#ff9ac0"), lw=9)
    elif kind == "sun":
        rrect(ctx, -70, -150, 140, 280, 36, hexc("#ffb02e"), lw=9)
        rect(ctx, -26, -200, 52, 50, hexc("#ffffff"), lw=7)
        text(ctx, "SPF", 0, -10, 60, "#ffffff", stroke=10, font=HUD_FONT)
        text(ctx, "50", 0, 60, 60, "#ffffff", stroke=10, font=HUD_FONT)
    elif kind == "water":
        ctx.new_path()
        ctx.move_to(-90, -150)
        ctx.line_to(90, -150)
        ctx.line_to(70, 150)
        ctx.line_to(-70, 150)
        ctx.close_path()
        fill_stroke(ctx, hexc("#dff4ff"), lw=9)
        ctx.new_path()
        ctx.move_to(-82, -40)
        ctx.line_to(82, -40)
        ctx.line_to(70, 150)
        ctx.line_to(-70, 150)
        ctx.close_path()
        ctx.set_source_rgba(0.35, 0.65, 1.0, 0.85)
        ctx.fill()
    else:  # sleep moon
        ctx.new_path()
        ctx.arc(0, 0, 140, 0, 2 * math.pi)
        ctx.arc_negative(60, -40, 120, 2 * math.pi, 0)
        fill_stroke(ctx, hexc("#ffe58a"), lw=9)
        text(ctx, "Z", 120, -120, 90, "#ffffff", stroke=14, font=HUD_FONT)
    ctx.restore()


def _icon_scissors(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    for side in (-1, 1):
        ctx.save()
        ctx.rotate(side * 0.35)
        rrect(ctx, -10, -90, 20, 120, 10, hexc("#d8dde6"), lw=6)
        ctx.restore()
        ctx.new_path()
        ctx.arc(side * 30, 60, 26, 0, 2 * math.pi)
        ctx.set_source_rgb(0, 0, 0)
        ctx.set_line_width(18)
        ctx.stroke_preserve()
        ctx.set_source_rgb(1, 0.3, 0.3)
        ctx.set_line_width(9)
        ctx.stroke()
    ctx.restore()


def _icon_dumbbell(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    rrect(ctx, -70, -12, 140, 24, 10, hexc("#d8dde6"), lw=6)
    for side in (-1, 1):
        rrect(ctx, side * 70 - (0 if side > 0 else 34), -55, 34, 110, 10, hexc("#3a3a44"), lw=6)
        rrect(ctx, side * 104 - (0 if side > 0 else 22), -38, 22, 76, 8, hexc("#3a3a44"), lw=6)
    ctx.restore()


from .hud import ICONS  # noqa: E402
ICONS.update({"scissors": _icon_scissors, "dumbbell": _icon_dumbbell})


# ------------------------------------------------------------------ Day 4: gym
def gym(ctx, t, dark=0.0):
    """Gym interior: concrete wall, mirror strip, neon sign, weight racks, rubber floor."""
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(*mixc("#3a3f4a", "#1e2128", dark))
    ctx.fill()
    for y in range(0, 1240, 120):  # concrete block lines
        ctx.rectangle(0, y, W, 3)
        ctx.set_source_rgba(0, 0, 0, 0.18)
        ctx.fill()
    # mirror strip
    rect(ctx, 40, 520, 1000, 520, hexc("#9fb4c8"), lw=8)
    for k in range(5):
        ctx.new_path()
        ctx.move_to(120 + k * 220, 540)
        ctx.line_to(260 + k * 220, 1020)
        ctx.set_source_rgba(1, 1, 1, 0.12)
        ctx.set_line_width(36)
        ctx.stroke()
    # neon sign
    gl = 0.75 + 0.25 * math.sin(t * 13) * math.sin(t * 3.1)
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_SCREEN)
    g = cairo.RadialGradient(540, 380, 20, 540, 380, 380)
    g.add_color_stop_rgba(0, 1, 0.2, 0.5, 0.45 * gl)
    g.add_color_stop_rgba(1, 1, 0.2, 0.5, 0)
    ctx.rectangle(0, 0, W, 800)
    ctx.set_source(g)
    ctx.fill()
    ctx.restore()
    text(ctx, "NO PAIN", 540, 330, 120, "#ff4b8a", stroke=10, font=HUD_FONT, stroke_col=(1, 0.8, 0.9))
    text(ctx, "NO GAIN", 540, 450, 120, "#ff4b8a", stroke=10, font=HUD_FONT, stroke_col=(1, 0.8, 0.9))
    # floor
    ctx.rectangle(0, 1240, W, H - 1240)
    ctx.set_source_rgba(*hexc("#22252c"))
    ctx.fill()
    for x in range(0, W, 180):
        ctx.rectangle(x, 1240, 3, H - 1240)
        ctx.set_source_rgba(1, 1, 1, 0.05)
        ctx.fill()
    # dumbbell rack along the wall
    rect(ctx, 60, 1100, 960, 30, hexc("#55555e"), lw=6)
    for k in range(9):
        x = 110 + k * 105
        for side in (-1, 1):
            ellipse(ctx, x + side * 30, 1080, 20, 34)
            fill_stroke(ctx, hexc("#2a2a30"), lw=4)
        rect(ctx, x - 30, 1074, 60, 12, hexc("#c8ccd4"), lw=3)


def plate(ctx, x, y, r, col="#2a2a30"):
    ctx.arc(x, y, r, 0, 2 * math.pi)
    fill_stroke(ctx, hexc(col), lw=6)
    ctx.arc(x, y, r * 0.25, 0, 2 * math.pi)
    fill_stroke(ctx, hexc("#c8ccd4"), lw=4)


def barbell_v(ctx, x, y1, y2, plates=False):
    """Barbell seen from above, running vertically (across a lying lifter's chest)."""
    rect(ctx, x - 14, y1, 28, y2 - y1, hexc("#d8dde6"), lw=6)
    for yy in (y1 + 70, y2 - 70):
        rect(ctx, x - 30, yy - 12, 60, 24, hexc("#9aa3b0"), lw=5)
    if plates:
        for yy in (y1 + 30, y2 - 30):
            for k in (-1, 1):
                rrect(ctx, x - 95, yy + k * 18 - 16, 190, 32, 12, hexc("#e8312f"), lw=6)


def bench_top(ctx, x1, x2, y):
    """Flat bench seen from above (a padded strip) with rack uprights at the head end."""
    rrect(ctx, x1, y - 110, x2 - x1, 220, 40, hexc("#3a3a48"), lw=8)
    for yy in (y - 330, y + 330):
        rect(ctx, x1 + 60, yy - 26, 52, 52, hexc("#55555e"), lw=6)


def gym_bros(ctx, t, n=3, dim=0.6):
    """Huge background lifters as dark silhouettes (flexing), mysterious and intimidating."""
    from .toon import silhouette
    spots = [(190, 1430, 1.0), (880, 1460, 1.05), (540, 1350, 0.85)][:n]
    for i, (x, y, s) in enumerate(spots):
        flex = 95 + 15 * math.sin(t * 2 + i)
        silhouette(ctx, x, y, s, 1.0, dict(face="smug", l_up=flex, l_lo=-125, r_up=flex, r_lo=-125, breathe=False),
                   t, rim=(0.9, 0.3, 0.5))
        ctx.rectangle(0, 0, W, H)
    ctx.new_path()


def water_fountain(ctx, x, y, s=1.0, t=0.0, on=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rect(ctx, -110, -60, 220, 360, hexc("#c8ccd4"), lw=8)
    rrect(ctx, -150, -120, 300, 90, 30, hexc("#dfe3ea"), lw=8)
    ellipse(ctx, 0, -100, 100, 22)
    fill_stroke(ctx, hexc("#8a8e96"), lw=5)
    rect(ctx, 60, -150, 24, 40, hexc("#9aa3b0"), lw=5)
    if on > 0:
        ctx.new_path()
        ctx.move_to(72, -150)
        ctx.curve_to(40, -230, -20, -220, -40, -110)
        ctx.set_source_rgba(0.5, 0.8, 1, 0.9 * on)
        ctx.set_line_width(12)
        ctx.stroke()
    ctx.arc(-60, 40, 18, 0, 2 * math.pi)
    fill_stroke(ctx, hexc("#3a7bd5"), lw=4)
    ctx.restore()


def cable_machine(ctx, x, y, s=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for side in (-1, 1):
        rect(ctx, side * 160 - 16, -620, 32, 620, hexc("#55555e"), lw=6)
    rect(ctx, -176, -640, 352, 40, hexc("#55555e"), lw=6)
    for k in range(8):
        rect(ctx, -60, -260 + k * 28, 120, 24, hexc("#2a2a30"), lw=3)
    ctx.new_path()
    ctx.move_to(0, -600)
    ctx.line_to(0, -280)
    ctx.set_source_rgb(0.1, 0.1, 0.1)
    ctx.set_line_width(5)
    ctx.stroke()
    rect(ctx, -120, -80, 240, 40, hexc("#1d1d24"), lw=5)
    ctx.restore()


def treadmill(ctx, t, x=W / 2, y=1700, s=1.0, speed=1.0, minutes=0):
    """Treadmill seen from the front: console up top, belt receding, rails."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    # belt
    ctx.new_path()
    ctx.move_to(-300, 40)
    ctx.line_to(300, 40)
    ctx.line_to(200, -260)
    ctx.line_to(-200, -260)
    ctx.close_path()
    fill_stroke(ctx, hexc("#1d1d24"), lw=8)
    for k in range(6):
        z = ((k / 6) + t * 0.8 * speed) % 1.0
        yy = -260 + 300 * z
        hw = 200 + 100 * z
        ctx.new_path()
        ctx.move_to(-hw, yy)
        ctx.line_to(hw, yy)
        ctx.set_source_rgba(1, 1, 1, 0.12)
        ctx.set_line_width(5)
        ctx.stroke()
    rect(ctx, -330, 40, 660, 60, hexc("#55555e"), lw=8)
    # rails + console
    for side in (-1, 1):
        rect(ctx, side * 250 - 14, -900, 28, 640, hexc("#9aa3b0"), lw=6)
    rrect(ctx, -290, -1000, 580, 150, 30, hexc("#2a2a30"), lw=8)
    rrect(ctx, -180, -975, 360, 100, 14, hexc("#0e2a12"), lw=5)
    text(ctx, f"{int(minutes):02d}:{int((minutes % 1) * 60):02d}", 0, -925, 70, "#3ee07a", stroke=0, font=HUD_FONT)
    ctx.restore()


def _icon_talk(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    rrect(ctx, -90, -70, 180, 120, 40, hexc("#ffffff"), lw=8)
    ctx.new_path()
    ctx.move_to(-40, 46)
    ctx.line_to(-70, 95)
    ctx.line_to(0, 46)
    fill_stroke(ctx, hexc("#ffffff"), lw=8)
    ctx.rectangle(-46, 38, 50, 14)
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill()
    text(ctx, "!?", 0, -8, 80, "#e8312f", stroke=0, font=HUD_FONT)
    ctx.restore()


ICONS.update({"talk": _icon_talk})
