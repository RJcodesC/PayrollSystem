"""Overlays for the glow-up series: day counter HUD, DAY stamp, chunky captions, pop-up labels, cards."""
import math

import cairo

from .toon import INK, ellipse, fill_stroke, hexc, clamp
from .rooms import rrect, W, H

CAP_FONT = "Luckiest Guy"
SAFE_BOTTOM = 1300
HUD_FONT = "Anton"


def ease_out_back(x):
    x = clamp(x)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def text(ctx, s, x, y, size, fill="#ffffff", stroke=10, font=CAP_FONT, anchor="c", stroke_col=(0, 0, 0)):
    ctx.select_font_face(font)
    ctx.set_font_size(size)
    xb, yb, w, h, xa, ya = ctx.text_extents(s)
    if anchor == "c":
        x0 = x - (w / 2 + xb)
    elif anchor == "l":
        x0 = x - xb
    else:
        x0 = x - (w + xb)
    y0 = y - (h / 2 + yb)
    ctx.new_path()
    ctx.move_to(x0, y0)
    ctx.text_path(s)
    if stroke:
        ctx.set_source_rgb(*stroke_col)
        ctx.set_line_width(stroke)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
    ctx.set_source_rgba(*hexc(fill) if isinstance(fill, str) else fill)
    ctx.fill()
    return w


def text_w(ctx, s, size, font=CAP_FONT):
    ctx.select_font_face(font)
    ctx.set_font_size(size)
    return ctx.text_extents(s)[4]


def hud(ctx, days_left, glow, pulse=0.0, alpha=1.0):
    """Top HUD: DAYS LEFT box + GLOW-UP % box with a progress bar. glow in percent (float)."""
    if alpha <= 0:
        return
    ctx.push_group()
    y = 120
    # days left
    sc = 1 + 0.18 * pulse
    ctx.save()
    ctx.translate(165, y + 70)
    ctx.scale(sc, sc)
    rrect(ctx, -120, -70, 240, 140, 18, hexc("#15151c", 0.92), lw=0.01)
    text(ctx, "DAYS LEFT", 0, -36, 30, "#ffffff", stroke=0, font=HUD_FONT)
    text(ctx, f"{days_left}", 0, 22, 74, "#ffd23f", stroke=0, font=HUD_FONT)
    ctx.restore()
    # glow-up %
    rrect(ctx, 310, y, 450, 140, 18, hexc("#15151c", 0.92), lw=0.01)
    text(ctx, "GLOW-UP", 535, y + 34, 30, "#ffffff", stroke=0, font=HUD_FONT)
    text(ctx, f"{glow:.0f}%", 535, y + 84, 58, "#3ee07a", stroke=0, font=HUD_FONT)
    rrect(ctx, 340, y + 116, 390, 14, 7, hexc("#33333d"), lw=0.01)
    if glow > 0.2:
        rrect(ctx, 340, y + 116, max(14, 390 * glow / 100), 14, 7, hexc("#3ee07a"), lw=0.01)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def day_stamp(ctx, day, p, x=W / 2, y=380):
    """Red tilted 'DAY N' stamp that slams in (p = 0..1 over ~0.35 s)."""
    if p <= 0:
        return
    s = 2.2 - 1.2 * ease_out_back(p) if p < 1 else 1.0
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(-0.05)
    ctx.scale(s, s)
    label = f"DAY {day}"
    w = text_w(ctx, label, 110, HUD_FONT) + 80
    rrect(ctx, -w / 2 + 8, -78, w, 160, 18, hexc("#000000", 0.35), lw=0.01)
    rrect(ctx, -w / 2, -86, w, 160, 18, hexc("#e8312f"), lw=8)
    text(ctx, label, 0, -6, 110, "#ffffff", stroke=0, font=HUD_FONT)
    ctx.restore()


