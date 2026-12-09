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
    """Flat bench seen from above, long and clearly visible, with the rack uprights + J-hooks at the head end."""
    for side in (-1, 1):  # bench feet poking out
        rrect(ctx, 540 + side * 150 - 40, 600, 80, 40, 12, hexc("#4a4a52"), lw=6)
        rrect(ctx, 540 + side * 150 - 40, 1660, 80, 40, 12, hexc("#4a4a52"), lw=6)
    rrect(ctx, 420, 560, 240, 1160, 70, hexc("#1d1d24"), lw=9)
    rrect(ctx, 438, 578, 204, 1124, 60, hexc("#34343f"), lw=0.01)
    for y in range(700, 1640, 120):  # stitching
        ctx.new_path()
        ctx.move_to(450, y)
        ctx.line_to(630, y)
        ctx.set_source_rgba(1, 1, 1, 0.05)
        ctx.set_line_width(4)
        ctx.stroke()
    for side in (-1, 1):
        x = 540 + side * 360
        rrect(ctx, x - 46, 560, 92, 92, 16, hexc("#55555e"), lw=7)
        rrect(ctx, x - 22, 640, 44, 110, 10, hexc("#6a6a74"), lw=6)


def body_shadow(ctx):
    ellipse(ctx, 560, 1260, 230, 420)
    ctx.set_source_rgba(0, 0, 0, 0.35)
    ctx.fill()


def plate(ctx, x, w_, h_, col):
    rrect(ctx, x - w_ / 2, -h_ / 2, w_, h_, 12, hexc(col), lw=6)
    ctx.new_path()
    ctx.move_to(x - w_ / 2 + 8, -h_ / 2 + 14)
    ctx.line_to(x - w_ / 2 + 8, h_ / 2 - 14)
    ctx.set_source_rgba(1, 1, 1, 0.35)
    ctx.set_line_width(6)
    ctx.stroke()


def barbell_top(ctx, cx, cy, h, spin=0.0, shadow=True):
    """Horizontal barbell from above. h = height (0 on the chest, 1 = locked out above the shoulders):
    higher = closer to the camera = bigger, and the shadow slides away."""
    sc = 1 + 0.3 * h
    if shadow:
        ctx.save()
        ctx.translate(cx + 30 * h + 10, cy + 70 * h + 14)
        rrect(ctx, -420, -14, 840, 28, 14, (0, 0, 0, 0.3), lw=0.01)
        for side in (-1, 1):
            rrect(ctx, side * 350 - 40, -100, 80, 200, 16, (0, 0, 0, 0.3), lw=0.01)
        ctx.restore()
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(sc, sc)
    rrect(ctx, -420, -12, 840, 24, 12, hexc("#cfd5de"), lw=6)
    ctx.new_path()
    ctx.move_to(-410, -4)
    ctx.line_to(410, -4)
    ctx.set_source_rgba(1, 1, 1, 0.7)
    ctx.set_line_width(4)
    ctx.stroke()
    for side in (-1, 1):
        rrect(ctx, side * 300 - 12, -24, 24, 48, 8, hexc("#8a919c"), lw=5)        # collar
        plate(ctx, side * 335, 44, 190, "#e8312f")
        plate(ctx, side * 380, 34, 140, "#2f80ff")
        rrect(ctx, side * 405 - 10, -16, 20, 32, 6, hexc("#9aa3b0"), lw=4)          # sleeve end
    ctx.restore()


SH_Y = 1278            # shoulder line of Dex in the bench shot (lockout position)


