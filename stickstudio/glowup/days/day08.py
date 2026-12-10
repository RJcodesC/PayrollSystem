"""DAY 8 — vote A: Dex says YES to being the best man at his ex's wedding.
Formula: Day 1 vs today hook -> context -> silent continuous morph -> suit -> speech -> group chat chaos ->
+6% -> Jess DM cliffhanger -> vote. British documentary narrator, front view only."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from glowup.toon import draw_dex, draw_stink, hexc, clamp, lerp  # noqa: E402
from glowup.rooms import bedroom, grain, rays, rrect, W, H  # noqa: E402
from glowup.hud import (hud, caption, ab_cards, watermark, flash, text, ease, ease_out_back, hook_header,  # noqa: E402
                        invite_card, phone_msg)
from glowup.props import draw_dog  # noqa: E402
import glowup.sets2  # noqa: E402,F401  (registers the talk icon)
from glowup.sets3 import sparkles, fitting_room, paper_ball, speech_card  # noqa: E402

DAY = 8
DAYS_LEFT = 23
GLOW_START, GLOW_END = 43, 49
G_NOW = 0.56
SUIT = dict(hair="fade", shave=1.0, unibrow=False, outfit="suit")
FRESH = dict(hair="fade", shave=1.0, unibrow=False, outfit="fresh")
MORPH = 2.6


class Day:
    slug = "glowup_day08"
    voice = "en-GB-RyanNeural"
    rate = "+18%"
    pitch = "-2Hz"
    tempo = 1.0
    gap = 0.05
    lead_in = 0.0
    tail = 1.2
    music_gain = 0.2
    bpm = 128
    cap_words = 2
    cuts = {2, 3, 5, 6, 8, 9, 10}

    lines = [
        dict(text="Day eight. Twenty three days until his ex's wedding.",
             cap="Day 8. 23 days until his ex's wedding.", gap=0.0),                                  # 0
        dict(text="She invited him as a joke.", gap=0.1),                                              # 1
        dict(text="You voted: yes. Dex is now the best man... at his ex's wedding.",
             gap=MORPH + 0.25),                                                                        # 2
        dict(text="Job one: the suit.", gap=0.2),                                                      # 3
        dict(text="Dex looked... dangerous.", gap=0.1),                                                # 4
        dict(text="Job two: the speech. Forty seven drafts.", cap="Job two: the speech. 47 drafts.",
             gap=0.3),                                                                                 # 5
        dict(text="Then Tyler added him to the group chat.", gap=0.2),                                 # 6
        dict(text="Jess was in it.", gap=0.1),                                                         # 7
        dict(text="Glow up: forty nine percent.", cap="Glow up: 49 percent.", gap=0.3),                # 8
        dict(text="Now Jess wants to meet. Tomorrow. Alone.", gap=0.3),                                # 9
        dict(text="A: meet her. B: send the dog. Comment.", gap=0.8),                                  # 10
    ]

    colors = {"8.": "#ffd23f", "23": "#ffd23f", "EX'S": "#ff4b4b", "WEDDING.": "#ff4b8a", "JOKE.": "#ff4b4b",
              "VOTED:": "#ffd23f", "YES.": "#3ee07a", "BEST": "#ff4b8a", "MAN...": "#ff4b8a", "SUIT.": "#3ee07a",
              "DANGEROUS.": "#3ee07a", "SPEECH.": "#5aa0ff", "47": "#ff4b4b", "DRAFTS.": "#ff4b4b",
              "TYLER": "#ff4b4b", "GROUP": "#5aa0ff", "CHAT.": "#5aa0ff", "JESS": "#ff4b8a", "49": "#3ee07a",
              "PERCENT.": "#3ee07a", "MEET.": "#ff4b8a", "ALONE.": "#ff4b4b", "TOMORROW.": "#ffd23f",
              "A:": "#3ee07a", "HER.": "#3ee07a", "B:": "#ff9a3c", "DOG.": "#ff9a3c", "COMMENT.": "#ffd23f"}

    def _morph0(self, tl):
        return tl.e(1) + 0.15

    def _ab(self, tl):
        a, b = tl.s(10), tl.e(10)
        return a + (b - a) * 0.08, a + (b - a) * 0.42

    def sfx(self, tl):
        s, e = tl.s, tl.e
        m0 = self._morph0(tl)
        ev = [(0.0, "whooshbig", 0.6), (0.05, "reveal", 0.5), (s(1), "scratch", 0.6), (m0 - 0.05, "riser", 0.7)]
        for th in (0.55, 0.72, 0.9):
            ev += [(m0 + MORPH * th, "swish", 0.8), (m0 + MORPH * th, "pop", 0.6)]
        ev += [(m0 + MORPH, "reveal", 0.7), (s(2) + 0.4, "buzz", 0.7), (s(2) + 1.6, "stamp", 0.9),
               (s(3), "zip", 0.7), (s(4) - 0.1, "zip", 0.8), (s(4), "reveal", 0.9), (s(4) + 0.1, "chaching", 0.5),
               (s(5), "scrape", 0.5)]
        for k in range(8):
            ev.append((s(5) + 0.3 + k * 0.22, "swish", 0.35))
        ev += [(s(6), "buzz", 0.8), (s(6) + 0.6, "pop", 0.6), (s(6) + 1.1, "pop", 0.6), (s(6) + 1.6, "pop", 0.7),
               (s(7), "dun", 1.0), (s(7) + 0.05, "heartbeat", 0.8), (e(8) - 0.5, "ding", 0.9),
               (s(9), "buzz", 0.8), (s(9) + 0.5, "pop", 0.6), (s(9) + 1.2, "dun", 0.9),
               (s(10) - 0.1, "whooshbig", 0.7)]
        a_t, b_t = self._ab(tl)
        ev += [(a_t, "pop", 0.9), (b_t, "pop", 0.9), (e(10) - 0.3, "stamp", 0.8)]
        return ev

    def draw(self, ctx, t, tl):
        s, e, p = tl.s, tl.e, tl.p
        L = tl.line_at(t)
        glow = GLOW_START
        hud_alpha = 1.0
        cap_y = 1300
        base = dict(face="tired", mouth=0.0)

        def cam(z, fx, fy, sh=0.0):
            fx = clamp(fx, 540 / z, W - 540 / z)
            fy = clamp(fy, 960 / z, H - 960 / z)
            ctx.translate(W / 2 + math.sin(t * 61) * sh, H / 2 + math.cos(t * 47) * sh)
            ctx.scale(z, z)
            ctx.translate(-fx, -fy)

        def badge(label, y, col, k, size=110, w=760, rot=-0.06):
            ctx.save()
            ctx.translate(W / 2, y)
            ctx.rotate(rot)
            ctx.scale(k, k)
            rrect(ctx, -w / 2, -85, w, 170, 22, hexc(col), lw=9)
            text(ctx, label, 0, 0, size, "#ffffff", stroke=0, font="Anton")
            ctx.restore()

        def pop_in(L_, d=0.25, off=0.05):
            return ease_out_back(clamp((t - s(L_) + off) / d))

        def dim_bg():
            bedroom(ctx, t, mess=0.0, cans_left=0, day_light=0.6)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.05, 0.03, 0.1, 0.72)
            ctx.fill()

        ctx.save()
        if L == 0:   # HOOK: Day 8 (suit) vs Day 1
            for side in (1, 0):
                ctx.save()
                ctx.rectangle(0 if side == 0 else W / 2, 0, W / 2, H)
                ctx.clip()
                if side == 0:
                    fitting_room(ctx, t, 1.0)
                    draw_dex(ctx, 270, 1680, 0.82, G_NOW, dict(base, face="smug", **SUIT), t)
                    sparkles(ctx, t, [(110, 1000), (430, 1080)], 0.7)
                else:
                    bedroom(ctx, t)
                    draw_dex(ctx, 810, 1680, 0.82, 0.0, dict(base, face="tired"), t)
                    draw_stink(ctx, 810, 1680 - 640 * 0.82, 0.82, t)
                ctx.restore()
            ctx.rectangle(W / 2 - 6, 0, 12, H)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill()
            text(ctx, f"DAY {DAY}", 270, 850, 110, "#3ee07a", stroke=20)
            text(ctx, "DAY 1", 810, 850, 110, "#ff4b4b", stroke=20)
            cap_y = 720
        elif L == 1 and t < self._morph0(tl):
            rays(ctx, t, c1="#3a1030", c2="#5a1a48")
            invite_card(ctx, t, flip=clamp((t - s(1) - 0.3) * 3), scale=0.85, y=820)
        elif L == 1:   # silent continuous morph Day 1 -> Day 8
            m = ease(clamp((t - self._morph0(tl)) / MORPH))
            look = dict(hair="mop" if m < 0.55 else "fade", shave=1.0 if m >= 0.55 else 0.0, unibrow=m < 0.55,
                        outfit="hoodie" if m < 0.72 else ("fresh" if m < 0.9 else "suit"))
            rays(ctx, t, c1="#1a1440", c2="#2a2260")
            cam(1.15, 540, 1150)
            draw_dex(ctx, 540, 1720, 1.0, lerp(0, G_NOW, m), dict(base, face="tired" if m < 0.5 else "smug",
                                                                  breathe=False, **look), t)
            draw_stink(ctx, 540, 1080, 1.0, t, amount=max(0, 1 - m * 2.5), flies=3 if m < 0.3 else 0)
            ctx.restore()
            ctx.save()
            for th in (0.55, 0.72, 0.9):
                flash(ctx, 0.6 * clamp(1 - abs(m - th) / 0.04))
            text(ctx, f"DAY {1 + int(m * 7.999)}", W / 2, 560, 170, "#ffffff", stroke=30)
            glow = int(lerp(0, GLOW_START, m))
            cap_y = 99999
        elif L == 2:
            dim_bg()
            phone_msg(ctx, t, [("Tyler added Dex", True, clamp((t - s(2) - 0.3) / 0.2)),
                               ("Tyler: welcome\nBEST MAN!!", True, clamp((t - s(2) - 0.8) / 0.2))],
                      p=clamp((t - s(2) + 0.1) / 0.3), y=720, name="WEDDING SQUAD", avatar="#ff4b8a")
            badge("BEST MAN", 1080, "#ff4b8a", ease_out_back(clamp((t - s(2) - 1.6) / 0.25)), size=110, w=520)
            hud_alpha = 0.0
        elif L in (3, 4):
            op = 0.0 if L == 3 else ease(clamp((t - s(4) + 0.05) / 0.3))
            cam(1.05, 540, 1050)
            fitting_room(ctx, t, op, behind=lambda: draw_dex(ctx, 540, 1600, 1.0, G_NOW,
                                                             dict(base, face="smug", **SUIT), t))
            if L == 4 and op > 0.5:
                sparkles(ctx, t, [(330, 700), (760, 760), (360, 1200), (740, 1150)], 1.0)
            ctx.restore()
            ctx.save()
            if L == 4:
                flash(ctx, 0.7 * clamp(1 - abs(t - s(4) - 0.2) / 0.12))
        elif L == 5:
            cam(1.1, 540, 1100)
            bedroom(ctx, t, mess=0.0, cans_left=0, day_light=0.3)
            draw_dex(ctx, 540, 1700, 1.0, G_NOW, dict(base, face="angry", **FRESH, r_up=150, r_lo=-160), t)
            ctx.restore()
            ctx.save()
            tt = t - s(5)
            for k in range(8):  # crumpled drafts flying over the shoulder
                f = clamp((tt - 0.3 - k * 0.22) / 0.7)
                if 0 < f < 1:
                    paper_ball(ctx, lerp(700, -80 + (k % 3) * 60, f), 900 - math.sin(f * math.pi) * 500 + f * 600,
                               38, f * 9)
            speech_card(ctx, t, W / 2, 620, 1.0, strike=clamp((tt - 0.6) / 0.4))
        elif L in (6, 7):
            dim_bg()
            ts = s(6)
            phone_msg(ctx, t, [("Jess: wait.", True, clamp((t - ts - 0.5) / 0.2)),
                               ("Jess: WHO is the\nbest man??", True, clamp((t - ts - 1.0) / 0.2)),
                               ("Tyler: Dex :)", True, clamp((t - ts - 1.5) / 0.2))],
                      p=clamp((t - ts + 0.1) / 0.3), y=720, name="WEDDING SQUAD", avatar="#ff4b8a")
            if L == 7:
                badge("JESS IS TYPING...", 1100, "#e8312f", pop_in(7), size=90, w=700)
            hud_alpha = 0.0
        elif L == 8:
            rays(ctx, t, c1="#b8860b", c2="#e8b84a")
            cam(lerp(1.05, 1.2, ease(p(8, t))), 540, 1100)
            draw_dex(ctx, 540, 1700, 1.0, G_NOW, dict(base, face="smug", l_up=95, l_lo=-125, r_up=95, r_lo=-125,
                                                      **SUIT), t)
            sparkles(ctx, t, [(330, 760), (760, 820), (380, 1250), (720, 1200)], 1.0)
            ctx.restore()
            ctx.save()
            pay = s(8) + (e(8) - s(8)) * 0.3
            glow = GLOW_START + (GLOW_END - GLOW_START) * ease(clamp((t - pay) / 0.6))
            if t > pay:
                kk = ease_out_back(clamp((t - pay) / 0.3))
                ctx.translate(810, 560)
                ctx.scale(kk, kk)
                text(ctx, "+6%", 0, 0, 160, "#3ee07a", stroke=26)
        elif L == 9:
            glow = GLOW_END
            rays(ctx, t, c1="#5a0f1a", c2="#8a1f2a")
            phone_msg(ctx, t, [("we need to meet.", True, clamp((t - s(9) - 0.3) / 0.2)),
                               ("tomorrow. alone.", True, clamp((t - s(9) - 1.0) / 0.2))],
                      p=clamp((t - s(9) + 0.1) / 0.3), y=720, name="Jess", avatar="#e4566a")
            hud_alpha = 0.0
        else:
            glow = GLOW_END
            rays(ctx, t, cy=H * 0.45)
            k = pop_in(10, d=0.3)
            ctx.save()
            ctx.translate(W / 2, 330)
            ctx.scale(k, k)
            text(ctx, "MEET JESS?", 0, 0, 130, "#ffd23f", stroke=24)
            ctx.restore()
            a_t, b_t = self._ab(tl)
            ab_cards(ctx, t, clamp((t - a_t) / 0.3), clamp((t - b_t) / 0.3), a=("MEET", "HER", "talk"),
                     b=("SEND", "THE DOG", "dog"), y=830)
            draw_dex(ctx, 450, 1830, 0.42, G_NOW, dict(base, face="scared", l_up=95, l_lo=-125, r_up=95, r_lo=-125,
                                                       **SUIT), t)
            draw_dog(ctx, 680, 1830, 0.3, t, "happy")
            hud_alpha = 1 - clamp((t - s(10) + 0.05) / 0.2)
            cap_y = 1410
        ctx.restore()

        grain(ctx, t)
        if L == 0:
            hook_header(ctx, ["GLOWING UP BEFORE", "MY EX'S WEDDING"], DAY, y=450)
        hud(ctx, DAYS_LEFT, glow, alpha=hud_alpha)
        watermark(ctx)
        words, pop = tl.caption(t)
        if words and cap_y < 5000:
            caption(ctx, words, self.colors, y=cap_y, size=124, pop=pop)


EPISODE = Day()

if __name__ == "__main__":
    from glowup.film import build, Timeline, ensure_fonts
    out = os.path.join(os.path.dirname(os.path.dirname(HERE)), "output", "glowup", "day08")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        ensure_fonts()
        tl = Timeline(EPISODE)
        m0 = EPISODE._morph0(tl)
        times = [0.0, m0 + 0.3, m0 + MORPH * 0.8] + [tl.s(i) + (tl.e(i) - tl.s(i)) * 0.75
                                                     for i in range(2, len(EPISODE.lines))]
        print(build(EPISODE, out, preview=sorted(times)))
    else:
        build(EPISODE, out)