def caption(ctx, words, colors=None, y=1450, size=104, pop=1.0):
    """Chunky outlined caption, one line; colors maps UPPER word -> hex (else white)."""
    colors = colors or {}
    y = min(y, SAFE_BOTTOM)  # TikTok's name/description covers the bottom ~20%
    words = [w.upper() for w in words]
    gap = size * 0.28
    widths = [text_w(ctx, w, size) for w in words]
    total = sum(widths) + gap * (len(words) - 1)
    scale = min(1.0, 880 / max(total, 1))
    s = scale * (0.7 + 0.3 * ease_out_back(pop))
    ctx.save()
    ctx.translate(W / 2 - 40, y)  # nudged left of TikTok's right-hand button column
    ctx.rotate(-0.025 * (1 - min(1, pop)))
    ctx.scale(s, s)
    x = -total / 2
    for w, ww in zip(words, widths):
        key = w.strip(".,!?…'\"")
        text(ctx, w, x, 0, size, colors.get(key, "#ffffff"), stroke=size * 0.2, anchor="l")
        x += ww + gap
    ctx.restore()


def tag(ctx, label, x, y, tx, ty, p, col="#ffd23f", size=48):
    """Pop-up label at (x,y) with an arrow pointing to (tx,ty)."""
    if p <= 0:
        return
    k = ease_out_back(p)
    # arrow
    ax = x + (tx - x) * ease(p * 1.4)
    ay = y + (ty - y) * ease(p * 1.4)
    ctx.new_path()
    ctx.move_to(x, y)
    ctx.line_to(ax, ay)
    ctx.set_source_rgb(0, 0, 0)
    ctx.set_line_width(16)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    ctx.move_to(x, y)
    ctx.line_to(ax, ay)
    ctx.set_source_rgba(*hexc(col))
    ctx.set_line_width(8)
    ctx.stroke()
    ang = math.atan2(ay - y, ax - x)
    ctx.new_path()
    ctx.move_to(ax + math.cos(ang) * 14, ay + math.sin(ang) * 14)
    ctx.line_to(ax + math.cos(ang + 2.5) * 30, ay + math.sin(ang + 2.5) * 30)
    ctx.line_to(ax + math.cos(ang - 2.5) * 30, ay + math.sin(ang - 2.5) * 30)
    ctx.close_path()
    fill_stroke(ctx, hexc(col), lw=5, ink=(0, 0, 0))
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    lines = label.split("\n")
    w = max(text_w(ctx, l, size, HUD_FONT) for l in lines) + 50
    h = size * 1.15 * len(lines) + 30
    rrect(ctx, -w / 2, -h / 2, w, h, 14, hexc("#15151c"), lw=6)
    ctx.save()
    for i, l in enumerate(lines):
        text(ctx, l, 0, -h / 2 + 15 + size * 0.6 + i * size * 1.15, size, col, stroke=0, font=HUD_FONT)
    ctx.restore()
    ctx.restore()


