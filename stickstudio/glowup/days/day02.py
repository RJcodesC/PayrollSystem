"""DAY 2 (v2) — viewers voted B: the 5 AM run.
Retention build: cold open on the climax (dog chase) -> freeze -> VHS rewind -> story -> twist -> A/B vote."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from glowup.toon import draw_dex, draw_stink, hexc, clamp, lerp  # noqa: E402
from glowup.rooms import bedroom, bedroom_fx, grain, rays, rrect, W, H  # noqa: E402
from glowup.hud import (hud, day_stamp, caption, ab_cards, watermark, flash, text, ease, ease_out_back,  # noqa: E402
                        vhs, desaturate)
from glowup.props import (alarm_clock, bed_scene, street_run, speed_lines, distance_bar, story_card,  # noqa: E402
                          draw_dog, hearts, dizzy)

DAY = 2
G = 0.03
GLOW_START, GLOW_END = 3, 8
DAYS_LEFT = 29


class Day:
    slug = "glowup_day02"
    voice = "en-US-BrianNeural"
    rate = "+12%"
    pitch = "+0Hz"
    tempo = 1.0
    gap = 0.08
    lead_in = 0.0
    tail = 1.4
    music_gain = 0.22
    bpm = 124
    cap_words = 2
    cuts = {2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15}

    lines = [
        dict(text="You voted for the five A.M. run...", cap="You voted for the 5 AM run...", gap=0.0),  # 0
        dict(text="and it almost killed me.", gap=0.05),                                               # 1
        dict(text="Let's rewind.", gap=0.25),                                                          # 2
        dict(text="Four fifty nine A.M.", cap="4:59 AM.", gap=0.3),                                    # 3
        dict(text="Alarm. Panic. Hoodie on.", gap=0.15),                                               # 4
        dict(text="Goal: one kilometre. How hard can it be?", cap="Goal: 1 kilometre. How hard can it be?",
             gap=0.15),                                                                                # 5
        dict(text="A hundred metres in... I'm dying.", cap="100 metres in... I'm dying.", gap=0.2),    # 6
        dict(text="Then I heard it.", gap=0.25),                                                       # 7
        dict(text="A dog.", gap=0.5),                                                                  # 8
        dict(text="I have never run that fast in my life.", gap=0.35),                                 # 9
        dict(text="One kilometre.", cap="1 kilometre!", gap=0.2),                                      # 10
        dict(text="Turns out... it just wanted to play.", gap=0.5),                                    # 11
        dict(text="Glow up: eight percent. And a new best friend.",
             cap="Glow up: 8 percent. And a new best friend.", gap=0.35),                              # 12
        dict(text="But then Jess posted this.", gap=0.45),                                             # 13
        dict(text="Ten K?!", cap="10K?!", gap=1.2),                                                    # 14
        dict(text="Tomorrow. A: no sugar for twenty four hours... or B: fix this face.",
             cap="Tomorrow. A: no sugar for 24 hours... or B: fix this face.", gap=0.5),             # 15
        dict(text="Comment A or B. Most votes wins.", gap=0.1),                                        # 16
    ]

    colors = {"VOTED": "#ffd23f", "5": "#ff9a3c", "AM": "#ff9a3c", "RUN...": "#ff9a3c", "KILLED": "#ff4b4b",
              "ME.": "#ff4b4b", "REWIND.": "#c08aff", "4:59": "#ff4b4b", "AM.": "#ff4b4b", "PANIC.": "#ff4b4b",
              "1": "#ffd23f", "KILOMETRE.": "#ffd23f", "KILOMETRE!": "#3ee07a", "100": "#ffd23f",
              "DYING.": "#ff4b4b", "HEARD": "#ff4b4b", "IT.": "#ff4b4b", "DOG.": "#ff4b4b", "FAST": "#ffd23f",
              "NEVER": "#ff9a3c", "PLAY.": "#ff7ab0", "8": "#3ee07a", "PERCENT.": "#3ee07a", "BEST": "#ff7ab0",
              "FRIEND.": "#ff7ab0", "JESS": "#ff4b8a", "10K?!": "#ff4b4b", "A:": "#5aa0ff", "B:": "#ff9a3c",
              "A": "#5aa0ff", "B": "#ff9a3c", "SUGAR": "#5aa0ff", "24": "#5aa0ff", "FACE.": "#ff9a3c",
              "VOTES": "#3ee07a", "WANTED": "#ff7ab0"}

    # ---------------------------------------------------------------- timing helpers
    def _ab(self, tl):
        a, b = tl.s(15), tl.e(15)
        return a + (b - a) * 0.12, a + (b - a) * 0.62

    def _ring(self, tl):
        return tl.s(3) + (tl.e(3) - tl.s(3)) * 0.85

    def metres(self, t, tl):
        s, e = tl.s, tl.e
        if t < s(6):
            return 0
        if t < s(9):
            return min(100, lerp(0, 100, (t - s(6)) / max(1e-6, e(6) - s(6))))
        return min(1000, lerp(100, 1000, ease((t - s(9)) / max(1e-6, e(9) + 0.35 - s(9)))))

    # ---------------------------------------------------------------- sound
    def sfx(self, tl):
        s, e = tl.s, tl.e
        ev = [(0.0, "bark", 1.0), (0.05, "whooshbig", 0.7), (0.1, "stamp", 0.8), (0.0, "pant", 0.6),
              (0.6, "bark", 0.9), (1.3, "bark", 0.9),
              (s(1), "scratch", 0.9), (s(1) + 0.02, "hit", 0.7),
              (s(2) - 0.05, "rewind", 0.8),
              (s(3), "tick", 0.6), (s(3) + 0.45, "tick", 0.6), (self._ring(tl), "buzz", 1.0),
              (self._ring(tl) + 0.45, "buzz", 1.0),
              (s(4), "boing", 0.6), (s(4) + 0.5, "pop", 0.6), (s(4) + 0.95, "zip", 0.7),
              (s(5), "whistle", 0.5), (s(6), "pant", 0.7), (s(6) + 0.3, "gasp", 0.5),
              (s(7) - 0.1, "growl", 0.9), (s(8), "bark", 1.0), (s(8) + 0.45, "bark", 1.0), (s(8), "dun", 0.7),
              (s(9) - 0.1, "whooshbig", 0.9), (s(9), "pant", 0.8), (s(9) + 0.3, "bark", 0.8), (s(9) + 1.2, "bark", 0.8),
              (s(10), "hit", 0.8), (s(10) + 0.05, "ding", 0.9), (s(10) + 0.3, "chaching", 0.6),
              (s(11) + 0.7, "pop", 0.6), (s(11) + 1.0, "boing", 0.5), (e(12) - 0.4, "ding", 0.7),
              (s(13), "buzz", 0.6), (s(14), "dun", 0.9), (s(15) - 0.1, "whooshbig", 0.7)]
        for k in range(int((e(9) - s(9)) * 7)):
            ev.append((s(9) + k / 7, "step", 0.35))
        a_t, b_t = self._ab(tl)
        ev += [(a_t, "pop", 0.9), (b_t, "pop", 0.9), (s(16), "stamp", 0.8)]
        return ev

    # ---------------------------------------------------------------- shots
    def chase(self, ctx, t, metres, dog_dist=0.0, sh=0.0):
        """Dex sprinting at camera, the angry dog behind him."""
        ctx.save()
        ctx.translate(math.sin(t * 61) * sh, math.cos(t * 47) * sh)
        street_run(ctx, t, dawn=0.15, travel=t * 9)
        speed_lines(ctx, t, 1.0)
        dz = 0.5 + 0.12 * math.sin(t * 1.3) - dog_dist
        draw_dog(ctx, 830 + 25 * math.sin(t * 2), 1330 + 160 * dz, 0.62 + 0.35 * dz, t, "angry", run=1.0)
        sn = math.sin(t * 20)
        draw_dex(ctx, 440, 1840, 1.08, G, dict(face="scared", mouth=0.9, red=0.8, l_leg=max(0, sn), r_leg=max(0, -sn),
                                               l_up=40 + 70 * sn, l_lo=-60, r_up=40 - 70 * sn, r_lo=-60,
                                               bob=-abs(sn) * 30, breathe=False, look=(-0.6, 0)), t)
        for i in range(5):  # sweat flying off
            yy = 1000 + ((t * 700 + i * 70) % 300)
            ctx.arc(330 + i * 90 + math.sin(i + t) * 20, yy, 12, 0, 2 * math.pi)
            ctx.set_source_rgba(0.55, 0.8, 1.0, 0.9)
            ctx.fill()
        ctx.restore()
        distance_bar(ctx, metres)

    def draw(self, ctx, t, tl):
        s, e, p = tl.s, tl.e, tl.p
        L = tl.line_at(t)
        mouth = tl.mouth(t)
        glow = GLOW_START
        hud_alpha = 1.0
        cap_y = 1450
        base = dict(face="tired", mouth=mouth)

        def cam(z, fx, fy, sh=0.0):
            fx = clamp(fx, 540 / z, W - 540 / z)
            fy = clamp(fy, 960 / z, H - 960 / z)
            ctx.translate(W / 2 + math.sin(t * 61) * sh, H / 2 + math.cos(t * 47) * sh)
            ctx.scale(z, z)
            ctx.translate(-fx, -fy)

        def run_pose(freq, lift, arm, face, red=0.0, lean=0.0, mouth_=None):
            sn = math.sin(t * freq)
            return dict(base, face=face, red=red, l_leg=max(0, sn) * lift, r_leg=max(0, -sn) * lift,
                        l_up=22 + arm * sn, l_lo=-45, r_up=22 - arm * sn, r_lo=-45, bob=-abs(sn) * 26 * lift,
                        lean=lean, breathe=False, mouth=mouth if mouth_ is None else mouth_)

        ctx.save()
        if L == 0:
            # COLD OPEN — the climax first
            self.chase(ctx, t, lerp(640, 870, clamp(t / 2.5)), sh=5)
            ctx.restore()
            day_stamp(ctx, DAY, clamp(0.6 + t / 0.4), y=560)
            cap_y = 820
        elif L == 1:
            tf = s(1)
            self.chase(ctx, tf, lerp(640, 870, clamp(tf / 2.5)))
            ctx.restore()
            desaturate(ctx, 0.85)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.6, 0.0, 0.0, 0.18)
            ctx.fill()
            flash(ctx, 0.7 * (1 - (t - s(1)) / 0.12))
            k = ease_out_back(clamp((t - s(1) - 0.15) / 0.25))
            ctx.save()
            ctx.translate(W / 2, 600)
            ctx.rotate(-0.07)
            ctx.scale(k, k)
            rrect(ctx, -330, -90, 660, 180, 20, hexc("#e8312f"), lw=9)
            text(ctx, "ALMOST DIED", 0, 0, 110, "#ffffff", stroke=0, font="Anton")
            ctx.restore()
            cap_y = 1450
        elif L == 2:
            tr = s(1) - (t - s(2)) * 4
            self.chase(ctx, tr, lerp(640, 870, clamp(tr / 2.5)) * (1 - p(2, t)))
            ctx.restore()
            vhs(ctx, t, 1.0)
            cap_y = 1450
        elif L == 3:
            r = self._ring(tl)
            ring = 1.0 if t >= r else 0.0
            cam(lerp(1.0, 1.15, ease(p(3, t))), 540, 930, 6 * ring)
            bedroom(ctx, t)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.02, 0.02, 0.06, 0.55)
            ctx.fill()
            alarm_clock(ctx, t, 540, 900, 1.25, "5:00" if t >= r else "4:59", ring)
            ctx.restore()
            if t >= r:
                flash(ctx, 0.4 * (1 - (t - r) / 0.12))
        elif L == 4:
            pp = p(4, t)
            if pp < 0.38:   # ALARM — shocked awake
                cam(1.3, 600, 1060, 8)
                bedroom(ctx, t)
                bed_scene(ctx, t, G, dict(base, face="shock", look=(0, -0.6)))
                alarm_clock(ctx, t, 880, 900, 0.35, "5:00", 1.0)
                bedroom_fx(ctx, t)
            elif pp < 0.7:  # PANIC — flailing
                cam(1.25, 540, 1000, 4)
                bedroom(ctx, t)
                fl = math.sin(t * 25)
                draw_dex(ctx, 540, 1560, 1.0, G, dict(base, face="scared", l_up=120 + 40 * fl, l_lo=-60,
                                                      r_up=120 - 40 * fl, r_lo=-60, bob=-abs(fl) * 30), t)
                bedroom_fx(ctx, t)
            else:           # HOODIE ON — zip and ready
                cam(1.4, 540, 940)
                bedroom(ctx, t)
                draw_dex(ctx, 540, 1560, 1.0, G, dict(base, face="determined", l_up=30, l_lo=-100, r_up=30,
                                                      r_lo=-100), t)
                draw_stink(ctx, 540, 900, 1.0, t, amount=0.7)
                bedroom_fx(ctx, t)
            ctx.restore()
        elif L == 5:
            cam(lerp(1.0, 1.2, ease(p(5, t))), 540, 1250)
            street_run(ctx, t, dawn=0.0, travel=0)
            stretch = math.sin(t * 3)
            draw_dex(ctx, 540, 1700, 0.95, G, dict(base, face="smug" if mouth < 0.1 else "happy", l_up=150 + 10 * stretch,
                                                   l_lo=-150, r_up=150 - 10 * stretch, r_lo=-150, lean=0.08 * stretch),
                     t)
            draw_stink(ctx, 540, 1700 - 640 * 0.95, 0.95, t, amount=0.7, flies=2)
            ctx.restore()
            distance_bar(ctx, 0)
            cap_y = 760
        elif L == 6:
            cam(1.45, 540, 1150, 2)
            street_run(ctx, t, dawn=0.05, travel=self.metres(t, tl) / 25)
            draw_dex(ctx, 540, 1700, 0.95, G, run_pose(9, 0.6, 28, "sad", red=0.7), t)
            for i in range(4):
                yy = 1050 + ((t * 420 + i * 90) % 220)
                ctx.arc(420 + i * 80, yy, 9, 0, 2 * math.pi)
                ctx.set_source_rgba(0.55, 0.8, 1.0, 0.9)
                ctx.fill()
            ctx.restore()
            distance_bar(ctx, self.metres(t, tl))
            cap_y = 760
        elif L == 7:
            # silence: he stops and looks back over his shoulder
            k = ease(clamp((t - s(7)) / 0.6))
            cam(lerp(1.45, 1.8, k), 540, 1030)
            street_run(ctx, t, dawn=0.05, travel=100 / 25)
            draw_dex(ctx, 540, 1700, 0.95, G, dict(base, face="scared", look=(-1, -0.2), red=0.6, breathe=False), t)
            ctx.restore()
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0, 0, 0, 0.35 * k)
            ctx.fill()
            distance_bar(ctx, 100)
            cap_y = 1500
        elif L == 8:
            k = ease_out_back(clamp((t - s(8) + 0.05) / 0.25))
            rays(ctx, t, c1="#3a0a0a", c2="#6a1414")
            ctx.restore()
            sh = 10 * max(0, 1 - (t - s(8)) / 0.5)
            ctx.save()
            ctx.translate(math.sin(t * 70) * sh, 0)
            draw_dog(ctx, 540, 2050 + (1 - k) * 300, 2.3, t, "angry")
            ctx.restore()
            cap_y = 520
        elif L == 9:
            self.chase(ctx, t, self.metres(t, tl), dog_dist=0.25 * p(9, t), sh=6)
            ctx.restore()
            cap_y = 760
        elif L == 10:
            k = ease_out_back(clamp((t - s(10) + 0.05) / 0.25))
            street_run(ctx, t, dawn=0.35, travel=1000 / 25)
            ctx.save()
            ctx.translate(560, 1720)
            ctx.rotate(-math.pi / 2)
            draw_dex(ctx, 0, 430, 0.8, G, dict(base, face="tired", blink=1.0, mouth=0.5, shadow=False, breathe=False,
                                               l_up=60, r_up=60, l_lo=0, r_lo=0, red=0.8), t)
            ctx.restore()
            dizzy(ctx, t, 300, 1690, 0.6)
            ctx.restore()
            distance_bar(ctx, 1000)
            ctx.save()
            ctx.translate(W / 2, 700)
            ctx.rotate(-0.06)
            ctx.scale(k, k)
            rrect(ctx, -360, -90, 720, 180, 22, hexc("#1fa85a"), lw=9)
            text(ctx, "1 KM DONE", 0, 0, 120, "#ffffff", stroke=0, font="Anton")
            ctx.restore()
            cap_y = 1180
        elif L == 11:
            cam(1.25, 560, 1500)
            street_run(ctx, t, dawn=0.5, travel=1000 / 25)
            ctx.save()
            ctx.translate(560, 1720)
            ctx.rotate(-math.pi / 2)
            draw_dex(ctx, 0, 430, 0.8, G, dict(base, face="tired", blink=0.0, look=(0.4, -1), shadow=False,
                                               breathe=False, l_up=60, r_up=60, l_lo=0, r_lo=0, red=0.5), t)
            ctx.restore()
            draw_dog(ctx, 760, 1560, 0.62, t, "happy")
            hearts(ctx, t, 760, 1200, 5, 0.8)
            ctx.restore()
            distance_bar(ctx, 1000)
            cap_y = 900
        elif L == 12:
            street_run(ctx, t, dawn=lerp(0.6, 1.0, p(12, t)), travel=1000 / 25)
            ctx.restore()
            draw_dex(ctx, 450, 1700, 0.92, G, dict(base, face="happy" if mouth < 0.1 else "determined", r_up=150,
                                                   r_lo=-160), t)
            draw_dog(ctx, 820, 1720, 0.55, t, "happy")
            pay = s(12) + (e(12) - s(12)) * 0.35
            glow = GLOW_START + (GLOW_END - GLOW_START) * ease(clamp((t - pay) / 0.6))
            if t > pay:
                kk = ease_out_back(clamp((t - pay) / 0.3))
                ctx.save()
                ctx.translate(800, 560)
                ctx.scale(kk, kk)
                text(ctx, "+5%", 0, 0, 150, "#3ee07a", stroke=24)
                ctx.restore()
            cap_y = 820
        elif L == 13:
            glow = GLOW_END
            street_run(ctx, t, dawn=1.0, travel=1000 / 25)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.05, 0.03, 0.1, 0.7)
            ctx.fill()
            ctx.restore()
            story_card(ctx, t, clamp((t - s(13) + 0.1) / 0.3), ["morning 10K w/ babe", "easy pace lol <3"])
            cap_y = 1730
        elif L == 14:
            glow = GLOW_END
            k = ease_out_back(clamp((t - s(14) + 0.05) / 0.25))
            rays(ctx, t, c1="#5a0f1a", c2="#8a1f2a")
            ctx.restore()
            draw_dex(ctx, 540, 2250, 1.85, G, dict(base, face="shock", red=0.5), t)
            ctx.save()
            ctx.translate(W / 2, 560)
            ctx.rotate(-0.06)
            ctx.scale(k, k)
            text(ctx, "10K?!", 0, 0, 260, "#ff4b4b", stroke=38)
            ctx.restore()
            cap_y = 99999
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
            ab_cards(ctx, t, clamp((t - a_t) / 0.3), clamp((t - b_t) / 0.3), a=("NO SUGAR", "24 HOURS", "nosugar"),
                     b=("FIX THIS", "FACE", "skincare"), y=830)
            draw_dex(ctx, 450, 1830, 0.42, G, dict(base, face="determined" if L == 15 else "smug", l_up=95,
                                                   l_lo=-125, r_up=95, r_lo=-125), t)
            draw_dog(ctx, 680, 1830, 0.3, t, "happy")
            if L == 16:
                kb = ease_out_back(clamp((t - s(16)) / 0.3))
                ctx.save()
                ctx.translate(W / 2, 1250)
                ctx.rotate(-0.04)
                ctx.scale(kb, kb)
                rrect(ctx, -400, -70, 800, 140, 26, hexc("#e8312f"), lw=8)
                text(ctx, "COMMENT A OR B", 0, 4, 84, "#ffffff", stroke=0, font="Anton")
                ctx.restore()
            hud_alpha = 1 - clamp((t - s(15) + 0.05) / 0.2)
            cap_y = 1410

        grain(ctx, t)
        hud(ctx, DAYS_LEFT, glow, alpha=hud_alpha)
        watermark(ctx)
        words, pop = tl.caption(t)
        if words and cap_y < 5000:
            caption(ctx, words, self.colors, y=cap_y, size=128, pop=pop)


EPISODE = Day()

if __name__ == "__main__":
    from glowup.film import build, Timeline, ensure_fonts
    out = os.path.join(os.path.dirname(os.path.dirname(HERE)), "output", "glowup", "day02")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        ensure_fonts()
        tl = Timeline(EPISODE)
        times = [0.0] + [tl.s(i) + (tl.e(i) - tl.s(i)) * 0.6 for i in range(len(EPISODE.lines))]
        times += [tl.s(4) + (tl.e(4) - tl.s(4)) * 0.2, tl.s(4) + (tl.e(4) - tl.s(4)) * 0.85]
        print(build(EPISODE, out, preview=times))
    else:
        build(EPISODE, out)
