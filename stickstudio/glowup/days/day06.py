"""DAY 6 — NEW FORMULA. Frame 0 = Day 1 vs today split (the transformation is the hook) -> one-line context ->
fast Day 1..5 recap montage (meter ticking) -> today's challenge (new clothes) -> visible reveal ->
Day 1 vs today payoff -> cliffhanger -> vote. Front view only."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from glowup.toon import draw_dex, draw_stink, hexc, clamp, lerp  # noqa: E402
from glowup.rooms import bedroom, bedroom_fx, grain, rays, rrect, street, W, H  # noqa: E402
from glowup.hud import (hud, caption, ab_cards, watermark, flash, text, ease, ease_out_back, hook_header,  # noqa: E402
                        phone_msg, invite_card, day_stamp)
from glowup.props import draw_dog  # noqa: E402
from glowup.sets2 import bathroom, gym  # noqa: E402
from glowup.sets3 import barbershop, sparkles, wardrobe, nugget, mall, fitting_room  # noqa: E402

DAY = 6
DAYS_LEFT = 25
GLOW_START, GLOW_END = 27, 36
FRESH = dict(hair="fade", shave=1.0, unibrow=False)
G_NOW = 0.42
OLD = dict(FRESH, outfit="hoodie")                      # today before the shopping trip
NEW = dict(FRESH, outfit="fresh")                       # after the reveal
# recap montage: (day, g, look, label, meter, scene)
RECAP = [(1, 0.0, {}, "THE START", 0, "bedroom"),
         (2, 0.03, {}, "5 AM RUN", 3, "street"),
         (3, 0.12, dict(mask=1.0), "SKINCARE", 9, "bathroom"),
         (4, 0.24, {}, "THE GYM", 14, "gym"),
         (5, 0.27, FRESH, "THE BARBER", 19, "barber")]
BEAT = 0.72


class Day:
    slug = "glowup_day06"
    voice = "en-US-BrianNeural"
    rate = "+14%"
    pitch = "+0Hz"
    tempo = 1.0
    gap = 0.05
    lead_in = 0.0
    tail = 1.2
    music_gain = 0.22
    bpm = 128
    cap_words = 2
    cuts = {1, 2, 3, 6, 7, 9, 11, 12, 13}

    lines = [
        dict(text="Day six of glowing up before my ex's wedding.",
             cap="Day 6 of glowing up before my ex's wedding.", gap=0.0),                             # 0
        dict(text="She invited me as a joke.", gap=0.1),                                               # 1
        dict(text="Here's the last five days.", cap="Here's the last 5 days.", gap=0.1),               # 2
        dict(text="Today, you voted: new clothes.", gap=len(RECAP) * BEAT + 0.15),                     # 3
        dict(text="Problem: everything I own... is this hoodie.", gap=0.1),                            # 4
        dict(text="This one had a nugget in the pocket.", gap=0.1),                                    # 5
        dict(text="So: the mall.", gap=0.2),                                                           # 6
        dict(text="Try one.", gap=0.2),                                                                # 7
        dict(text="Then the guy said: trust me.", gap=0.4),                                            # 8
        dict(text="And...", gap=0.3),                                                                  # 9
        dict(text="Glow up: thirty six percent!", cap="Glow up: 36 percent!", gap=0.5),                # 10
        dict(text="Day one versus today.", cap="Day 1 vs today.", gap=0.25),                           # 11
        dict(text="Then Tyler texted me.", gap=0.3),                                                   # 12
        dict(text="Tomorrow. A: meet Tyler... or B: ignore him and train. Comment A or B!",
             gap=1.0),                                                                                 # 13
    ]

    colors = {"6": "#ffd23f", "GLOWING": "#3ee07a", "EX'S": "#ff4b4b", "WEDDING.": "#ff4b8a", "JOKE.": "#ff4b4b",
              "5": "#ffd23f", "DAYS.": "#ffd23f", "VOTED:": "#ffd23f", "NEW": "#3ee07a", "CLOTHES.": "#3ee07a",
              "HOODIE.": "#ff9a3c", "NUGGET": "#ff9a3c", "POCKET.": "#ff9a3c", "MALL.": "#c08aff", "ONE.": "#ff4b8a",
              "TRUST": "#3ee07a", "ME.": "#3ee07a", "AND...": "#ffd23f", "36": "#3ee07a", "PERCENT!": "#3ee07a",
              "1": "#ff4b4b", "VS": "#ffd23f", "TODAY.": "#3ee07a", "TYLER": "#ff4b4b", "TEXTED": "#5aa0ff",
              "A:": "#5aa0ff", "MEET": "#5aa0ff", "TYLER...": "#5aa0ff", "B:": "#ff9a3c", "TRAIN.": "#ff9a3c",
              "COMMENT": "#ffd23f", "A": "#5aa0ff", "B!": "#ff9a3c"}

    def _recap0(self, tl):
        return tl.e(2) + 0.05

    def _ab(self, tl):
        a, b = tl.s(13), tl.e(13)
        return a + (b - a) * 0.08, a + (b - a) * 0.4

    def sfx(self, tl):
        s, e = tl.s, tl.e
        r0 = self._recap0(tl)
        ev = [(0.0, "whooshbig", 0.6), (0.05, "reveal", 0.6), (s(1), "scratch", 0.6), (s(2), "rewind", 0.6)]
        for k in range(len(RECAP)):
            ev += [(r0 + k * BEAT, "stamp", 0.7), (r0 + k * BEAT + 0.05, "swish", 0.5)]
        ev += [(s(3), "creak", 0.6), (s(4) + 0.4, "crickets", 0.5), (s(5), "boing", 0.6), (s(5) + 0.3, "gasp", 0.5),
               (s(6), "whoosh", 0.6), (s(7), "zip", 0.7), (s(7) + 0.5, "buzz", 0.8), (s(8) + 0.2, "pop", 0.6),
               (s(9) - 0.2, "riser", 0.6), (s(9) + 0.2, "zip", 0.8), (s(9) + 0.3, "reveal", 0.9),
               (s(9) + 0.35, "chaching", 0.5), (e(10) - 0.5, "ding", 0.9), (s(11), "whoosh", 0.7),
               (s(12), "buzz", 0.8), (s(12) + 0.6, "dun", 0.8), (s(13) - 0.1, "whooshbig", 0.7)]
        a_t, b_t = self._ab(tl)
        ev += [(a_t, "pop", 0.9), (b_t, "pop", 0.9), (e(13) - 0.3, "stamp", 0.8)]
        return ev

    # ---------------------------------------------------------------- picture
    def draw(self, ctx, t, tl):
        s, e, p = tl.s, tl.e, tl.p
        L = tl.line_at(t)
        mouth = tl.mouth(t)
        glow = GLOW_START
        hud_alpha = 1.0
        cap_y = 1300
        base = dict(face="tired", mouth=mouth)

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

        def scene_bg(name, tt):
            {"bedroom": lambda: bedroom(ctx, tt), "street": lambda: street(ctx, tt, scroll=tt * 300),
             "bathroom": lambda: bathroom(ctx, tt), "gym": lambda: gym(ctx, tt),
             "barber": lambda: barbershop(ctx, tt), "mall": lambda: mall(ctx, tt)}[name]()

        def split(left, right, sw, labels=("TODAY", "DAY 1")):
            """Side by side: AFTER (left half) vs BEFORE (right half), each Dex fully inside his own half."""
            for side, (g, look, scene, face) in ((1, right), (0, left)):
                ctx.save()
                if side == 0:
                    ctx.rectangle(0, 0, sw, H)
                else:
                    ctx.rectangle(sw, 0, W - sw, H)
                ctx.clip()
                scene_bg(scene, t)
                cx = 270 if side == 0 else 810
                draw_dex(ctx, cx, 1680, 0.82, g, dict(base, face=face, breathe=True, **look), t)
                if side == 1:
                    draw_stink(ctx, cx, 1680 - 640 * 0.82, 0.82, t)
                else:
                    sparkles(ctx, t, [(cx - 170, 1000), (cx + 160, 1080)], 0.7)
                ctx.restore()
            ctx.rectangle(sw - 6, 0, 12, H)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill()
            text(ctx, labels[0], 270, 850, 110, "#3ee07a", stroke=20)
            text(ctx, labels[1], 810, 850, 110, "#ff4b4b", stroke=20)

        ctx.save()
        if L == 0:          # HOOK: the transformation itself, frame 0
            ctx.restore()
            ctx.save()
            split((G_NOW, NEW, "mall", "smug"), (0.0, {}, "bedroom", "tired"), W / 2, ("DAY 6", "DAY 1"))
            cap_y = 720
        elif L == 1:
            rays(ctx, t, c1="#3a1030", c2="#5a1a48")
            ctx.restore()
            ctx.save()
            invite_card(ctx, t, flip=clamp((t - s(1) - 0.35) * 3), scale=0.85, y=820)
        elif L == 2:
            r0 = self._recap0(tl)
            if t < r0:
                rays(ctx, t, c1="#2a1a5a", c2="#3a2a7a")
                ctx.restore()
                ctx.save()
                text(ctx, "5 DAYS", W / 2, 820, 220, "#ffd23f", stroke=34)
                text(ctx, "IN 4 SECONDS", W / 2, 1010, 90, "#ffffff", stroke=18)
            else:
                k = min(len(RECAP) - 1, int((t - r0) / BEAT))
                day, g, look, label, meter, scene = RECAP[k]
                tt = t - r0 - k * BEAT
                z = 1.25 + 0.08 * tt
                cam(z, 540, 1000)
                scene_bg(scene, t)
                draw_dex(ctx, 540, 1560, 1.0, g, dict(base, face=["tired", "scared", "happy", "strain", "smug"][k],
                                                      red=0.5 if k in (1, 3) else 0.0, **look), t)
                if k == 0:
                    draw_stink(ctx, 540, 900, 1.0, t)
                ctx.restore()
                ctx.save()
                day_stamp(ctx, day, clamp(tt / 0.2), y=560)
                badge(label, 760, "#15151c", ease_out_back(clamp((tt - 0.05) / 0.2)), size=90, w=600, rot=0.04)
                glow = meter
            cap_y = 99999 if t > self._recap0(tl) else 1300
        elif L in (3, 4, 5):
            cam(1.15 if L != 5 else 1.3, 540, 1050)
            wardrobe(ctx, t)
            draw_dex(ctx, 540, 1840, 0.9, G_NOW, dict(base, face={3: "determined", 4: "sad", 5: "shock"}[L], **OLD), t)
            ctx.restore()
            ctx.save()
            if L == 4:
                badge("x12 SAME HOODIE", 560, "#d9a23a", pop_in(4, off=-0.6), size=90, w=700)
            if L == 5:
                k = pop_in(5)
                ctx.translate(W / 2, 700)
                ctx.scale(k, k)
                nugget(ctx, 0, 0, 1.6, t)
                ctx.restore()
                ctx.save()
                badge("OLD NUGGET", 420, "#e8312f", k, size=100, w=560)
        elif L == 6:
            cam(lerp(1.0, 1.12, ease(p(6, t))), 540, 1150)
            mall(ctx, t)
            draw_dex(ctx, 540, 1850, 0.9, G_NOW, dict(base, face="determined", **OLD), t)
            ctx.restore()
            ctx.save()
        elif L in (7, 8, 9):
            if L == 7:
                op = ease(clamp((t - s(7) - 0.05) / 0.3))
                look, face = dict(FRESH, outfit="neon"), "smug"
            elif L == 8:
                op = 1 - ease(clamp((t - s(8)) / 0.25))
                look, face = dict(FRESH, outfit="neon"), "sad"
            else:
                op = ease(clamp((t - s(9) - 0.15) / 0.3))
                look, face = NEW, "smug"
            cam(1.05, 540, 1050)
            fitting_room(ctx, t, op, behind=lambda: draw_dex(ctx, 540, 1600, 1.0, G_NOW,
                                                             dict(base, face=face, **look), t))
            if L == 9 and op > 0.5:
                sparkles(ctx, t, [(330, 700), (760, 760), (360, 1200), (740, 1150)], 1.0)
            ctx.restore()
            ctx.save()
            if L == 7 and t > s(7) + 0.5:
                badge("NO.", 520, "#e8312f", ease_out_back(clamp((t - s(7) - 0.5) / 0.2)), size=140, w=360)
            if L == 8:  # a thumbs-up from outside the curtain
                ctx.save()
                ctx.translate(980, 1000)
                ctx.rotate(-0.4)
                rrect(ctx, -60, -40, 120, 100, 30, hexc("#c98a60"), lw=7)
                rrect(ctx, -20, -130, 44, 110, 20, hexc("#c98a60"), lw=7)
                ctx.restore()
            if L == 9:
                flash(ctx, 0.8 * clamp(1 - abs(t - s(9) - 0.3) / 0.15))
        elif L == 10:
            rays(ctx, t, c1="#b8860b", c2="#e8b84a")
            cam(lerp(1.05, 1.2, ease(p(10, t))), 540, 1100)
            draw_dex(ctx, 540, 1700, 1.0, G_NOW, dict(base, face="smug" if mouth < 0.1 else "happy", **NEW), t)
            sparkles(ctx, t, [(330, 760), (760, 820), (380, 1250), (720, 1200)], 1.0)
            ctx.restore()
            ctx.save()
            pay = s(10) + (e(10) - s(10)) * 0.4
            glow = GLOW_START + (GLOW_END - GLOW_START) * ease(clamp((t - pay) / 0.6))
            if t > pay:
                kk = ease_out_back(clamp((t - pay) / 0.3))
                ctx.translate(810, 560)
                ctx.scale(kk, kk)
                text(ctx, "+9%", 0, 0, 160, "#3ee07a", stroke=26)
        elif L == 11:
            glow = GLOW_END
            ctx.restore()
            ctx.save()
            split((G_NOW, NEW, "mall", "smug"), (0.0, {}, "bedroom", "tired"),
                  W / 2 * ease(clamp((t - s(11)) / 0.5)) + 1, ("DAY 6", "DAY 1"))
            cap_y = 720
        elif L == 12:
            glow = GLOW_END
            mall(ctx, t)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.05, 0.03, 0.1, 0.7)
            ctx.fill()
            ctx.restore()
            ctx.save()
            phone_msg(ctx, t, [("bro...", True, clamp((t - s(12) - 0.2) / 0.2)),
                               ("we need to talk.", True, clamp((t - s(12) - 0.7) / 0.2))],
                      p=clamp((t - s(12) + 0.1) / 0.3), y=720, name="Tyler", avatar="#2f80ff")
            hud_alpha = 0.0
        else:
            glow = GLOW_END
            rays(ctx, t, cy=H * 0.45)
            ctx.restore()
            ctx.save()
            k = pop_in(13, d=0.3)
            ctx.translate(W / 2, 330)
            ctx.scale(k, k)
            text(ctx, "WHAT'S", 0, -60, 110, "#ffffff", stroke=22)
            text(ctx, "TOMORROW?", 0, 60, 120, "#ffd23f", stroke=22)
            ctx.restore()
            ctx.save()
            a_t, b_t = self._ab(tl)
            ab_cards(ctx, t, clamp((t - a_t) / 0.3), clamp((t - b_t) / 0.3), a=("MEET", "TYLER", "talk"),
                     b=("IGNORE HIM", "& TRAIN", "dumbbell"), y=830)
            draw_dex(ctx, 450, 1830, 0.42, G_NOW, dict(base, face="smug", l_up=95, l_lo=-125, r_up=95,
                                                       r_lo=-125, **NEW), t)
            draw_dog(ctx, 680, 1830, 0.3, t, "happy")
            hud_alpha = 1 - clamp((t - s(13) + 0.05) / 0.2)
            cap_y = 1410
        ctx.restore()

        grain(ctx, t)
        if L == 0:
            hook_header(ctx, ["GLOWING UP BEFORE", "MY EX'S WEDDING"], DAY, y=450)
        hud(ctx, DAYS_LEFT, glow, alpha=hud_alpha)
        watermark(ctx)
        words, pop = tl.caption(t)
        if words and cap_y < 5000:
            caption(ctx, words, self.colors, y=cap_y, size=128, pop=pop)


EPISODE = Day()

if __name__ == "__main__":
    from glowup.film import build, Timeline, ensure_fonts
    out = os.path.join(os.path.dirname(os.path.dirname(HERE)), "output", "glowup", "day06")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        ensure_fonts()
        tl = Timeline(EPISODE)
        r0 = EPISODE._recap0(tl)
        times = [0.0] + [tl.s(i) + (tl.e(i) - tl.s(i)) * 0.65 for i in range(len(EPISODE.lines))]
        times += [r0 + k * BEAT + 0.35 for k in range(len(RECAP))]
        print(build(EPISODE, out, preview=sorted(times)))
    else:
        build(EPISODE, out)
