"""Day 8 story props: phone call screen, schedule card, dance studio, speech bubbles, disco lights,
door, Jess silhouette, coffee cup, music-note icon."""
import math
import random

import cairo

from .toon import INK, hexc, mixc, clamp, lerp, ellipse, fill_stroke, draw_dex
from .rooms import rrect, rect, W, H
from .hud import text, HUD_FONT, ICONS, ease_out_back


def phone_call(ctx, t, name="Tyler", state="calling", p=1.0, x=W / 2, y=860, shake=0.0, avatar="#2f80ff"):
    """Full-screen call UI on a phone. state: calling | live."""
    k = ease_out_back(p)
    ctx.save()
    ctx.translate(x + math.sin(t * 60) * shake, y + (1 - k) * 700)
    rrect(ctx, -330, -560, 660, 1120, 70, hexc("#1d1d24"), lw=9)
    ctx.save()
    ctx.rectangle(-300, -520, 600, 1040)
    ctx.clip()
    g = cairo.LinearGradient(0, -520, 0, 520)
    g.add_color_stop_rgb(0, 0.15, 0.2, 0.35)
    g.add_color_stop_rgb(1, 0.05, 0.06, 0.12)
    ctx.rectangle(-300, -520, 600, 1040)
    ctx.set_source(g)
    ctx.fill()
    ctx.restore()
    pulse = 1 + 0.06 * math.sin(t * 8) if state == "calling" else 1
    ctx.save()
    ctx.translate(0, -260)
    ctx.scale(pulse, pulse)
    ctx.arc(0, 0, 110, 0, 2 * math.pi)
    fill_stroke(ctx, hexc(avatar), lw=6, ink=(1, 1, 1))
    text(ctx, name[0], 0, 4, 110, "#ffffff", stroke=0, font=HUD_FONT)
    ctx.restore()
    text(ctx, name, 0, -100, 70, "#ffffff", stroke=0, font=HUD_FONT)
    text(ctx, "calling..." if state == "calling" else f"0:{int((t * 3) % 60):02d}", 0, -30, 44, "#9aa3b0",
         stroke=0, font=HUD_FONT)
    if state == "live":  # voice waveform
        for i in range(24):
            hgt = 20 + 60 * abs(math.sin(t * 13 + i * 0.7)) * (1 + shake / 10)
            ctx.rectangle(-230 + i * 20, 120 - hgt / 2, 10, hgt)
            ctx.set_source_rgba(0.3, 0.9, 0.5, 0.9)
            ctx.fill()
    for bx, col in ((-150, "#e8312f"), (150, "#2bd45a")):
        ctx.arc(bx, 380, 64, 0, 2 * math.pi)
        fill_stroke(ctx, hexc(col), lw=5, ink=(1, 1, 1))
    ctx.restore()


def bubble(ctx, s, x, y, size=70, p=1.0, tail=(-1, 1), col="#ffffff", tcol="#15151c", font="Bangers"):
    """Comic speech bubble with a tail pointing toward tail direction."""
    if p <= 0:
        return
    k = ease_out_back(p)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    ctx.select_font_face(font)
    ctx.set_font_size(size)
    w = ctx.text_extents(s)[4] + 70
    h = size * 1.5
    ctx.new_path()
    ctx.move_to(tail[0] * w * 0.25, h / 2 - 4)
    ctx.line_to(tail[0] * w * 0.45, h / 2 + 60 * tail[1])
    ctx.line_to(tail[0] * w * 0.05, h / 2 - 4)
    fill_stroke(ctx, hexc(col), lw=7)
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2, hexc(col), lw=7)
    text(ctx, s, 0, 2, size, tcol, stroke=0, font=font)
    ctx.restore()


def schedule_card(ctx, t, p, x=W / 2, y=860):
    k = ease_out_back(p)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(-0.04)
    ctx.scale(k, k)
    rrect(ctx, -380, -470, 760, 940, 30, hexc("#fffdf4"), lw=9)
    rrect(ctx, -380, -470, 760, 150, 30, hexc("#e8312f"), lw=9)
    text(ctx, "BEST MAN", 0, -425, 64, "#ffffff", stroke=0, font=HUD_FONT)
    text(ctx, "BOOTCAMP", 0, -360, 64, "#ffd23f", stroke=0, font=HUD_FONT)
    rows = [("6:00 AM", "RUN WITH TYLER"), ("12:00", "PROTEIN SHAKE"), ("6:00 PM", "DANCE PRACTICE"),
            ("9:00 PM", "NO CARBS")]
    for i, (tm, what) in enumerate(rows):
        yy = -220 + i * 160
        rrect(ctx, -330, yy - 55, 660, 120, 16, hexc("#eef2f8"), lw=4)
        text(ctx, tm, -300, yy + 4, 52, "#e8312f", stroke=0, font=HUD_FONT, anchor="l")
        text(ctx, what, 300, yy + 4, 50, "#15151c", stroke=0, font=HUD_FONT, anchor="r")
    text(ctx, "- Tyler", 240, 420, 46, "#1d3fbf", stroke=0, font="Bangers")
    ctx.restore()