def bench_scene(ctx, t, g, h=1.0, bar=None, grip=True, face="strain", red=0.6, mouth=0.0, kick=0.0, stink=0.0,
                spin=0.0):
    """Top-down bench press: bench clearly under him, knees out, feet planted wide on the floor.
    Lockout: bar over the shoulders, arms straight up at the camera (foreshortened). Bottom: bar on the chest,
    elbows flared. bar=(x, y, h) overrides (e.g. the dog dragging it off)."""
    gym_floor_top(ctx, t)
    bench_from_above(ctx)
    body_shadow(ctx)
    if bar:
        bx, by, bh = bar
    else:
        bx, by, bh = 540, lerp(CHEST_Y, SH_Y, clamp(h)), h
    sc = 1 + 0.3 * bh
    kk = kick
    pose = dict(face=face, red=red, mouth=mouth, breathe=False, shadow=False, leg_spread=190,
                l_leg=max(0, math.sin(t * 13)) * kk * 0.6, r_leg=max(0, -math.sin(t * 13)) * kk * 0.6)
    grip_x = 175
    if grip:
        pose.update(hands={-1: (bx - grip_x * sc, by), 1: (bx + grip_x * sc, by)},
                    arm_len=lerp(1.0, 0.42, clamp(bh)), elbow="down")
    else:
        pose.update(l_up=55, l_lo=-40, r_up=55, r_lo=-40)
    draw_dex(ctx, 540, 1720, 1.0, g, pose, t)
    barbell_top(ctx, bx, by, bh, spin)
    if grip:
        from .toon import _sk
        for side in (-1, 1):  # fists wrapped over the bar
            hx = bx + side * grip_x * sc
            ctx.save()
            ctx.translate(hx, by)
            ctx.scale(sc, sc)
            rrect(ctx, -36, -30, 72, 60, 24, _sk(), lw=7)
            for k in range(3):
                ctx.new_path()
                ctx.move_to(-20 + k * 20, -28)
                ctx.line_to(-20 + k * 20, -6)
                ctx.set_source_rgba(*INK, 0.55)
                ctx.set_line_width(4)
                ctx.stroke()
            ctx.restore()
    if stink > 0:
        draw_stink(ctx, 540, 1100, 1.0, t, amount=stink)


def pushup_front(ctx, t, g, down, face="strain", red=0.4, mouth=0.0, bg=True, look=None, cx=540, sc=1.0):
    """Head-on push-up, framed on head + shoulders. Hands planted under the shoulders; straight arms at the top,
    elbows bend out to the sides as the face drops toward the mat."""
    from .sets2 import gym
    from .toon import _sk
    look = look or {}
    if bg:
        gym(ctx, t)
        ctx.new_path()  # mat in perspective
        ctx.move_to(200, 1240)
        ctx.line_to(880, 1240)
        ctx.line_to(1180, 1940)
        ctx.line_to(-100, 1940)
        ctx.close_path()
        fill_stroke(ctx, hexc("#2f80ff"), lw=8, shade=0.12)
    ctx.save()
    ctx.translate(cx, 1940)
    ctx.scale(sc, sc)
    ctx.translate(-540, -1940)
    S = 1.45
    Y = lerp(1660, 1930, clamp(down))          # rig origin; head center = Y - 621*S
    sh_y = Y - 422 * S
    top = {"fresh": hexc("#22304f"), "hoodie": hexc("#d9a23a")}.get(look.get("outfit"),
                                                                mixc("#d9a23a", "#2bb3a8", clamp((g - 0.35) / 0.3)))
    # upper back / shoulder yoke behind the head (the body recedes away from camera)
    ellipse(ctx, 540, sh_y - 40, 240, 120)
    fill_stroke(ctx, top, lw=8, shade=0.25)
    hands = {-1: (540 - 175, 1640), 1: (540 + 175, 1640)}
    draw_dex(ctx, 540, Y, S, g, dict(dict(face=face, red=red, mouth=mouth, no_legs=True, no_torso=True, hands=hands,
                                          arm_len=1.36, breathe=False, shadow=False), **look), t)
    for side in (-1, 1):  # hands flat on the mat, fingers forward
        hx, hy = hands[side]
        ellipse(ctx, hx, hy + 14, 62, 34)
        fill_stroke(ctx, _sk(), lw=7, shade=0.2)
        for k in range(4):
            ctx.new_path()
            ctx.move_to(hx - 36 + k * 24, hy + 26)
            ctx.line_to(hx - 36 + k * 24, hy + 44)
            ctx.set_source_rgba(*INK, 0.5)
            ctx.set_line_width(4)
            ctx.stroke()
    # sweat drops from the face to the mat
    hy = Y - 621 * S
    for i in range(3):
        yy = hy + 200 + ((t * 520 + i * 70) % 220)
        ctx.arc(500 + i * 40, yy, 11, 0, 2 * math.pi)
        ctx.set_source_rgba(0.55, 0.8, 1.0, 0.9 * clamp(red))
        ctx.fill()
    ctx.restore()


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
