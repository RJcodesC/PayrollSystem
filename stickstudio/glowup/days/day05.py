"""DAY 5 — viewers voted A: the barber. Front view only.
Cold open: half a haircut -> freeze -> rewind -> gloves, a chip in his hair -> fade, unibrow, neckbeard ->
chair spin reveal -> Day 1 vs today -> dog barks at him -> Jess noticed -> vote."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from glowup.toon import draw_dex, draw_stink, silhouette, hexc, clamp, lerp  # noqa: E402
from glowup.rooms import bedroom, bedroom_fx, grain, rays, rrect, street, W, H  # noqa: E402
from glowup.hud import (hud, caption, ab_cards, watermark, flash, text, ease, ease_out_back, vhs,  # noqa: E402
                        desaturate, hook_header, phone_msg)
from glowup.props import draw_dog  # noqa: E402
from glowup.sets2 import mirror_frame  # noqa: E402
from glowup.sets3 import (barbershop, chair_base, cape, glove_hand, clippers, tweezers_chip, razor,  # noqa: E402
                          falling_hair, sparkles, neck_foam)

DAY = 5
G = 0.27
GLOW_START, GLOW_END = 19, 27
DAYS_LEFT = 26
CX, CY = 540, 1700          # Dex in the barber chair (feet hidden under the cape)


class Day:
    slug = "glowup_day05"
    voice = "en-US-BrianNeural"
    rate = "+16%"
    pitch = "+0Hz"
    tempo = 1.0
    gap = 0.05
    lead_in = 0.0
    tail = 1.4
    music_gain = 0.22
    bpm = 128
    cap_words = 2
    cuts = {2, 3, 6, 7, 8, 9, 10, 11}

    lines = [
        dict(text="My barber found a chip in my hair.", gap=0.0),                                       # 0
        dict(text="A whole chip.", gap=0.05),                                                          # 1
        dict(text="My ex invited me to her wedding as a joke. Twenty six days left.",
             cap="My ex invited me to her wedding as a joke. 26 days left.", gap=0.25),                # 2
        dict(text="Fade on the sides.", gap=0.15),                                                     # 3
        dict(text="Unibrow? Gone.", gap=0.05),                                                         # 4
        dict(text="Neckbeard? Shaved.", gap=0.05),                                                     # 5
        dict(text="Then he spun the chair...", gap=0.1),                                               # 6
        dict(text="and I didn't recognise myself.", gap=0.1),                                          # 7
        dict(text="Day one versus today.", cap="Day 1 vs today.", gap=0.3),                            # 8
        dict(text="Even my dog barked at me.", gap=0.25),                                              # 9
        dict(text="Then Jess texted: who's the new guy?", cap="Then Jess texted: who's the new guy??",
             gap=0.25),                                                                                # 10
        dict(text="Talk to Tyler, or new clothes? Comment A or B.", gap=0.5),                          # 11
    ]

    colors = {"VOTED:": "#ffd23f", "BARBER.": "#ff9a3c", "HALFWAY...": "#ff4b4b", "BRO.": "#ff4b4b", "26": "#ffd23f",
              "WEDDING.": "#ff4b8a", "START.": "#c08aff", "STARED.": "#ff4b4b", "GLOVES.": "#5aa0ff",
              "SOMETHING": "#ff9a3c", "CHIP.": "#ff9a3c", "WHOLE": "#ff9a3c", "40": "#ffd23f", "FADE": "#3ee07a",
              "UNIBROW?": "#ff4b4b", "GONE.": "#3ee07a", "NECKBEARD?": "#ff4b4b", "SHAVED.": "#3ee07a",
              "SPUN": "#ffd23f", "RECOGNISE": "#3ee07a", "MYSELF.": "#3ee07a", "1...": "#ff4b4b",
              "TODAY.": "#3ee07a", "27": "#3ee07a", "PERCENT!": "#3ee07a", "DOG": "#ff7ab0", "BARKED": "#ff4b4b",
              "JESS": "#ff4b8a", "NOTICED.": "#ff4b8a", "A:": "#5aa0ff", "TYLER...": "#5aa0ff", "B:": "#ff9a3c",
              "CLOTHES?": "#ff9a3c", "A": "#5aa0ff", "B.": "#ff9a3c", "TYLER,": "#5aa0ff", "HAIR.": "#ff9a3c",
              "EX": "#ff4b4b", "JOKE.": "#ff4b4b", "LEFT.": "#ffd23f", "GUY??": "#ff4b8a", "VS": "#ffd23f",
              "1": "#ff4b4b", "COMMENT": "#ffd23f"}

    def _ab(self, tl):
        a, b = tl.s(11), tl.e(11)
        return a + (b - a) * 0.08, a + (b - a) * 0.35

    def sfx(self, tl):
        s, e = tl.s, tl.e
        ev = [(0.0, "stamp", 0.8), (0.05, "dun", 0.7), (s(1), "boing", 0.6), (s(1) + 0.1, "hit", 0.5),
              (s(2), "whoosh", 0.6), (s(2) + 0.3, "scratch", 0.5), (s(3), "engine", 0.35),
              (s(4) + 0.35, "zip", 0.8), (s(4) + 0.4, "ding", 0.6), (s(5), "scrape", 0.6), (s(5) + 0.45, "ding", 0.6),
              (s(7) - 0.2, "whooshbig", 0.8), (s(7), "reveal", 0.9), (s(7) + 0.1, "chaching", 0.5),
              (s(8), "whoosh", 0.7), (e(8) - 0.3, "ding", 0.9), (s(9) + 0.2, "bark", 1.0), (s(9) + 0.6, "bark", 1.0),
              (s(10), "buzz", 0.7), (s(10) + 0.6, "pop", 0.6), (s(11) - 0.1, "whooshbig", 0.7)]
        for k in range(int((e(6) - s(6)) * 10)):
            ev.append((s(6) + k / 10, "tick", 0.5))
        a_t, b_t = self._ab(tl)
        ev += [(a_t, "pop", 0.9), (b_t, "pop", 0.9), (e(11) - 0.4, "stamp", 0.8)]
        return ev

    def draw(self, ctx, t, tl):
        s, e, p = tl.s, tl.e, tl.p
        L0 = tl.line_at(t)
        L = {0: 50, 1: 6, 2: 51, 3: 8, 4: 9, 5: 10, 6: 11, 7: 12, 8: 13, 9: 15, 10: 16, 11: 18}[L0]
        sl = s
        S_MAP = {6: 1, 8: 3, 9: 4, 10: 5, 11: 6, 12: 7, 13: 8, 15: 9, 16: 10, 18: 11, 19: 11}
        s = lambda i: sl(S_MAP.get(i, i)) if i in S_MAP else sl(i)          # noqa: E731
        e_ = e
        e = lambda i: e_(S_MAP.get(i, i))                                    # noqa: E731
        p = lambda i, tt: tl.p(S_MAP.get(i, i), tt)                          # noqa: E731
        mouth = tl.mouth(t)
        glow = GLOW_START
        hud_alpha = 1.0
        cap_y = 1300
        base = dict(face="tired", mouth=mouth)
        new_look = dict(hair="fade", shave=1.0, unibrow=False)

        def cam(z, fx, fy, sh=0.0):
            fx = clamp(fx, 540 / z, W - 540 / z)
            fy = clamp(fy, 960 / z, H - 960 / z)
            ctx.translate(W / 2 + math.sin(t * 61) * sh, H / 2 + math.cos(t * 47) * sh)
            ctx.scale(z, z)
            ctx.translate(-fx, -fy)

        def badge(label, y, col, k, size=110, w=760):
            ctx.save()
            ctx.translate(W / 2, y)
            ctx.rotate(-0.06)
            ctx.scale(k, k)
            rrect(ctx, -w / 2, -85, w, 170, 22, hexc(col), lw=9)
            text(ctx, label, 0, 0, size, "#ffffff", stroke=0, font="Anton")
            ctx.restore()

        def pop_in(L_, d=0.25, off=0.05):
            return ease_out_back(clamp((t - s(L_) + off) / d))

        def chair_shot(tt, look, face, hair_on=0.0, xscale=1.0):
            barbershop(ctx, tt)
            chair_base(ctx, CX, CY, 1.0)
            ctx.save()
            ctx.translate(CX, 0)
            ctx.scale(xscale, 1)
            ctx.translate(-CX, 0)
            draw_dex(ctx, CX, CY, 1.0, G, dict(base, face=face, **look), tt)
            cape(ctx, CX, CY, 1.0, hair_on=hair_on, t=tt)
            ctx.restore()

        ctx.save()
        if L == 50:   # HOOK: the chip pulled out of his hair, frozen-funny first frame
            cam(1.3, 540, 1180, 2)
            chair_shot(t, {}, "shock")
            ctx.restore()
            ctx.save()
            ctx.translate(800, 860 - 30 * ease(clamp(t / 1.2)))
            ctx.rotate(0.12)
            tweezers_chip(ctx, 0, 0, 1.15, t, chip=True)
            ctx.restore()
            cap_y = 1300
        elif L == 51:  # context: the joke invite
            from glowup.hud import invite_card
            rays(ctx, t, c1="#3a1030", c2="#5a1a48")
            ctx.restore()
            flip = clamp((sl(2) + (e_(2) - sl(2)) * 0.45 - t) * -3)
            invite_card(ctx, t, flip=flip, scale=0.85, y=800)
            cap_y = 1300
        elif L == 0:
            cam(1.3, 540, 1180, 3)
            chair_shot(t, dict(hair="half"), "shock", hair_on=0.6)
            clippers(ctx, 860, 1060, 1.0, t, on=1.0)
            falling_hair(ctx, t, 640, 900, 0.8, spread=120)
            ctx.restore()
            mirror_frame(ctx, t)
            cap_y = 1300
        elif L in (1, 2):
            cam(1.3, 540, 1180)
            chair_shot(s(1), dict(hair="half"), "shock", hair_on=0.6)
            clippers(ctx, 860, 1060, 1.0, s(1), on=0.0)
            ctx.restore()
            mirror_frame(ctx, t)
            desaturate(ctx, 0.85)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.6, 0.0, 0.0, 0.16)
            ctx.fill()
            if L == 1:
                flash(ctx, 0.7 * (1 - (t - s(1)) / 0.12))
                badge("HALF A HAIRCUT", 600, "#e8312f", ease_out_back(clamp((t - s(1) - 0.15) / 0.25)))
            else:
                vhs(ctx, t, 1.0)
        elif L == 3:
            cam(lerp(1.0, 1.1, ease(p(3, t))), 540, 1100)
            barbershop(ctx, t)
            for x in (220, 860):  # two customers in capes staring
                chair_base(ctx, x, 1660, 0.65)
                silhouette(ctx, x, 1660, 0.65, 0.6, dict(face="tired", breathe=False), t, rim=(0.2, 0.6, 0.5))
                cape(ctx, x, 1660, 0.65, col="#3a3a44")
                for dx in (-26, 26):
                    ctx.arc(x + dx, 1660 - 0.65 * 620, 12, 0, 2 * math.pi)
                    ctx.set_source_rgb(1, 1, 1)
                    ctx.fill()
                    ctx.arc(x + dx + (8 if x < 540 else -8), 1660 - 0.65 * 620, 6, 0, 2 * math.pi)
                    ctx.set_source_rgb(0, 0, 0)
                    ctx.fill()
            draw_dex(ctx, 540, 1880, 0.8, G, dict(base, face="scared"), t)
            draw_stink(ctx, 540, 1880 - 640 * 0.8, 0.8, t, amount=0.3, flies=1)
            ctx.restore()
            cap_y = 600
        elif L in (4, 5, 6):
            z = 1.25 if L != 5 else lerp(1.25, 1.6, ease(p(5, t)))
            cam(z, 540, 1180 if L != 5 else 1120)
            chair_shot(t, {}, "sad" if L == 4 else ("scared" if L == 5 else "shock"))
            if L == 4:
                k = ease(clamp((t - s(4) - 0.7) / 0.3))
                glove_hand(ctx, 230, lerp(300, 700, k), 1.0, 0.25)
                glove_hand(ctx, 850, lerp(300, 700, k), 1.0, -0.25)
            elif L == 5:
                tweezers_chip(ctx, 700, lerp(500, 800, ease(p(5, t))), 0.8, t, chip=False)
            ctx.restore()
            if L == 6:
                k = pop_in(6)
                ctx.save()
                ctx.translate(W / 2, 640)
                ctx.scale(k, k)
                tweezers_chip(ctx, 0, 0, 1.5, t, chip=True)
                ctx.restore()
                badge("A WHOLE CHIP", 330, "#ff9a1a", k, size=100, w=640)
            cap_y = 1300 if L != 6 else 1300
        elif L == 7:
            rays(ctx, t, c1="#2a8a7a", c2="#3aa898")
            ctx.restore()
            k = pop_in(7)
            ctx.save()
            ctx.translate(W / 2, 860)
            ctx.rotate(-0.04)
            ctx.scale(k, k)
            text(ctx, "40 MINUTES", 0, -80, 140, "#ffd23f", stroke=26)
            text(ctx, "LATER...", 0, 80, 140, "#ffffff", stroke=26)
            ctx.restore()
            cap_y = 99999
        elif L in (8, 9, 10):
            if L == 8:
                cam(1.35, 560, 1150)
                chair_shot(t, dict(hair="half"), "tired", hair_on=0.8)
                clippers(ctx, 860 - 20 * math.sin(t * 6), 1020, 1.0, t, on=1.0)
                falling_hair(ctx, t, 680, 900, 1.0, spread=120)
            elif L == 9:
                done = t > s(9) + 0.45
                cam(2.4, 540, 960)
                chair_shot(t, dict(hair="fade", unibrow=not done), "tired", hair_on=0.8)
                if done:
                    sparkles(ctx, t, [(540, 1000), (500, 980), (580, 990)], 0.6)
            else:
                k = clamp((t - s(10) - 0.15) / 0.5)
                cam(1.9, 540, 1150)
                chair_shot(t, dict(hair="fade", unibrow=False, shave=1.0 if k >= 1 else 0.0), "tired",
                           hair_on=0.8)
                if k < 1:
                    neck_foam(ctx, 540, 1180, 1.0, 1.0)
                    razor(ctx, lerp(420, 660, k), 1160, 0.7, -0.6)
                else:
                    sparkles(ctx, t, [(470, 1170), (610, 1180)], 0.7)
            ctx.restore()
            cap_y = 1300
        elif L == 11:
            spin = (t - s(11)) * 9
            xs = math.cos(spin)
            cam(1.2, 540, 1200, 3)
            chair_shot(t, new_look if xs < 0 else {}, "tired", hair_on=0.8, xscale=max(0.05, abs(xs)))
            ctx.restore()
            for k in range(6):  # spin lines
                y = 700 + k * 120
                ctx.new_path()
                ctx.move_to(120, y)
                ctx.line_to(240, y)
                ctx.move_to(840, y)
                ctx.line_to(960, y)
                ctx.set_source_rgba(1, 1, 1, 0.7)
                ctx.set_line_width(10)
                ctx.stroke()
            cap_y = 1300
        elif L == 12:
            rays(ctx, t, c1="#b8860b", c2="#e8b84a")
            z = lerp(1.0, 1.25, ease(p(12, t)))
            cam(z, 540, 1150)
            chair_base(ctx, CX, CY, 1.0)
            draw_dex(ctx, CX, CY, 1.0, G, dict(base, face="smug" if mouth < 0.1 else "happy", **new_look), t)
            cape(ctx, CX, CY, 1.0, hair_on=0.8)
            sparkles(ctx, t, [(380, 860), (720, 900), (420, 1200), (680, 1150), (560, 760)], 1.0)
            ctx.restore()
            flash(ctx, 0.8 * (1 - (t - s(12)) / 0.2))
            cap_y = 1500
        elif L == 13:
            pay = s(13) + 0.6
            glow = GLOW_START + (GLOW_END - GLOW_START) * ease(clamp((t - pay) / 0.6))
            sw = W / 2 * ease(clamp((t - s(13)) / 0.6))
            for side in (0, 1):
                ctx.save()
                if side == 0:
                    ctx.rectangle(sw, 0, W - sw, H)
                else:
                    ctx.rectangle(0, 0, sw, H)
                ctx.clip()
                cam(1.4, 540, 960)
                if side == 0:
                    bedroom(ctx, t)
                    draw_dex(ctx, 540, 1560, 1.0, 0.0, dict(base, face="tired", breathe=False), t)
                    draw_stink(ctx, 540, 900, 1.0, t)
                else:
                    barbershop(ctx, t)
                    draw_dex(ctx, 540, 1560, 1.0, G, dict(base, face="smug", breathe=False, **new_look), t)
                    sparkles(ctx, t, [(380, 760), (700, 820)], 0.8)
                ctx.restore()
            ctx.restore()
            ctx.rectangle(sw - 6, 0, 12, H)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill()
            text(ctx, "DAY 5", 270, 420, 100, "#3ee07a", stroke=18)
            text(ctx, "DAY 1", 810, 420, 100, "#ff4b4b", stroke=18)
            if t > pay:
                kk = ease_out_back(clamp((t - pay) / 0.3))
                ctx.save()
                ctx.translate(270, 600)
                ctx.scale(kk, kk)
                text(ctx, "+8%", 0, 0, 130, "#3ee07a", stroke=22)
                ctx.restore()
            cap_y = 1300
        elif L == 14:
            cam(1.1, 540, 1150)
            barbershop(ctx, t)
            draw_dex(ctx, 540, 1880, 0.95, G, dict(base, face="happy" if mouth < 0.1 else "determined", r_up=150,
                                                   r_lo=-160, **new_look), t)
            sparkles(ctx, t, [(380, 950), (720, 1000)], 0.8)
            ctx.restore()
            pay = s(14) + (e(14) - s(14)) * 0.4
            glow = GLOW_START + (GLOW_END - GLOW_START) * ease(clamp((t - pay) / 0.6))
            if t > pay:
                kk = ease_out_back(clamp((t - pay) / 0.3))
                ctx.save()
                ctx.translate(800, 560)
                ctx.scale(kk, kk)
                text(ctx, "+8%", 0, 0, 160, "#3ee07a", stroke=26)
                ctx.restore()
        elif L == 15:
            glow = GLOW_END
            cam(1.15, 540, 1200)
            street(ctx, t, scroll=0)
            draw_dex(ctx, 400, 1760, 0.9, G, dict(base, face="sad" if mouth < 0.1 else "tired", **new_look), t)
            draw_dog(ctx, 800, 1780, 0.55, t, "angry")
            ctx.restore()
            cap_y = 700
        elif L == 16:
            glow = GLOW_END
            street(ctx, t, scroll=0)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.05, 0.03, 0.1, 0.7)
            ctx.fill()
            ctx.restore()
            phone_msg(ctx, t, [("who's the new guy\nin your story??", True, clamp((t - s(16) - 0.3) / 0.25)),
                               ("...wait is that DEX??", True, clamp((t - s(16) - 1.2) / 0.25))],
                      p=clamp((t - s(16) + 0.1) / 0.3), y=720)
            hud_alpha = 0.0
            cap_y = 1300
        elif L == 17:
            glow = GLOW_END
            rays(ctx, t, c1="#5a1a3a", c2="#8a2a5a")
            ctx.restore()
            k = clamp((t - s(17)) / 1.2)
            draw_dex(ctx, 540, lerp(2250, 2350, k), lerp(1.85, 2.0, k), G, dict(base, face="smug", **new_look), t)
            sparkles(ctx, t, [(260, 760), (820, 820), (300, 1300)], 1.2)
            cap_y = 600
        else:
            glow = GLOW_END
            rays(ctx, t, cy=H * 0.45)
            ctx.restore()
            k = pop_in(18, d=0.3)
            ctx.save()
            ctx.translate(W / 2, 330)
            ctx.scale(k, k)
            text(ctx, "WHAT'S", 0, -60, 110, "#ffffff", stroke=22)
            text(ctx, "TOMORROW?", 0, 60, 120, "#ffd23f", stroke=22)
            ctx.restore()
            a_t, b_t = self._ab(tl)
            ab_cards(ctx, t, clamp((t - a_t) / 0.3), clamp((t - b_t) / 0.3), a=("TALK TO", "TYLER", "talk"),
                     b=("NEW", "CLOTHES", "shirt"), y=830)
            draw_dex(ctx, 450, 1830, 0.42, G, dict(base, face="determined" if L == 18 else "smug", l_up=95,
                                                   l_lo=-125, r_up=95, r_lo=-125, **new_look), t)
            draw_dog(ctx, 680, 1830, 0.3, t, "happy")
            if False:
                kb = ease_out_back(clamp((t - self._ab(tl)[1] - 0.6) / 0.3))
                ctx.save()
                ctx.translate(W / 2, 1250)
                ctx.rotate(-0.04)
                ctx.scale(kb, kb)
                rrect(ctx, -400, -70, 800, 140, 26, hexc("#e8312f"), lw=8)
                text(ctx, "COMMENT A OR B", 0, 4, 84, "#ffffff", stroke=0, font="Anton")
                ctx.restore()
            hud_alpha = 1 - clamp((t - s(18) + 0.05) / 0.2)
            cap_y = 1410

        grain(ctx, t)
        if L0 == 0:
            hook_header(ctx, ["MY BARBER FOUND A", "CHIP IN MY HAIR"], DAY, y=440)
        hud(ctx, DAYS_LEFT, glow, alpha=hud_alpha)
        watermark(ctx)
        words, pop = tl.caption(t)
        if words and cap_y < 5000:
            caption(ctx, words, self.colors, y=cap_y, size=128, pop=pop)


EPISODE = Day()

if __name__ == "__main__":
    from glowup.film import build, Timeline, ensure_fonts
    out = os.path.join(os.path.dirname(os.path.dirname(HERE)), "output", "glowup", "day05")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        ensure_fonts()
        tl = Timeline(EPISODE)
        times = [0.0] + [tl.s(i) + (tl.e(i) - tl.s(i)) * 0.65 for i in range(len(EPISODE.lines))]
        print(build(EPISODE, out, preview=times))
    else:
        build(EPISODE, out)