def dance_studio(ctx, t, disco=0.0):
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(*mixc("#d9c8f0", "#1a0f2e", disco))
    ctx.fill()
    rect(ctx, 30, 260, 1020, 880, mixc("#e8f1fa", "#2a2244", disco), lw=10)   # mirror wall
    for k in range(5):
        ctx.new_path()
        ctx.move_to(100 + k * 220, 280)
        ctx.line_to(260 + k * 220, 1120)
        ctx.set_source_rgba(1, 1, 1, 0.25 * (1 - disco))
        ctx.set_line_width(40)
        ctx.stroke()
    rect(ctx, 30, 760, 1020, 18, hexc("#c8ccd4"), lw=5)   # ballet barre
    ctx.rectangle(0, 1240, W, H - 1240)
    ctx.set_source_rgba(*mixc("#c9925a", "#3a2618", disco))
    ctx.fill()
    for x in range(0, W, 140):
        ctx.rectangle(x, 1240, 4, H - 1240)
        ctx.set_source_rgba(0, 0, 0, 0.15)
        ctx.fill()
    if disco > 0:  # disco ball + coloured beams
        ctx.arc(540, 140, 70, 0, 2 * math.pi)
        fill_stroke(ctx, hexc("#d8dde6"), lw=6)
        ctx.save()
        ctx.set_operator(cairo.OPERATOR_SCREEN)
        for i, col in enumerate(((1, 0.3, 0.6), (0.3, 0.8, 1), (1, 0.85, 0.3), (0.5, 1, 0.4))):
            a = t * 1.5 + i * 1.57
            ctx.new_path()
            ctx.move_to(540, 140)
            ctx.line_to(540 + math.cos(a) * 1400 - 120, 140 + abs(math.sin(a)) * 2000 + 600)
            ctx.line_to(540 + math.cos(a) * 1400 + 120, 140 + abs(math.sin(a)) * 2000 + 600)
            ctx.close_path()
            ctx.set_source_rgba(*col, 0.28 * disco)
            ctx.fill()
        ctx.restore()


def door(ctx, x, y, open_p=0.0):
    """Studio door at the back wall; open_p swings it open with light spilling out."""
    rect(ctx, x - 130, y - 520, 260, 520, hexc("#fff6d8"), lw=8)
    if open_p > 0:
        ctx.save()
        ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.new_path()
        ctx.move_to(x - 130, y)
        ctx.line_to(x + 130, y)
        ctx.line_to(x + 330, y + 600)
        ctx.line_to(x - 330, y + 600)
        ctx.close_path()
        ctx.set_source_rgba(1, 0.95, 0.75, 0.4 * open_p)
        ctx.fill()
        ctx.restore()
    w = 260 * (1 - open_p)
    rect(ctx, x - 130, y - 520, max(8, w), 520, hexc("#8a5a3a"), lw=8)


def jess_figure(ctx, x, y, s, t, pose=None):
    """Jess as a mysterious silhouette: slim figure, long hair + high ponytail."""
    hy = y - 640 * s
    ctx.save()
    ctx.new_path()
    ctx.move_to(x - 150 * s, hy - 40 * s)
    ctx.curve_to(x - 200 * s, hy + 200 * s, x - 170 * s, hy + 330 * s, x - 120 * s, hy + 360 * s)
    ctx.line_to(x + 120 * s, hy + 360 * s)
    ctx.curve_to(x + 170 * s, hy + 330 * s, x + 200 * s, hy + 200 * s, x + 150 * s, hy - 40 * s)
    ctx.close_path()
    ctx.set_source_rgb(0, 0, 0)
    ctx.fill()
    ellipse(ctx, x + 40 * s, hy - 200 * s, 70 * s, 60 * s)   # ponytail bun
    ctx.fill()
    draw_dex(ctx, x, y, s, 0.85, dict(dict(face="shock", breathe=False, hair="fade", outfit="fresh"), **(pose or {})),
             t)
    ctx.restore()


def coffee_cup(ctx, x, y, rot=0.0, s=1.0, spill=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(s, s)
    ctx.new_path()
    ctx.move_to(-45, -70)
    ctx.line_to(45, -70)
    ctx.line_to(35, 70)
    ctx.line_to(-35, 70)
    ctx.close_path()
    fill_stroke(ctx, hexc("#f4f0e6"), lw=6)
    rect(ctx, -50, -90, 100, 24, hexc("#3a2a20"), lw=5)
    rect(ctx, -40, -10, 80, 34, hexc("#8a5a3a"), lw=0.01)
    ctx.restore()
    if spill > 0:
        rr = random.Random(4)
        for k in range(14):
            a = rr.uniform(math.pi, 2 * math.pi)
            d = spill * rr.uniform(40, 180)
            ctx.arc(x + math.cos(a) * d, y + 60 + math.sin(a) * d * 0.4, rr.uniform(8, 18) * spill, 0, 2 * math.pi)
            ctx.set_source_rgba(0.45, 0.28, 0.15, 0.9)
            ctx.fill()


def _icon_music(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    for dx in (-40, 50):
        ellipse(ctx, dx, 50, 34, 26, -0.4)
        fill_stroke(ctx, hexc("#ffffff"), lw=7, ink=(0, 0, 0))
        rect(ctx, dx + 26, -70, 12, 120, hexc("#ffffff"), lw=5)
    ctx.new_path()
    ctx.move_to(-8, -70)
    ctx.line_to(82, -90)
    ctx.line_to(82, -60)
    ctx.line_to(-8, -40)
    ctx.close_path()
    fill_stroke(ctx, hexc("#ffffff"), lw=5, ink=(0, 0, 0))
    ctx.restore()


ICONS.update({"music": _icon_music})
