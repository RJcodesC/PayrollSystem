"""Front-view action scenes (no side views): top-down bench press with a gripped bar and gravity, head-on
push-ups from floor level, and a treadmill where Dex faces the console."""
import math

import cairo

from .toon import INK, hexc, mixc, clamp, lerp, ellipse, fill_stroke, draw_dex, draw_stink
from .rooms import rrect, rect, W, H
from .hud import text, HUD_FONT

CHEST_Y = 1345          # where the bar rests on Dex's chest in the bench shot (Dex drawn at y=1720)
GRIP = 215              # half-distance between the hands on the bar


def gym_floor_top(ctx, t):
    """Gym floor seen from above: rubber tiles, a dumbbell or two, chalk marks."""
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(*hexc("#26292f"))
    ctx.fill()
    for y in range(0, H, 180):
        for x in range(0, W, 180):
            ctx.rectangle(x + 3, y + 3, 174, 174)
            ctx.set_source_rgba(1, 1, 1, 0.03 if (x // 180 + y // 180) % 2 else 0.0)
            ctx.fill()
    for (x, y, a) in ((150, 1500, 0.4), (930, 900, -0.3)):
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(a)
        rect(ctx, -60, -10, 120, 20, hexc("#c8ccd4"), lw=4)
        for side in (-1, 1):
            rrect(ctx, side * 70 - 22, -40, 44, 80, 10, hexc("#2a2a30"), lw=5)
        ctx.restore()


def bench_from_above(ctx):
    """The bench pad (under Dex's back) and the rack uprights with J-hooks at the head end."""
    rrect(ctx, 400, 560, 280, 1050, 60, hexc("#30303a"), lw=8)
    rrect(ctx, 420, 580, 240, 1010, 50, hexc("#3c3c48"), lw=0.01)
    for side in (-1, 1):
        x = 540 + side * 330
        rrect(ctx, x - 40, 640, 80, 80, 14, hexc("#55555e"), lw=7)
        rect(ctx, x - 16 - (20 if side < 0 else -20), 700, 32, 70, hexc("#6a6a74"), lw=5)


def barbell_top(ctx, cx, cy, h, spin=0.0, shadow=True):
    """Horizontal barbell from above. h = height above the chest (0 rests on chest, 1 = arms locked out);
    higher = closer to camera = bigger, and its shadow slides away."""
    sc = 1 + 0.3 * h
    if shadow:
        ctx.save()
        ctx.translate(cx + 28 * h + 8, cy + 60 * h + 10)
        ctx.scale(1.0, 1.0)
        rrect(ctx, -400, -18, 800, 36, 18, (0, 0, 0, 0.35), lw=0.01)
        for side in (-1, 1):
            rrect(ctx, side * 345 - 30, -95, 60, 190, 14, (0, 0, 0, 0.35), lw=0.01)
        ctx.restore()
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(sc, sc)
    rect(ctx, -400, -13, 800, 26, hexc("#d8dde6"), lw=6)
    for side in (-1, 1):
        for k, (w_, h_, col) in enumerate(((40, 170, "#e8312f"), (30, 130, "#2f80ff"))):
            x = side * (330 + k * 40)
            ctx.save()
            ctx.translate(x, 0)
            ctx.scale(1, 1 + 0.03 * math.sin(spin * 3))
            rrect(ctx, -w_ / 2, -h_ / 2, w_, h_, 10, hexc(col), lw=6)
            ctx.restore()
        rect(ctx, side * 300 - 10, -22, 20, 44, hexc("#9aa3b0"), lw=4)   # collar
    # knurling marks where the hands go
    for side in (-1, 1):
        for k in range(5):
            x = side * (GRIP - 30 + k * 14)
            ctx.new_path()
            ctx.move_to(x, -10)
            ctx.line_to(x, 10)
            ctx.set_source_rgba(0, 0, 0, 0.25)
            ctx.set_line_width(3)
            ctx.stroke()
    ctx.restore()


def bench_scene(ctx, t, g, h=1.0, bar=None, grip=True, face="strain", red=0.6, mouth=0.0, kick=0.0, stink=0.0,
                spin=0.0):
    """Top-down bench press. Dex is drawn upright (head at top) = lying on his back seen from above.
    bar=(x, y, h) overrides the bar position (e.g. while the dog drags it off)."""
    gym_floor_top(ctx, t)
    bench_from_above(ctx)
    bx, by, bh = bar if bar else (540, CHEST_Y, h)
    sc = 1 + 0.3 * bh
    pose = dict(face=face, red=red, mouth=mouth, breathe=False, shadow=False,
                l_leg=max(0, math.sin(t * 13)) * kick, r_leg=max(0, -math.sin(t * 13)) * kick)
    if grip:
        pose.update(hands={-1: (bx - GRIP * sc, by), 1: (bx + GRIP * sc, by)}, arm_len=1 - 0.32 * bh)
    else:
        pose.update(l_up=40, l_lo=-30, r_up=40, r_lo=-30)
    if not grip:
        draw_dex(ctx, 540, 1720, 1.0, g, pose, t)
        barbell_top(ctx, bx, by, bh, spin)
    else:
        # bar under the hands: draw Dex, then the bar, then his hands again on top so the grip reads
        draw_dex(ctx, 540, 1720, 1.0, g, pose, t)
        barbell_top(ctx, bx, by, bh, spin)
        for side in (-1, 1):
            hx = bx + side * GRIP * sc
            ctx.new_path()
            ellipse(ctx, hx, by, 36, 40)
            from .toon import _sk
            fill_stroke(ctx, _sk(), lw=7, shade=0.2)
            for k in range(3):  # fingers wrapped over the bar
                ctx.new_path()
                ctx.move_to(hx - 22 + k * 22, by - 26)
                ctx.line_to(hx - 22 + k * 22, by + 6)
                ctx.set_source_rgba(*INK, 0.6)
                ctx.set_line_width(4)
                ctx.stroke()
    if stink > 0:
        draw_stink(ctx, 540, 1100, 1.0, t, amount=stink)


def pushup_front(ctx, t, g, down, face="strain", red=0.4, mouth=0.0):
    """Head-on push-up from floor level: back + hips recede behind the head, hands planted on the mat,
    elbows flare out as the face goes down to the floor."""
    from .sets2 import gym
    gym(ctx, t)
    # mat in perspective
    ctx.new_path()
    ctx.move_to(260, 1330)
    ctx.line_to(820, 1330)
    ctx.line_to(1080, 1900)
    ctx.line_to(0, 1900)
    ctx.close_path()
    fill_stroke(ctx, hexc("#2f80ff"), lw=8, shade=0.15)
    head_y = lerp(990, 1270, clamp(down))
    feet_y = head_y + 610
    top = mixc("#d9a23a", "#2bb3a8", clamp((g - 0.35) / 0.3))
    pants = mixc("#7d7f86", "#2f4a73", clamp((g - 0.3) / 0.4))
    # hips/butt (farther away, higher) and the back of the hoodie receding behind the head
    ellipse(ctx, 540, head_y - 150 + 40 * down, 150, 80)
    fill_stroke(ctx, pants, lw=7, shade=0.25)
    ellipse(ctx, 540, head_y - 40 + 30 * down, 230, 150)
    fill_stroke(ctx, top, lw=7, shade=0.25)
    hands = {-1: (220, 1660), 1: (860, 1660)}
    draw_dex(ctx, 540, feet_y, 1.0, g, dict(face=face, red=red, mouth=mouth, no_legs=True, no_torso=True,
                                            hands=hands, arm_len=1.75, breathe=False, shadow=False), t)
    for side in (-1, 1):  # hands flat on the mat
        hx, hy = hands[side]
        ellipse(ctx, hx, hy + 8, 52, 30)
        from .toon import _sk
        fill_stroke(ctx, _sk(), lw=7, shade=0.2)
    for i in range(3):  # sweat dripping to the mat
        yy = head_y + 120 + ((t * 500 + i * 60) % 260)
        ctx.arc(480 + i * 60, yy, 10, 0, 2 * math.pi)
        ctx.set_source_rgba(0.55, 0.8, 1.0, 0.9 * clamp(red))
        ctx.fill()


def treadmill_front(ctx, t, g, minutes=0.0, face="determined", mouth=0.0, speed=1.0):
    """Dex walks on a treadmill facing the console (the camera sits behind the console). The belt slides
    AWAY from the camera under his feet, the handrail and console are in the foreground."""
    from .sets2 import gym
    gym(ctx, t)
    # belt deck receding behind him
    ctx.new_path()
    ctx.move_to(250, 1810)
    ctx.line_to(830, 1810)
    ctx.line_to(720, 1380)
    ctx.line_to(360, 1380)
    ctx.close_path()
    fill_stroke(ctx, hexc("#1d1d24"), lw=8)
    for k in range(7):  # belt slats move away from camera (toward the back)
        z = ((k / 7) - t * 0.9 * speed) % 1.0
        yy = lerp(1810, 1380, z)
        hw = lerp(290, 180, z)
        ctx.new_path()
        ctx.move_to(540 - hw, yy)
        ctx.line_to(540 + hw, yy)
        ctx.set_source_rgba(1, 1, 1, 0.15)
        ctx.set_line_width(6)
        ctx.stroke()
    sn = math.sin(t * 7 * speed)
    draw_dex(ctx, 540, 1700, 0.95, g, dict(face=face, mouth=mouth, l_leg=max(0, sn) * 0.35,
                                           r_leg=max(0, -sn) * 0.35, l_up=20 + 22 * sn, l_lo=-50,
                                           r_up=20 - 22 * sn, r_lo=-50, bob=-abs(sn) * 10, breathe=False,
                                           red=0.3), t)
    # foreground: uprights, handrail, back of the console (screen faces Dex)
    for side in (-1, 1):
        rect(ctx, 540 + side * 330 - 16, 1440, 32, 480, hexc("#9aa3b0"), lw=7)
    rrect(ctx, 190, 1420, 700, 40, 20, hexc("#b8bec8"), lw=7)
    rrect(ctx, 360, 1450, 360, 100, 24, hexc("#2a2a32"), lw=8)
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_SCREEN)
    g_ = cairo.RadialGradient(540, 1450, 10, 540, 1400, 260)
    g_.add_color_stop_rgba(0, 0.3, 1, 0.5, 0.35)
    g_.add_color_stop_rgba(1, 0.3, 1, 0.5, 0)
    ctx.rectangle(200, 1150, 680, 400)
    ctx.set_source(g_)
    ctx.fill()
    ctx.restore()
