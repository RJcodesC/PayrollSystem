"""DAY 4 — viewers voted B: the gym.
Cold open: pinned under the empty bar -> freeze -> rewind -> gym fails -> dog rescue -> real progress -> Tyler."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from glowup.toon import draw_dex, draw_stink, silhouette, hexc, clamp, lerp  # noqa: E402
from glowup.rooms import grain, rays, rrect, W, H  # noqa: E402
from glowup.hud import (hud, caption, ab_cards, watermark, flash, text, ease, ease_out_back, vhs,  # noqa: E402
                        desaturate, hook_header, tag)
from glowup.props import draw_dog, hearts  # noqa: E402
from glowup.side import (pose_bench, pose_gait, pose_pushup, draw_side, barbell_side, bench_side,  # noqa: E402
                         treadmill_side, Bar)
from glowup.sets2 import (gym, barbell_v, bench_top, gym_bros, water_fountain, cable_machine,  # noqa: E402
                          treadmill, big_x)

DAY = 4
G = 0.24
GLOW_START, GLOW_END = 14, 19
DAYS_LEFT = 27


class Day:
    slug = "glowup_day04"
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
    cuts = set(range(2, 22)) - {6, 8, 9, 10, 16, 19}

    lines = [
        dict(text="You voted: the gym.", gap=0.0),                                                     # 0
        dict(text="I've been stuck under this bar for four minutes.",
             cap="I've been stuck under this bar for 4 minutes.", gap=0.05),                           # 1
        dict(text="Twenty seven days till her wedding. From the start.",
             cap="27 days till her wedding. From the start.", gap=0.2),                                # 2
        dict(text="Walking in... everyone was huge.", gap=0.15),                                       # 3
        dict(text="And I don't know what anything does.", gap=0.1),                                    # 4
        dict(text="I stood at this one for ten minutes.", cap="I stood at this one for 10 minutes.",
             gap=0.15),                                                                                # 5
        dict(text="It was the water fountain.", gap=0.05),                                             # 6
        dict(text="Then: bench press. Just the bar.", gap=0.25),                                       # 7
        dict(text="The bar is twenty kilos.", cap="The bar is 20 kg.", gap=0.05),                      # 8
        dict(text="The bar won.", gap=0.05),                                                           # 9
        dict(text="Four minutes. Pinned. Squeaking.", cap="4 minutes. Pinned. Squeaking.", gap=0.1),   # 10
        dict(text="Then someone saved me.", gap=0.2),                                                  # 11
        dict(text="My dog?!", gap=0.05),                                                               # 12
        dict(text="How did he even get in here?", gap=0.9),                                            # 13
        dict(text="Plan B. Treadmill. Twenty minutes walking.", cap="Plan B: treadmill. 20 min walking.",
             gap=0.3),                                                                                 # 14
        dict(text="Then ten push-ups. On my knees.", cap="Then 10 push-ups. On my knees.", gap=0.15),  # 15
        dict(text="Day one, I did two.", cap="Day 1, I did 2.", gap=0.1),                              # 16
        dict(text="Glow up: nineteen percent!", cap="Glow up: 19 percent!", gap=0.2),                  # 17
        dict(text="Then I saw the trainer's name tag.", gap=0.3),                                      # 18
        dict(text="Tyler. Her fiancé.", cap="TYLER. Her fiancé.", gap=0.4),                            # 19
        dict(text="Tomorrow. A: the barber... or B: talk to Tyler.", gap=0.6),                         # 20
        dict(text="Comment A or B!", gap=0.1),                                                         # 21
    ]

    colors = {"VOTED:": "#ffd23f", "GYM.": "#ff9a3c", "STUCK": "#ff4b4b", "4": "#ff4b4b", "MINUTES.": "#ff4b4b",
              "27": "#ffd23f", "WEDDING.": "#ff4b8a", "START.": "#c08aff", "HUGE.": "#ff4b8a", "ANYTHING": "#5aa0ff",
              "10": "#ffd23f", "WATER": "#5aa0ff", "FOUNTAIN.": "#5aa0ff", "BENCH": "#ffd23f", "BAR.": "#ffd23f",
              "20": "#ffd23f", "KG.": "#ffd23f", "WON.": "#ff4b4b", "PINNED.": "#ff4b4b", "SQUEAKING.": "#ff4b4b",
              "SAVED": "#3ee07a", "DOG?!": "#ff7ab0", "PLAN": "#3ee07a", "B:": "#ff9a3c", "TREADMILL.": "#3ee07a",
              "MIN": "#3ee07a", "PUSH-UPS.": "#ffd23f", "KNEES.": "#ffd23f", "1,": "#ff4b4b", "2.": "#ff4b4b",
              "19": "#3ee07a", "PERCENT!": "#3ee07a", "NAME": "#ff4b4b", "TAG.": "#ff4b4b", "TYLER.": "#ff4b4b",
              "FIANCÉ.": "#ff4b8a", "A:": "#5aa0ff", "BARBER...": "#5aa0ff", "TYLER.": "#ff9a3c", "A": "#5aa0ff",
              "B!": "#ff9a3c", "TALK": "#ff9a3c"}

    # ---------------------------------------------------------------- timing
    def _ab(self, tl):
        a, b = tl.s(20), tl.e(20)
        return a + (b - a) * 0.12, a + (b - a) * 0.55

    def _counts(self, tl):
        a, b = tl.s(15), tl.e(16)
        return [a + (b - a) * k / 10 for k in range(10)]

    def sfx(self, tl):
        s, e = tl.s, tl.e
        ev = [(0.0, "heartbeat", 0.7), (0.05, "whooshbig", 0.5), (0.3, "pant", 0.7), (s(1), "scratch", 0.9),
              (s(1) + 0.02, "hit", 0.6), (s(2) - 0.05, "rewind", 0.8), (s(3), "dun", 0.7), (s(4), "crickets", 0.5),
              (s(5), "tick", 0.5), (s(5) + 0.5, "tick", 0.5), (s(6), "waves", 0.6), (s(6) + 0.2, "boing", 0.6),
              (s(7), "clink", 0.6), (s(8) + 0.2, "stamp", 0.7), (s(9) + 0.1, "hit", 1.0), (s(9) + 0.12, "crash", 0.4),
              (s(10), "heartbeat", 0.7), (s(11), "riser", 0.5), (s(12), "bark", 1.0), (s(12) + 0.3, "crash", 0.5),
              (s(12) + 0.5, "bark", 0.9), (s(13), "boing", 0.5), (s(14), "steps", 0.5),
              (e(17) - 0.6, "ding", 0.9), (e(17) - 0.3, "chaching", 0.6), (s(18), "heartbeat", 0.8),
              (s(19), "dun", 1.0), (s(19) + 0.05, "hit", 0.5), (s(20) - 0.1, "whooshbig", 0.7)]
        for c in self._counts(tl):
            ev.append((c, "pop", 0.6))
        ev.append((s(16) + 0.3, "stamp", 0.8))
        a_t, b_t = self._ab(tl)
        ev += [(a_t, "pop", 0.9), (b_t, "pop", 0.9), (s(21), "stamp", 0.8)]
        return ev

    # ---------------------------------------------------------------- picture
    def draw(self, ctx, t, tl):
        s, e, p = tl.s, tl.e, tl.p
        L = tl.line_at(t)
        mouth = tl.mouth(t)
        glow = GLOW_START
        hud_alpha = 1.0
        cap_y = 1250
        base = dict(face="tired", mouth=mouth)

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

        HX, BY, FLOOR = 780, 1300, 1700
        SHX = HX - 270 + 30
        BAR_X, BAR_TOP, BAR_CHEST = SHX + 90, BY - 96 - 70 - 220, BY - 96 - 70

        def bench_scene(tt, bar, face="strain", red=0.9, kick=0.0, struggle=0.0, grip=True, spin=0.0):
            """Side view: lying on the bench, hands gripping the bar (or flopped beside the bench)."""
            gym(ctx, tt, dark=0.2)
            bench_side(ctx, 290, 1040, BY, FLOOR)
            hands = bar if grip else (SHX + 60, BY - 20)
            J = pose_bench(HX, BY, hands, 1.0, struggle=struggle, t=tt, kick=kick)
            draw_side(ctx, J, G, face=face, mouth=max(mouth, 0.35 if face in ("strain", "scared") else 0), t=tt,
                      red=red)
            barbell_side(ctx, bar[0], bar[1], 1.0, spin=spin)

        def pinned(tt):
            jit = math.sin(tt * 47) * 4
            return (BAR_X + jit, BAR_CHEST - 10)

        ctx.save()
        if L == 0:
            cam(1.3, 590, 1260, 4)
            bench_scene(t, pinned(t), face="scared", kick=1.0, struggle=1.0)
            ctx.restore()
            if int(t * 3) % 2 == 0:
                text(ctx, "help...", 260, 900, 70, "#ffffff", stroke=12, font="Bangers")
            cap_y = 760
        elif L in (1, 2):
            cam(1.3, 590, 1260)
            bench_scene(s(1), pinned(s(1)), face="scared", kick=1.0, struggle=1.0)
            ctx.restore()
            desaturate(ctx, 0.85)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.6, 0.0, 0.0, 0.16)
            ctx.fill()
            if L == 1:
                flash(ctx, 0.7 * (1 - (t - s(1)) / 0.12))
                badge("PINNED: 4 MIN", 620, "#e8312f", ease_out_back(clamp((t - s(1) - 0.15) / 0.25)))
            else:
                vhs(ctx, t, 1.0)
        elif L == 3:
            cam(lerp(1.0, 1.12, ease(p(3, t))), 540, 1200)
            gym(ctx, t)
            gym_bros(ctx, t, 3)
            draw_dex(ctx, 540, 1880, 0.72, G, dict(base, face="scared", look=(0, -0.8)), t)
            ctx.restore()
            cap_y = 600
        elif L in (4, 5, 6):
            z = 1.0 if L == 4 else 1.35
            cam(z, 640 if L != 4 else 540, 1250)
            gym(ctx, t)
            cable_machine(ctx, 260, 1620, 0.9)
            on = 1.0 if L == 6 else 0.0
            water_fountain(ctx, 800, 1520, 1.0, t, on=on)
            if L == 4:
                draw_dex(ctx, 540, 1880, 0.72, G, dict(base, face="tired", look=(-0.6, -0.4)), t)
            else:
                drench = clamp((t - s(6)) / 0.3) if L == 6 else 0
                draw_dex(ctx, 560, 1860, 0.78, G, dict(base, face="shock" if L == 6 else "tired", look=(0.8, 0),
                                                       r_up=20 if L == 5 else 80, r_lo=-20), t)
                if L == 6:  # squirted in the face
                    for k in range(10):
                        yy = 1300 + ((t * 600 + k * 40) % 200)
                        ctx.arc(560 + math.sin(k) * 60, yy, 12, 0, 2 * math.pi)
                        ctx.set_source_rgba(0.5, 0.8, 1, 0.9 * drench)
                        ctx.fill()
            ctx.restore()
            if L == 4:
                tag(ctx, "?", 260, 600, 260, 900, clamp((t - s(4)) / 0.2), "#ffd23f", size=90)
                tag(ctx, "?", 800, 640, 800, 1000, clamp((t - s(4) - 0.3) / 0.2), "#ffd23f", size=90)
                cap_y = 1250
            elif L == 5:
                badge("10:00", 520, "#2f80ff", pop_in(5), size=110, w=360)
                cap_y = 1250
            else:
                badge("WATER FOUNTAIN", 520, "#2f80ff", pop_in(6), size=100, w=760)
                cap_y = 1250
        elif L in (7, 8, 9, 10, 11):
            z = 1.15 if L in (7, 8) else (1.3 if L != 11 else lerp(1.3, 1.6, ease(p(11, t))))
            sh = 0
            if L == 7:     # unrack: bar lifts off the hooks to arms' length
                k = ease(clamp((t - s(7)) / 0.7))
                bar = (lerp(SHX - 30, BAR_X, k), lerp(BAR_TOP + 40, BAR_TOP, k))
                face, red, kick = "determined", 0.2, 0.0
            elif L == 8:   # trembling at the top
                k = clamp((t - s(8)) / max(1e-6, e(8) - s(8)))
                bar = (BAR_X + math.sin(t * 40) * 6 * k, BAR_TOP + 20 * k + math.sin(t * 33) * 5 * k)
                face, red, kick = "strain", 0.4 + 0.4 * k, 0.0
            elif L == 9:   # gravity takes over, bounce on the chest
                y = Bar.drop(BAR_TOP + 20, BAR_CHEST - 10, t - s(9) - 0.08)
                bar = (BAR_X, y)
                hit = s(9) + 0.08 + math.sqrt(2 * (BAR_CHEST - 30 - BAR_TOP) / Bar.G)
                sh = 18 * max(0, 1 - (t - hit) / 0.35) if t > hit else 0
                face, red, kick = ("shock" if t > hit else "strain"), 0.9, 0.0
            else:
                bar = pinned(t)
                face, red, kick = "scared", 0.9, (1.0 if L == 10 else 0.4)
            cam(z, 590, 1260, sh)
            bench_scene(t, bar, face=face, red=red, kick=kick, struggle=1.0 if L >= 9 else 0.0)
            ctx.restore()
            if L == 11:
                ctx.rectangle(0, 0, W, H)
                ctx.set_source_rgba(0, 0, 0, 0.5 * ease(p(11, t)))
                ctx.fill()
            if L == 8:
                tag(ctx, "20 KG", 860, 560, 600, 860, clamp((t - s(8)) / 0.2), "#ff4b4b", size=80)
            if L == 10:
                secs = 240 * ease(p(10, t))
                badge(f"{int(secs // 60)}:{int(secs % 60):02d}", 520, "#e8312f", 1.0, size=120, w=380)
            if L in (0, 10, 11) and int(t * 3) % 2 == 0:
                text(ctx, "help...", 250, 820, 70, "#ffffff", stroke=12, font="Bangers")
            cap_y = 1500 if L in (7, 8) else 1520
        elif L in (12, 13):
            if L == 12:
                tt = t - s(12)
                dog_x = lerp(1400, 1000, ease(clamp(tt / 0.2)))
                if tt < 0.2:
                    bar, grip, spin = pinned(t), True, 0.0
                else:   # the dog yanks it off: a little hop up, then it drops beside the bench and bounces
                    k = tt - 0.2
                    x = BAR_X + 70 * clamp(k / 0.15)
                    y0 = BAR_CHEST - 10 - 70 * math.sin(clamp(k / 0.15) * math.pi / 2)
                    y = y0 if k < 0.15 else Bar.drop(y0, FLOOR - 78, k - 0.15)
                    bar, grip, spin = (x, y), False, k * 6
                cam(1.0, 540, 1260, 8 * max(0, 1 - tt / 0.4))
                bench_scene(t, bar, face="shock", red=0.5, grip=grip, spin=spin)
                draw_dog(ctx, dog_x, FLOOR + 60, 0.55, t, "happy", run=1.0 if tt < 0.2 else 0.2)
                ctx.restore()
                cap_y = 700
            else:
                gym(ctx, t)
                gym_bros(ctx, t, 3)
                draw_dog(ctx, 540, 1800, 0.8, t, "happy")
                hearts(ctx, t, 540, 1300, 5, 0.9)
                ctx.restore()
                for x in (190, 880, 540):
                    text(ctx, "?!", x, 760 if x != 540 else 820, 110, "#ffd23f", stroke=18)
                cap_y = 1250
        elif L == 14:
            cam(1.1, 540, 1250)
            gym(ctx, t)
            mins = 20 * ease(p(14, t))
            treadmill_side(ctx, t, 130, 960, 1640, speed=0.6, facing=1, minutes=mins)
            J = pose_gait(500, 1640, t * 6.5, 1, 0.95, amp=0.45, lean=0.05)
            draw_side(ctx, J, G, face="determined", mouth=mouth, t=t, red=0.3)
            draw_dog(ctx, 1000, 1860, 0.36, t, "happy")
            ctx.restore()
            cap_y = 820
        elif L in (15, 16):
            counts = self._counts(tl)
            n = sum(1 for c in counts if t >= c)
            down = 0.0
            dur = 0.85 * (counts[1] - counts[0])
            for c in counts:
                down = max(down, math.sin(clamp((t - c) / dur) * math.pi))
            cam(1.2, 600, 1420, 1 + n * 0.3)
            gym(ctx, t)
            rrect(ctx, 120, 1690, 880, 34, 14, hexc("#2f80ff"), lw=6)   # mat
            J = pose_pushup(330, 1690, down, 1, 1.0)
            draw_side(ctx, J, G, face="strain" if L == 15 else ("happy" if mouth < 0.1 else "determined"),
                      mouth=mouth, t=t, red=0.4 + 0.05 * n)
            ctx.restore()
            ctx.save()
            ctx.translate(W / 2, 480)
            text(ctx, f"{n}/10", 0, 0, 170, "#3ee07a" if n == 10 else "#ffffff", stroke=28)
            ctx.restore()
            if L == 16:
                badge("DAY 1: 2  >  DAY 4: 10", 700, "#1fa85a", pop_in(16, off=-0.2), size=80, w=900)
            cap_y = 1000
        elif L == 17:
            cam(1.1, 540, 1150)
            gym(ctx, t)
            draw_dex(ctx, 450, 1760, 0.95, G, dict(base, face="happy" if mouth < 0.1 else "determined", r_up=150,
                                                   r_lo=-160, red=0.2), t)
            draw_dog(ctx, 820, 1800, 0.5, t, "happy")
            ctx.restore()
            pay = s(17) + (e(17) - s(17)) * 0.4
            glow = GLOW_START + (GLOW_END - GLOW_START) * ease(clamp((t - pay) / 0.6))
            if t > pay:
                kk = ease_out_back(clamp((t - pay) / 0.3))
                ctx.save()
                ctx.translate(800, 560)
                ctx.scale(kk, kk)
                text(ctx, "+5%", 0, 0, 150, "#3ee07a", stroke=24)
                ctx.restore()
        elif L in (18, 19):
            glow = GLOW_END
            if L == 18:
                cam(1.4, 540, 1100)
                gym(ctx, t, dark=0.5)
                k = ease(p(18, t))
                silhouette(ctx, lerp(1300, 800, k), 1900, 1.15, 1.0, dict(face="smug", breathe=False), t,
                           rim=(0.9, 0.2, 0.3))
                draw_dex(ctx, 420, 1800, 0.9, G, dict(base, face="scared", look=(1, -0.5), red=0.2), t)
                ctx.restore()
                cap_y = 1250
            else:
                rays(ctx, t, c1="#3a0a12", c2="#5a1420")
                ctx.restore()
                k = pop_in(19, d=0.35)
                silhouette(ctx, 540, 2150, 1.75, 1.0, dict(face="smug", l_up=95, l_lo=-125, r_up=95, r_lo=-125,
                                                           breathe=False), t, rim=(1, 0.25, 0.3))
                ctx.save()
                ctx.translate(640, 1480)
                ctx.rotate(-0.05)
                ctx.scale(k, k)
                rrect(ctx, -150, -60, 300, 120, 14, hexc("#ffffff"), lw=6)
                text(ctx, "TYLER", 0, -14, 64, "#15151c", stroke=0, font="Anton")
                text(ctx, "PERSONAL TRAINER", 0, 34, 26, "#e8312f", stroke=0, font="Anton")
                ctx.restore()
                text(ctx, "?", 540, 560, 260, "#ff4b4b", stroke=36)
                cap_y = 820
        else:
            glow = GLOW_END
            rays(ctx, t, cy=H * 0.45)
            ctx.restore()
            k = pop_in(20, d=0.3)
            ctx.save()
            ctx.translate(W / 2, 330)
            ctx.scale(k, k)
            text(ctx, "WHAT'S", 0, -60, 110, "#ffffff", stroke=22)
            text(ctx, "TOMORROW?", 0, 60, 120, "#ffd23f", stroke=22)
            ctx.restore()
            a_t, b_t = self._ab(tl)
            ab_cards(ctx, t, clamp((t - a_t) / 0.3), clamp((t - b_t) / 0.3), a=("THE", "BARBER", "scissors"),
                     b=("TALK TO", "TYLER", "talk"), y=830)
            draw_dex(ctx, 450, 1830, 0.42, G, dict(base, face="determined" if L == 20 else "smug", l_up=95,
                                                   l_lo=-125, r_up=95, r_lo=-125), t)
            draw_dog(ctx, 680, 1830, 0.3, t, "happy")
            if L == 21:
                kb = pop_in(21, d=0.3, off=0)
                ctx.save()
                ctx.translate(W / 2, 1250)
                ctx.rotate(-0.04)
                ctx.scale(kb, kb)
                rrect(ctx, -400, -70, 800, 140, 26, hexc("#e8312f"), lw=8)
                text(ctx, "COMMENT A OR B", 0, 4, 84, "#ffffff", stroke=0, font="Anton")
                ctx.restore()
            hud_alpha = 1 - clamp((t - s(20) + 0.05) / 0.2)
            cap_y = 1410 if L == 20 else 99999

        grain(ctx, t)
        if L == 0:
            hook_header(ctx, ["MY EX INVITED ME TO HER", "WEDDING AS A JOKE"], DAY, y=470)
        hud(ctx, DAYS_LEFT, glow, alpha=hud_alpha)
        watermark(ctx)
        words, pop = tl.caption(t)
        if words and cap_y < 5000:
            caption(ctx, words, self.colors, y=cap_y, size=128, pop=pop)


EPISODE = Day()

if __name__ == "__main__":
    from glowup.film import build, Timeline, ensure_fonts
    out = os.path.join(os.path.dirname(os.path.dirname(HERE)), "output", "glowup", "day04")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        ensure_fonts()
        tl = Timeline(EPISODE)
        times = [0.0] + [tl.s(i) + (tl.e(i) - tl.s(i)) * 0.65 for i in range(len(EPISODE.lines))]
        print(build(EPISODE, out, preview=times))
    else:
        build(EPISODE, out)