def invite_card(ctx, t, flip=0.0, scale=1.0, x=W / 2, y=820):
    """Big wedding invitation. flip 0 = front, 1 = back with the handwritten note."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(-0.04 + 0.02 * math.sin(t * 1.5))
    sx = abs(math.cos(flip * math.pi))
    ctx.scale(scale * max(sx, 0.02), scale)
    back = flip > 0.5
    rrect(ctx, -330, -440, 660, 880, 20, hexc("#fbf3e4"), lw=9)
    rrect(ctx, -296, -406, 592, 812, 12, hexc("#fbf3e4"), lw=4)
    if not back:
        ctx.save()
        ctx.translate(0, -230)
        ctx.new_path()
        ctx.move_to(0, -10)
        ctx.curve_to(-70, -80, -100, 10, 0, 70)
        ctx.curve_to(100, 10, 70, -80, 0, -10)
        fill_stroke(ctx, hexc("#e4566a"), lw=6)
        ctx.restore()
        text(ctx, "YOU'RE INVITED", 0, -60, 64, "#b8862e", stroke=0, font=HUD_FONT)
        text(ctx, "to the wedding of", 0, 20, 40, "#6a5a4a", stroke=0, font="Inter")
        text(ctx, "JESS & TYLER", 0, 110, 84, "#2b1d16", stroke=0, font=HUD_FONT)
        text(ctx, "in 30 days", 0, 210, 46, "#e4566a", stroke=0, font=HUD_FONT)
        text(ctx, "plus one welcome", 0, 290, 34, "#6a5a4a", stroke=0, font="Inter")
    else:
        # handwritten note (marker style)
        ctx.save()
        ctx.rotate(0.05)
        rrect(ctx, -250, -260, 500, 500, 8, hexc("#ffe873"), lw=6)
        for i, l in enumerate(["bring a +1...", "if anyone will", "go with you", "lol"]):
            text(ctx, l, 0, -170 + i * 110, 74, "#1d3fbf", stroke=0, font="Bangers")
        ctx.restore()
    ctx.restore()


def phone_msg(ctx, t, msgs, p=1.0, x=W / 2, y=860, name="Jess", avatar="#e4566a"):
    """Phone close-up with chat bubbles. msgs = [(text, from_her, appear_p)]"""
    k = ease_out_back(p)
    ctx.save()
    ctx.translate(x, y + (1 - k) * 600)
    rrect(ctx, -330, -560, 660, 1120, 70, hexc("#1d1d24"), lw=9)
    rrect(ctx, -300, -500, 600, 1000, 30, hexc("#f2f2f7"), lw=0.01)
    rrect(ctx, -300, -500, 600, 130, 30, hexc("#ffffff"), lw=0.01)
    ctx.arc(-220, -435, 36, 0, 2 * math.pi)
    fill_stroke(ctx, hexc(avatar), lw=4)
    text(ctx, name[0], -220, -433, 40, "#ffffff", stroke=0, font=HUD_FONT)
    text(ctx, name, -160, -435, 44, "#15151c", stroke=0, font=HUD_FONT, anchor="l")
    yy = -300
    for s, hers, ap in msgs:
        if ap <= 0:
            continue
        kk = ease_out_back(ap)
        lines = s.split("\n")
        w = max(text_w(ctx, l, 44, "Inter") for l in lines) + 60
        h = 62 * len(lines) + 30
        bx = -270 if hers else 270 - w
        ctx.save()
        ctx.translate(bx + (0 if hers else w), yy)
        ctx.scale(kk, kk)
        ctx.translate(-(0 if hers else w), 0)
        rrect(ctx, 0, 0, w, h, 34, hexc("#e5e5ea" if hers else "#2f80ff"), lw=0.01)
        for i, l in enumerate(lines):
            text(ctx, l, 30, 46 + i * 62, 44, "#15151c" if hers else "#ffffff", stroke=0, font="Inter", anchor="l")
        ctx.restore()
        yy += h + 40
    ctx.restore()


def comment_card(ctx, t, p, text_s="???", y=760):
    """Top-comment bubble for the end card."""
    if p <= 0:
        return
    k = ease_out_back(p)
    ctx.save()
    ctx.translate(W / 2, y)
    ctx.scale(k, k)
    ctx.rotate(0.015 * math.sin(t * 2))
    rrect(ctx, -440, -210, 880, 380, 40, hexc("#ffffff"), lw=9)
    ctx.new_path()
    ctx.move_to(-300, 165)
    ctx.line_to(-370, 290)
    ctx.line_to(-200, 165)
    fill_stroke(ctx, hexc("#ffffff"), lw=9)
    ctx.rectangle(-296, 150, 110, 24)
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill()
    ctx.arc(-340, -120, 50, 0, 2 * math.pi)
    fill_stroke(ctx, hexc("#5aa0ff"), lw=5)
    ctx.arc(-340, -136, 18, 0, 2 * math.pi)
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill()
    ellipse(ctx, -340, -92, 30, 18)
    ctx.fill()
    rrect(ctx, -260, -150, 300, 30, 15, hexc("#c8c8d0"), lw=0.01)
    rrect(ctx, -260, -105, 200, 24, 12, hexc("#e0e0e6"), lw=0.01)
    wob = 1 + 0.06 * math.sin(t * 8)
    ctx.save()
    ctx.translate(0, 50)
    ctx.scale(wob, wob)
    text(ctx, text_s, 0, 0, 150, "#ffd23f", stroke=24, font=CAP_FONT)
    ctx.restore()
    ctx.restore()


def flash(ctx, a, col=(1, 1, 1)):
    if a <= 0:
        return
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(*col, clamp(a))
    ctx.fill()


def binbag(ctx, x, y, fullness):
    s = 0.6 + 0.6 * fullness
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-90, 0)
    ctx.curve_to(-120, -120, -60, -170, -20, -180)
    ctx.line_to(-30, -210)
    ctx.line_to(30, -210)
    ctx.line_to(20, -180)
    ctx.curve_to(60, -170, 120, -120, 90, 0)
    ctx.close_path()
    fill_stroke(ctx, hexc("#26262e"))
    ctx.new_path()
    ctx.move_to(-50, -130)
    ctx.curve_to(-40, -90, -50, -50, -40, -20)
    ctx.set_source_rgba(1, 1, 1, 0.2)
    ctx.set_line_width(8)
    ctx.stroke()
    ctx.restore()


def _icon_ice(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    for k in range(3):  # snowflake
        ctx.save()
        ctx.rotate(k * math.pi / 3)
        ctx.new_path()
        ctx.move_to(0, -70)
        ctx.line_to(0, 70)
        for yy in (-45, 45):
            sgn = 1 if yy > 0 else -1
            ctx.move_to(0, yy)
            ctx.line_to(-18, yy + 18 * sgn)
            ctx.move_to(0, yy)
            ctx.line_to(18, yy + 18 * sgn)
        ctx.set_source_rgb(0, 0, 0)
        ctx.set_line_width(18)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke_preserve()
        ctx.set_source_rgb(0.75, 0.93, 1.0)
        ctx.set_line_width(9)
        ctx.stroke()
        ctx.restore()
    ctx.restore()


def _icon_sun(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    for k in range(10):
        a = k * math.pi / 5
        ctx.new_path()
        ctx.move_to(math.cos(a) * 48, math.sin(a) * 48)
        ctx.line_to(math.cos(a) * 74, math.sin(a) * 74)
        ctx.set_source_rgb(0, 0, 0)
        ctx.set_line_width(16)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke_preserve()
        ctx.set_source_rgb(1, 0.82, 0.25)
        ctx.set_line_width(8)
        ctx.stroke()
    ctx.arc(0, 0, 40, 0, 2 * math.pi)
    fill_stroke(ctx, hexc("#ffd23f"), lw=7, ink=(0, 0, 0))
    ctx.restore()


ICONS = {"ice": _icon_ice, "sun": _icon_sun}


def ab_cards(ctx, t, pa, pb, a=("ICE COLD", "SHOWER", "ice"), b=("5 AM", "RUN", "sun"), y=900, pick=None):
    """Two big vote cards: A (blue, left) and B (orange, right). pa/pb = pop-in progress."""
    for (lab1, lab2, icon), pp, x, col, letter, tilt in ((a, pa, 285, "#2f80ff", "A", -0.05),
                                                       (b, pb, 795, "#ff7a1a", "B", 0.05)):
        if pp <= 0:
            continue
        k = ease_out_back(pp)
        wob = 1 + 0.03 * math.sin(t * 6 + x)
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(tilt + 0.02 * math.sin(t * 2.5 + x))
        ctx.scale(k * wob, k * wob)
        rrect(ctx, -225 + 10, -330 + 14, 450, 660, 36, hexc("#000000", 0.35), lw=0.01)
        rrect(ctx, -225, -330, 450, 660, 36, hexc(col), lw=10)
        rrect(ctx, -195, -150, 390, 280, 26, hexc("#ffffff", 0.18), lw=0.01)
        ctx.save()
        ctx.translate(0, -10)
        ICONS[icon](ctx, 1.25)
        ctx.restore()
        ctx.arc(0, -270, 74, 0, 2 * math.pi)
        fill_stroke(ctx, hexc("#15151c"), lw=8, ink=(1, 1, 1))
        text(ctx, letter, 0, -266, 100, "#ffffff", stroke=0, font=HUD_FONT)
        text(ctx, lab1, 0, 200, 70, "#ffffff", stroke=14, font=HUD_FONT)
        text(ctx, lab2, 0, 275, 70, "#ffd23f", stroke=14, font=HUD_FONT)
        ctx.restore()
    if pa > 0 and pb > 0:
        k = ease_out_back(min(pa, pb))
        ctx.save()
        ctx.translate(W / 2, y + 10)
        ctx.scale(k, k)
        ctx.arc(0, 0, 70, 0, 2 * math.pi)
        fill_stroke(ctx, hexc("#15151c"), lw=8, ink=(1, 1, 1))
        text(ctx, "OR", 0, 4, 64, "#ffffff", stroke=0, font=HUD_FONT)
        ctx.restore()


WATERMARK = "@30daysdexglowup"


def watermark(ctx, label=WATERMARK, y=58):
    """Outlined channel tag at the very top (reposts carry the name)."""
    ctx.save()
    ctx.select_font_face(HUD_FONT)
    ctx.set_font_size(44)
    xb, yb, w, h, xa, ya = ctx.text_extents(label)
    ctx.move_to(W / 2 - w / 2 - xb, y - h / 2 - yb)
    ctx.text_path(label)
    ctx.set_source_rgba(0, 0, 0, 0.45)
    ctx.set_line_width(6)
    ctx.stroke_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.55)
    ctx.fill()
    ctx.restore()


def vhs(ctx, t, amount=1.0, label="REWIND"):
    """VHS rewind look: scanlines, tracking bars, jitter tint and a blinking label."""
    if amount <= 0:
        return
    import random as _r
    rr = _r.Random(int(t * 30))
    for y in range(0, H, 6):
        ctx.rectangle(0, y, W, 2)
        ctx.set_source_rgba(0, 0, 0, 0.25 * amount)
        ctx.fill()
    for k in range(3):
        y = (t * 900 + k * 640) % H
        ctx.rectangle(0, y, W, 26 + rr.random() * 30)
        ctx.set_source_rgba(1, 1, 1, 0.22 * amount)
        ctx.fill()
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_SCREEN)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(0.2, 0.05, 0.35, 0.25 * amount)
    ctx.fill()
    ctx.restore()
    if int(t * 4) % 2 == 0:
        ctx.save()
        ctx.translate(120, 380)
        for i in range(2):
            ctx.new_path()
            ctx.move_to(i * 60 + 50, -40)
            ctx.line_to(i * 60, 0)
            ctx.line_to(i * 60 + 50, 40)
            ctx.close_path()
            ctx.set_source_rgba(1, 1, 1, amount)
            ctx.fill()
        text(ctx, label, 160, 0, 80, "#ffffff", stroke=10, font=HUD_FONT, anchor="l")
        ctx.restore()


def desaturate(ctx, amount=1.0):
    """Freeze-frame look: drain the colour (HSL saturation op) and tint red-ish."""
    if amount <= 0:
        return
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_HSL_SATURATION)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(0.5, 0.5, 0.5, amount)
    ctx.fill()
    ctx.restore()


def hook_header(ctx, lines, day, total=30, alpha=1.0, y=430):
    """TikTok-native hook text: white boxes with black text + a red DAY pill. Visible from frame 0 so muted
    scrollers get the story instantly."""
    if alpha <= 0:
        return
    ctx.push_group()
    size = 62
    h = size * 1.32
    yy = y - (len(lines) * h) / 2
    pill = f"DAY {day}/{total}"
    pw = text_w(ctx, pill, 54, HUD_FONT) + 50
    rrect(ctx, W / 2 - pw / 2, yy - 96, pw, 80, 16, hexc("#e8312f"), lw=0.01)
    text(ctx, pill, W / 2, yy - 56, 54, "#ffffff", stroke=0, font=HUD_FONT)
    for i, l in enumerate(lines):
        w = text_w(ctx, l, size, HUD_FONT) + 44
        rrect(ctx, W / 2 - w / 2, yy + i * h, w, h + 2, 14, hexc("#ffffff"), lw=0.01)
        text(ctx, l, W / 2, yy + i * h + h / 2 + 2, size, "#15151c", stroke=0, font=HUD_FONT)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
