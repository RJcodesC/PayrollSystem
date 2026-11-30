"""DAY 1 — 'My ex invited me to her wedding... as a joke.'"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from glowup.toon import silhouette, draw_dex, draw_stink, prop_card, prop_phone, prop_can, hexc, clamp, lerp  # noqa: E402
from glowup.rooms import bedroom, bedroom_fx, grain, rays, FLOOR_CANS, W, H  # noqa: E402
from glowup.hud import (hud, day_stamp, caption, tag, invite_card, phone_msg, comment_card, ab_cards, watermark, flash, binbag,  # noqa: E402
                        text, ease, ease_out_back)

DAY = 1
G = 0.0            # glow amount for the rig today
GLOW_START, GLOW_END = 0, 3


class Day:
    slug = "glowup_day01"
    voice = "en-US-BrianNeural"
    rate = "+6%"
    pitch = "+0Hz"
    tempo = 1.0
    gap = 0.12
    lead_in = 0.05
    tail = 1.6
    music_gain = 0.20
    cuts = {1, 2, 3, 4, 5, 7, 9, 12, 13, 14, 15}

    lines = [
        dict(text="My ex invited me to her wedding...", gap=0.0),                      # 0
        dict(text="as a joke.", gap=0.05),                                             # 1
        dict(text="Look what she wrote on the back.", gap=0.35),                       # 2
        dict(text="Honestly? Fair.", gap=0.55),                                        # 3
        dict(text="Three years of energy drinks, three hours of sleep, and a face like a pepperoni pizza.",
             cap="3 years of energy drinks, 3 hours of sleep, and a face like a pepperoni pizza.", gap=0.2),  # 4
        dict(text="The wedding is in thirty days.", cap="The wedding is in 30 days.", gap=0.3),      # 5
        dict(text="So I'm doing a thirty day glow up... and you control it.",
             cap="So I'm doing a 30 day glow up... and YOU control it.", gap=0.15),   # 6
        dict(text="Day one. Step one: the cans.", gap=0.3),                            # 7
        dict(text="Forty seven. Under the bed alone.", cap="47. Under the bed alone.", gap=0.25),   # 8
        dict(text="Step two. Twenty push-ups.", cap="Step two. 20 push-ups.", gap=0.3),          # 9
        dict(text="One... two...", gap=0.2, rate="-10%"),                              # 10
        dict(text="and that's the floor.", gap=0.15),                                  # 11
        dict(text="Two is more than zero. Glow up: three percent.",
             cap="2 is more than 0. Glow up: 3 percent.", gap=0.6),                    # 12
        dict(text="And then she texted me.", gap=0.3),                                 # 13
        dict(text="Oh... I'm coming.", gap=1.3),                                       # 14
        dict(text="So what's tomorrow? A: an ice cold shower... or B: a five A.M. run.",
             cap="So what's tomorrow? A: ice cold shower... or B: 5 AM run.", gap=0.35),   # 15
        dict(text="Comment A or B. Most votes wins.", gap=0.15),                       # 16
    ]

    colors = {"EX": "#ff4b4b", "WEDDING": "#ffd23f", "JOKE": "#ff4b4b", "30": "#ffd23f", "YOU": "#3ee07a",
              "CANS": "#ffd23f", "47": "#ff4b4b", "20": "#ffd23f", "PUSH-UPS": "#ffd23f", "FLOOR": "#ff4b4b",
              "3": "#3ee07a", "PERCENT": "#3ee07a", "PEPPERONI": "#ff4b4b", "PIZZA": "#ff4b4b", "TOP": "#ffd23f",
              "COMMENT": "#ffd23f", "COMING": "#ffd23f", "FAIR": "#ffd23f", "BACK": "#ffd23f", "TWO": "#ffd23f",
              "ENERGY": "#3ee07a", "DRINKS": "#3ee07a", "SLEEP": "#5aa0ff", "TEXTED": "#5aa0ff", "2": "#ffd23f",
              "0": "#ff4b4b", "A": "#5aa0ff", "A:": "#5aa0ff", "B": "#ff9a3c", "B:": "#ff9a3c",
              "ICE": "#5aa0ff", "SHOWER": "#5aa0ff", "5": "#ff9a3c", "AM": "#ff9a3c", "RUN.": "#ff9a3c",
              "RUN": "#ff9a3c", "VOTES": "#3ee07a"}

    # ---------------------------------------------------------------- sound
    def sfx(self, tl):
        s = tl.s
        ev = [(0.08, "stamp", 0.9), (s(1), "scratch", 0.7), (s(1), "whoosh", 0.6), (s(2) - 0.15, "whooshbig", 0.6),
              (s(2) + (tl.e(2) - s(2)) * 0.5, "whoosh", 0.7), (s(3), "crickets", 0.5)]
        for f in (0.02, 0.36, 0.66):
            ev.append((s(4) + (tl.e(4) - s(4)) * f, "pop", 0.8))
        ev += [(s(5), "dun", 0.8), (s(6) - 0.6, "riser", 0.5), (s(6), "whooshbig", 0.7), (tl.e(6) - 0.6, "reveal", 0.6)]
        for k in range(10):
            ev.append((s(7) + 0.7 + k * 0.22, "clink", 0.5))
        ev += [(s(8), "stamp", 0.9), (s(9), "whoosh", 0.6)]
        for w in self._counts(tl):
            ev.append((w, "pop", 0.9))
        ev += [(s(11) + 0.35, "hit", 1.0), (s(11) + 0.35, "crash", 0.35), (s(12) + 1.2, "ding", 0.8),
               (tl.e(12) - 0.4, "chaching", 0.7), (s(13), "buzz", 0.7), (s(13) + 0.9, "pop", 0.6),
               (s(14) - 0.6, "pop", 0.6), (s(14) + 0.2, "whooshbig", 0.6), (s(14) + 0.3, "stamp", 0.6),
               (s(15) - 0.1, "whooshbig", 0.7)]
        a_t, b_t = self._ab(tl)
        ev += [(a_t, "pop", 0.9), (b_t, "pop", 0.9), (s(16), "stamp", 0.8), (s(16) + 0.1, "riser", 0.4)]
        return ev

    def _ab(self, tl):
        a, b = tl.s(15), tl.e(15)
        return a + (b - a) * 0.28, a + (b - a) * 0.66

    def _counts(self, tl):
        a, b = tl.s(10), tl.e(10)
        return [a + 0.05, a + (b - a) * 0.55]

    # ---------------------------------------------------------------- picture
    def draw(self, ctx, t, tl):
        s, e, p = tl.s, tl.e, tl.p
        L = tl.line_at(t)
        mouth = tl.mouth(t)
        shake = 0.0
        days_left, glow = 30, GLOW_START
        hud_alpha = 1.0

        def cam(z, fx, fy, sh=0.0):
            ctx.translate(W / 2 + math.sin(t * 61) * sh, H / 2 + math.cos(t * 47) * sh)
            ctx.scale(z, z)
            ctx.translate(-fx, -fy)

        base = dict(face="tired", mouth=mouth)
        ctx.save()

        if L <= 1:
            # HOOK: disgusting Dex holding the invite. Starts tight on face+card, pulls out; slams in on "joke".
            if L == 0:
                k = ease(p(0, t))
                z, fx, fy = lerp(1.45, 1.0, k), lerp(560, 540, k), lerp(900, 960, k)
            else:
                k = ease_out_back(clamp((t - s(1)) / 0.25))
                z, fx, fy = lerp(1.0, 1.9, k), lerp(540, 540, k), lerp(960, 930, k)
                shake = 6 * max(0, 1 - (t - s(1)) / 0.4)
            cam(z, fx, fy, shake)
            bedroom(ctx, t)
            face = "shock" if L == 1 else "tired"
            draw_dex(ctx, 540, 1560, 1.0, G, dict(base, face=face, r_up=38, r_lo=-78, hold=(1, prop_card)), t)
            draw_stink(ctx, 540, 900, 1.0, t)
            bedroom_fx(ctx, t)
            ctx.restore()
            day_stamp(ctx, DAY, clamp(0.55 + t / 0.5))
            if L == 1:
                flash(ctx, 0.6 * (1 - (t - s(1)) / 0.15))
        elif L == 2:
            k = clamp((t - s(2) + 0.2) / 0.35)
            bedroom(ctx, t)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.05, 0.03, 0.1, 0.72)
            ctx.fill()
            ctx.restore()
            flip = clamp((p(2, t) - 0.35) / 0.3)
            invite_card(ctx, t, flip=flip, scale=0.6 + 0.4 * ease_out_back(k), y=830)
        elif L == 3:
            cam(1.3, 540, 1000)
            bedroom(ctx, t)
            draw_dex(ctx, 540, 1560, 1.0, G, dict(base, face="tired", look=(0.6, 0), blink=0.0), t)
            draw_stink(ctx, 540, 900, 1.0, t)
            bedroom_fx(ctx, t)
            ctx.restore()
        elif L == 4:
            k = ease(p(4, t))
            cam(lerp(1.0, 1.08, k), 540, 980)
            bedroom(ctx, t)
            draw_dex(ctx, 540, 1560, 1.0, G, dict(base, face="sad" if p(4, t) > 0.7 else "tired"), t)
            draw_stink(ctx, 540, 900, 1.0, t)
            bedroom_fx(ctx, t)
            ctx.restore()
            pp = p(4, t)
            tag(ctx, "3 YEARS OF\nENERGY DRINKS", 300, 1280, 160, 1660, clamp((pp - 0.0) / 0.12), "#3ee07a")
            tag(ctx, "3 HRS SLEEP", 820, 560, 620, 860, clamp((pp - 0.34) / 0.12), "#5aa0ff")
            tag(ctx, "PEPPERONI\nFACE", 250, 640, 450, 900, clamp((pp - 0.64) / 0.12), "#ff4b4b")
        elif L in (5, 6):
            rays(ctx, t)
            ctx.restore()
            if L == 5:
                k = ease_out_back(clamp((t - s(5)) / 0.4))
                ctx.save()
                ctx.translate(W / 2, 560)
                ctx.scale(k, k)
                text(ctx, "30", -205, 0, 300, "#ffd23f", stroke=36)
                text(ctx, "DAYS", 195, 30, 150, "#ffffff", stroke=26)
                ctx.restore()
                kk = ease_out_back(clamp((t - s(5) - 0.5) / 0.4))
                draw_dex(ctx, 290, 1640, 0.6, G, dict(base, face="scared"), t)
                draw_stink(ctx, 290, 1640 - 640 * 0.6, 0.6, t)
                if kk > 0:
                    ctx.save()
                    ctx.translate(800, 1640)
                    ctx.scale(kk, kk)
                    silhouette(ctx, 0, 0, 0.62, 1.0, dict(face="smug", l_up=95, l_lo=-125, r_up=95, r_lo=-125,
                                                          breathe=False), t)
                    text(ctx, "?", 0, -380, 220, "#3fe0ff", stroke=30)
                    ctx.restore()
                text(ctx, "DAY 1", 290, 1760, 80, "#ff4b4b", stroke=16)
                if kk > 0:
                    text(ctx, "DAY 30", 800, 1760, 80, "#3fe0ff", stroke=16)
            else:
                k1 = ease_out_back(clamp((t - s(6)) / 0.35))
                k2 = ease_out_back(clamp((t - (s(6) + (e(6) - s(6)) * 0.62)) / 0.35))
                ctx.save()
                ctx.translate(W / 2, 560)
                ctx.scale(k1, k1)
                text(ctx, "30 DAY", 0, -90, 150, "#ffffff", stroke=26)
                text(ctx, "GLOW UP", 0, 70, 170, "#ffd23f", stroke=28)
                ctx.restore()
                if k2 > 0:
                    ctx.save()
                    ctx.translate(W / 2, 860)
                    ctx.rotate(-0.06)
                    ctx.scale(k2, k2)
                    text(ctx, "YOU CONTROL IT", 0, 0, 96, "#3ee07a", stroke=20)
                    ctx.restore()
                draw_dex(ctx, 540, 1720, 0.62, G, dict(base, face="determined", l_up=95, l_lo=-125, r_up=95,
                                                       r_lo=-125), t)
            hud_alpha = 1.0
        elif L in (7, 8):
            pp7 = clamp((t - s(7) - 0.6) / 2.2)
            n_all = len(FLOOR_CANS)
            gone = int(pp7 * n_all)
            cam(1.0 if L == 7 else lerp(1.0, 1.35, ease(clamp((t - s(8)) / 0.3))), 540, 960 if L == 7 else 980)
            bedroom(ctx, t, cans_left=n_all - gone)
            binbag(ctx, 180, 1520, pp7)
            throw = math.sin(t * 14) if 0 < pp7 < 1 else 0
            face = "shock" if L == 8 else "determined"
            draw_dex(ctx, 560, 1560, 1.0, G, dict(base, face=face, r_up=30 + 60 * max(0, throw), r_lo=-20,
                                                  l_up=10, lean=-0.05 * max(0, throw)), t)
            # cans in flight to the bag
            for j in range(max(0, gone - 3), gone):
                cx, cy, a, col = FLOOR_CANS[j]
                f = clamp((pp7 * n_all - j) / 3)
                bx, by = 180, 1400
                x = lerp(cx, bx, f)
                y = lerp(cy, by, f) - math.sin(f * math.pi) * 320
                ctx.save()
                ctx.translate(x, y)
                ctx.rotate(a + f * 8)
                ctx.scale(0.8, 0.8)
                prop_can(ctx, 0.4, col)
                ctx.restore()
            draw_stink(ctx, 560, 900, 1.0, t, amount=0.8)
            bedroom_fx(ctx, t)
            ctx.restore()
            count = int(lerp(0, 47, pp7)) if L == 7 else 47
            pop = clamp((t - s(8)) / 0.25) if L == 8 else 0
            ctx.save()
            ctx.translate(820, 420)
            sc = 1 + 0.35 * (1 - pop) * (pop > 0)
            ctx.scale(sc, sc)
            ctx.rotate(0.05)
            text(ctx, "CANS:", -70, -10, 70, "#ffffff", stroke=14)
            text(ctx, f"{count}", 120, -10, 110, "#ff4b4b" if L == 8 else "#ffd23f", stroke=18)
            ctx.restore()
        elif L in (9, 10, 11):
            counts = self._counts(tl)
            n = sum(1 for c in counts if t >= c)
            fall = clamp((t - s(11) - 0.15) / 0.3) if L == 11 else 0.0
            down = 0.0
            if L == 10:
                for c in counts:
                    down = max(down, math.sin(clamp((t - c) / 0.45) * math.pi))
            shake = 3 + 2 * n if L >= 10 else 0
            if L == 11 and t > s(11) + 0.35:
                shake = 18 * max(0, 1 - (t - s(11) - 0.35) / 0.4)
            cam(1.55, 540, 1000, shake)
            bedroom(ctx, t)
            face = "determined" if L == 9 else ("angry" if L == 10 else "shock")
            ctx.save()
            ctx.translate(0, fall * 900)
            ctx.rotate(fall * 0.15)
            # straining: red face tint via a flushed overlay on the head after the draw
            draw_dex(ctx, 540, 1560 + down * 40, 1.0, G, dict(base, face=face, squash=down * 0.4, l_up=60, l_lo=40,
                                                               r_up=60, r_lo=40), t)
            if L >= 10:
                for i in range(3):
                    yy = 860 + ((t * 300 + i * 70) % 200)
                    ctx.arc(700 + i * 25, yy, 10, 0, 2 * math.pi)
                    ctx.set_source_rgba(0.55, 0.8, 1.0, 0.9)
                    ctx.fill()
            ctx.restore()
            ctx.restore()
            ctx.save()
            ctx.translate(W / 2, 470)
            text(ctx, f"{n}/20", 0, 0, 150, "#ff4b4b" if L == 11 else "#ffffff", stroke=26)
            ctx.restore()
            if L == 11 and t > s(11) + 0.35:
                k = ease_out_back(clamp((t - s(11) - 0.35) / 0.25))
                ctx.save()
                ctx.translate(W / 2, 1000)
                ctx.rotate(-0.08)
                ctx.scale(k, k)
                text(ctx, "THUD", 0, 0, 220, "#ffd23f", stroke=34)
                ctx.restore()
        elif L == 12:
            pp = p(12, t)
            cam(1.15, 540, 1000)
            bedroom(ctx, t)
            draw_dex(ctx, 540, 1560, 1.0, G, dict(base, face="happy" if mouth < 0.1 else "tired", r_up=150, r_lo=-160,
                                                  l_up=8, l_lo=6), t)
            draw_stink(ctx, 540, 900, 1.0, t, amount=0.6)
            bedroom_fx(ctx, t)
            ctx.restore()
            glow = GLOW_START + (GLOW_END - GLOW_START) * ease(clamp((t - s(12) - 1.1) / 0.8))
            if t > s(12) + 1.1:
                k = ease_out_back(clamp((t - s(12) - 1.1) / 0.3))
                ctx.save()
                ctx.translate(780, 520)
                ctx.scale(k, k)
                text(ctx, "+3%", 0, 0, 150, "#3ee07a", stroke=24)
                ctx.restore()
        elif L == 13:
            glow = GLOW_END
            bedroom(ctx, t)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.05, 0.03, 0.1, 0.7)
            ctx.fill()
            ctx.restore()
            k = clamp((t - s(13) + 0.1) / 0.35)
            phone_msg(ctx, t, [("wait... you're\nACTUALLY coming??", True, clamp((t - s(13) - 0.5) / 0.25)),
                               ("lmaooo", True, clamp((t - s(13) - 1.3) / 0.25))], p=k)
        elif L == 14:
            glow = GLOW_END
            k = ease_out_back(clamp((t - s(14) + 0.1) / 0.3))
            cam(lerp(1.3, 1.85, k), 540, 930)
            bedroom(ctx, t)
            draw_dex(ctx, 540, 1560, 1.0, G, dict(base, face="smug" if mouth < 0.1 else "determined",
                                                  r_up=30, r_lo=-60, hold=(1, prop_phone)), t)
            ctx.restore()
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.9, 0.1, 0.1, 0.12)
            ctx.fill()
        else:
            glow = GLOW_END
            rays(ctx, t, cy=H * 0.45)
            ctx.restore()
            k = ease_out_back(clamp((t - s(15) + 0.05) / 0.3))
            ctx.save()
            ctx.translate(W / 2, 330)
            ctx.scale(k, k)
            text(ctx, "WHAT'S", 0, -60, 110, "#ffffff", stroke=22)
            text(ctx, "TOMORROW?", 0, 60, 120, "#ffd23f", stroke=22)
            ctx.restore()
            a_t, b_t = self._ab(tl)
            ab_cards(ctx, t, clamp((t - a_t) / 0.3), clamp((t - b_t) / 0.3), y=830)
            draw_dex(ctx, 540, 1830, 0.42, G, dict(base, face="determined" if L == 15 else "smug", l_up=95, l_lo=-125,
                                                   r_up=95, r_lo=-125), t)
            if L == 16:
                kb = ease_out_back(clamp((t - s(16)) / 0.3))
                ctx.save()
                ctx.translate(W / 2, 1250)
                ctx.rotate(-0.04)
                ctx.scale(kb, kb)
                from glowup.rooms import rrect
                rrect(ctx, -400, -70, 800, 140, 26, hexc("#e8312f"), lw=8)
                text(ctx, "COMMENT A OR B", 0, 4, 84, "#ffffff", stroke=0, font="Anton")
                ctx.restore()

        grain(ctx, t)
        if L >= 15:
            hud_alpha = 1 - clamp((t - s(15) + 0.05) / 0.2)
        hud(ctx, days_left, glow, alpha=hud_alpha)
        watermark(ctx)
        if L not in (5, 6):
            pass
        words, pop = tl.caption(t)
        if words and L not in (2, 13):
            caption(ctx, words, self.colors, y=1450 if L < 15 else 1410, pop=pop)
        elif words:
            caption(ctx, words, self.colors, y=1730, pop=pop)


EPISODE = Day()

if __name__ == "__main__":
    from glowup.film import build
    out = os.path.join(os.path.dirname(os.path.dirname(HERE)), "output", "glowup", "day01")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        times = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
        from glowup.film import Timeline, ensure_fonts
        ensure_fonts()
        tl = Timeline(EPISODE)
        if times is None:
            times = []
            for i in range(len(EPISODE.lines)):
                times.append(tl.s(i) + (tl.e(i) - tl.s(i)) * 0.6)
            times += [tl.s(4) + (tl.e(4) - tl.s(4)) * 0.9, tl.s(11) + 0.5, tl.total - 0.3]
        print(build(EPISODE, out, preview=times))
    else:
        build(EPISODE, out)
