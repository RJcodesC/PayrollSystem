"""DAY 2 — viewers voted B: the 5 AM run."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from glowup.toon import draw_dex, draw_stink, prop_phone, hexc, clamp, lerp  # noqa: E402
from glowup.rooms import bedroom, bedroom_fx, grain, rays, rrect, W, H  # noqa: E402
from glowup.hud import (hud, day_stamp, caption, ab_cards, watermark, flash, text, ease,  # noqa: E402
                        ease_out_back)
from glowup.props import (alarm_clock, bed_scene, street_run, speed_lines, dizzy, distance_bar,  # noqa: E402
                          story_card)

DAY = 2
G = 0.03
GLOW_START, GLOW_END = 3, 7
DAYS_LEFT = 29


class Day:
    slug = "glowup_day02"
    voice = "en-US-BrianNeural"
    rate = "+6%"
    pitch = "+0Hz"
    tempo = 1.0
    gap = 0.12
    lead_in = 0.05
    tail = 1.6
    music_gain = 0.20
    cuts = {1, 2, 3, 7, 8, 9, 10, 11, 12, 13}

    lines = [
        dict(text="You voted for the five A.M. run.", cap="You voted for the 5 AM run.", gap=0.0),    # 0
        dict(text="You chose violence.", gap=0.35),                                                    # 1
        dict(text="It's still dark outside. This is basically night.", gap=0.4),                       # 2
        dict(text="Goal: one kilometre.", cap="Goal: 1 kilometre.", gap=0.3),                          # 3
        dict(text="First hundred metres? I felt like an athlete.", cap="First 100 metres? I felt like an athlete.",
             gap=0.15),                                                                                # 4
        dict(text="Two hundred metres... I could taste my lungs.", cap="200 metres... I could taste my lungs.",
             gap=0.2),                                                                                 # 5
        dict(text="Three hundred... my legs filed a complaint.", cap="300... my legs filed a complaint.",
             gap=0.2),                                                                                 # 6
        dict(text="Then the energy drink withdrawal hit.", gap=0.25),                                  # 7
        dict(text="Four hundred and twenty metres.", cap="420 metres.", gap=0.5),                      # 8
        dict(text="I walked the rest of the way home.", gap=0.45),                                     # 9
        dict(text="But I still got up at five A.M. Day two: done.", cap="But I still got up at 5 AM. Day 2: done.",
             gap=0.4),                                                                                 # 10
        dict(text="Then Jess posted this.", gap=0.6),                                                  # 11
        dict(text="Ten. K.", cap="10. K.", gap=1.4),                                                   # 12
        dict(text="Tomorrow. A: no sugar for twenty four hours... or B: fix this face.",
             cap="Tomorrow. A: no sugar for 24 hours... or B: fix this face.", gap=0.6),             # 13
        dict(text="Comment A or B. Most votes wins.", gap=0.15),                                       # 14
    ]

    colors = {"VOTED": "#ffd23f", "5": "#ff9a3c", "AM": "#ff9a3c", "RUN.": "#ff9a3c", "VIOLENCE.": "#ff4b4b",
              "DARK": "#5aa0ff", "NIGHT.": "#5aa0ff", "1": "#ffd23f", "KILOMETRE.": "#ffd23f", "100": "#3ee07a",
              "ATHLETE.": "#3ee07a", "200": "#ffd23f", "LUNGS.": "#ff4b4b", "300...": "#ff9a3c",
              "COMPLAINT.": "#ff4b4b", "WITHDRAWAL": "#3ee07a", "ENERGY": "#3ee07a", "420": "#ff4b4b",
              "METRES.": "#ff4b4b", "HOME.": "#5aa0ff", "DONE.": "#3ee07a", "2:": "#ffd23f", "JESS": "#ff4b8a",
              "10.": "#ff4b4b", "K.": "#ff4b4b", "A:": "#5aa0ff", "B:": "#ff9a3c", "A": "#5aa0ff", "B": "#ff9a3c",
              "SUGAR": "#5aa0ff", "24": "#5aa0ff", "FACE.": "#ff9a3c", "VOTES": "#3ee07a"}

    # ---------------------------------------------------------------- timing helpers
    def _ring(self, tl):
        return tl.s(0) + (tl.e(0) - tl.s(0)) * 0.78   # clock flips to 5:00 on "run"

    def _ab(self, tl):
        a, b = tl.s(13), tl.e(13)
        return a + (b - a) * 0.12, a + (b - a) * 0.62

    def metres(self, t, tl):
        s, e = tl.s, tl.e
        keys = [(s(4), 0), (e(4), 100), (s(5), 100), (e(5), 200), (s(6), 200), (e(6), 300), (s(7), 300),
                (e(7) + 0.3, 420)]
        if t <= keys[0][0]:
            return 0
        for (ta, a), (tb, b) in zip(keys, keys[1:]):
            if ta <= t <= tb:
                return lerp(a, b, (t - ta) / max(1e-6, tb - ta))
        return 420

    # ---------------------------------------------------------------- sound
    def sfx(self, tl):
        s, e = tl.s, tl.e
        r = self._ring(tl)
        ev = [(0.08, "stamp", 0.9), (0.3, "tick", 0.5), (1.0, "tick", 0.5), (r, "buzz", 0.9), (r + 0.5, "buzz", 0.9),
              (r + 1.0, "buzz", 0.9), (s(1), "scratch", 0.6), (s(2), "crickets", 0.5), (s(3), "whistle", 0.6),
              (s(4) - 0.2, "whooshbig", 0.7)]
        for k in range(int((e(6) - s(4)) * 3.2)):
            ev.append((s(4) + k / 3.2, "step", 0.45))
        ev += [(s(5), "gasp", 0.5), (s(7), "boing", 0.6), (s(7) + 0.4, "heartbeat", 0.6), (s(8) - 0.1, "hit", 1.0),
               (s(8) + 0.1, "stamp", 0.8), (s(9), "steps", 0.4), (s(10) + 0.1, "riser", 0.4),
               (e(10) - 0.6, "ding", 0.8), (e(10) - 0.3, "chaching", 0.6), (s(11), "buzz", 0.6), (s(11) + 0.4, "pop", 0.6),
               (s(12), "dun", 0.9), (s(13) - 0.1, "whooshbig", 0.7)]
        a_t, b_t = self._ab(tl)
        ev += [(a_t, "pop", 0.9), (b_t, "pop", 0.9), (s(14), "stamp", 0.8)]
        return ev

    # ---------------------------------------------------------------- picture
    def draw(self, ctx, t, tl):
        s, e, p = tl.s, tl.e, tl.p
        L = tl.line_at(t)
        mouth = tl.mouth(t)
        glow = GLOW_START
        hud_alpha = 1.0
        base = dict(face="tired", mouth=mouth)

        def cam(z, fx, fy, sh=0.0):
            ctx.translate(W / 2 + math.sin(t * 61) * sh, H / 2 + math.cos(t * 47) * sh)
            ctx.scale(z, z)
            ctx.translate(-fx, -fy)

        def run_pose(freq, lift, arm, face, red=0.0, lean=0.0):
            ph = t * freq
            sn = math.sin(ph)
            return dict(base, face=face, red=red, l_leg=max(0, sn) * lift, r_leg=max(0, -sn) * lift,
                        l_up=22 + arm * sn, l_lo=-45, r_up=22 - arm * sn, r_lo=-45,
                        bob=-abs(sn) * 26 * lift, lean=lean, breathe=False)

        ctx.save()
        if L == 0:
            # HOOK: alarm clock about to go off
            r = self._ring(tl)
            ring = 1.0 if t >= r else 0.0
            cam(1.0 + 0.06 * ease(clamp(t / 2.5)), 540, 960, 6 * ring)
            bedroom(ctx, t)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.02, 0.02, 0.06, 0.55)
            ctx.fill()
            alarm_clock(ctx, t, 540, 900, 1.25, "5:00" if t >= r else "4:59", ring)
            ctx.restore()
            day_stamp(ctx, DAY, clamp(0.55 + t / 0.5), y=420)
            if t >= r:
                flash(ctx, 0.5 * (1 - (t - r) / 0.12))
        elif L == 1:
            sh = 8 * max(0, 1 - (t - s(1)) / 0.6)
            cam(1.3, 600, 1060, sh)
            bedroom(ctx, t)
            bed_scene(ctx, t, G, dict(base, face="shock", look=(0, -0.6)))
            alarm_clock(ctx, t, 880, 900, 0.35, "5:00", 1.0)
            bedroom_fx(ctx, t)
            ctx.restore()
        elif L == 2:
            cam(1.2, 540, 1000)
            bedroom(ctx, t)
            yawn = 0.9 if p(2, t) > 0.75 else mouth
            draw_dex(ctx, 540, 1560, 1.0, G, dict(base, face="tired", mouth=yawn, look=(0.7, -0.3), l_up=10,
                                                  r_up=150, r_lo=-150), t)
            draw_stink(ctx, 540, 900, 1.0, t, amount=0.8)
            bedroom_fx(ctx, t)
            ctx.restore()
        elif L == 3:
            street_run(ctx, t, dawn=0.0, travel=0)
            ctx.restore()
            draw_dex(ctx, 540, 1700, 0.95, G, dict(base, face="determined", l_up=30, l_lo=-90, r_up=30, r_lo=-90), t)
            draw_stink(ctx, 540, 1700 - 640 * 0.95, 0.95, t, amount=0.7, flies=2)
            distance_bar(ctx, 0, alpha=ease(clamp((t - s(3)) / 0.3)))
        elif L in (4, 5, 6, 7):
            m = self.metres(t, tl)
            if L == 4:
                pose = run_pose(13, 1.0, 45, "smug" if mouth < 0.1 else "happy", red=0.1, lean=-0.05)
                spd = 1.6
            elif L == 5:
                pose = run_pose(10, 0.7, 30, "sad", red=0.5)
                spd = 1.0
            elif L == 6:
                pose = run_pose(7, 0.4, 18, "angry", red=0.8, lean=0.05)
                spd = 0.6
            else:
                pose = run_pose(4, 0.25, 10, "scared", red=0.9, lean=0.1 * math.sin(t * 3))
                spd = 0.3
            wob = 0.03 * math.sin(t * 5) if L == 7 else 0
            ctx.translate(W / 2, H / 2)
            ctx.rotate(wob)
            ctx.translate(-W / 2, -H / 2)
            street_run(ctx, t, dawn=0.05, travel=m / 25)
            ctx.restore()
            if L == 4:
                speed_lines(ctx, t, 1.0)
            draw_dex(ctx, 540, 1700, 0.95, G, pose, t)
            if L >= 5:  # sweat
                for i in range(4):
                    yy = 1000 + ((t * 420 + i * 90) % 260)
                    ctx.arc(380 + i * 110, yy, 11, 0, 2 * math.pi)
                    ctx.set_source_rgba(0.55, 0.8, 1.0, 0.9)
                    ctx.fill()
            if L == 7:
                dizzy(ctx, t, 540, 1700 - 640 * 0.95 - 120, 0.95)
            distance_bar(ctx, m)
        elif L == 8:
            k = ease_out_back(clamp((t - s(8) + 0.05) / 0.25))
            street_run(ctx, t, dawn=0.1, travel=420 / 25)
            ctx.restore()
            ctx.save()
            ctx.translate(560, 1720)
            ctx.rotate(-math.pi / 2)
            draw_dex(ctx, 0, 430, 0.8, G, dict(base, face="tired", blink=1.0, mouth=0.4, shadow=False, breathe=False,
                                               l_up=60, r_up=60, l_lo=0, r_lo=0, red=0.6), t)
            ctx.restore()
            distance_bar(ctx, 420, fail=True)
            ctx.save()
            ctx.translate(W / 2, 760)
            ctx.rotate(-0.08)
            ctx.scale(k, k)
            text(ctx, "420 m", 0, 0, 220, "#ff4b4b", stroke=34)
            ctx.restore()
        elif L == 9:
            street_run(ctx, t, dawn=lerp(0.15, 0.4, p(9, t)), travel=420 / 25 + (t - s(9)) * 0.5)
            ctx.restore()
            pose = run_pose(3.5, 0.18, 8, "sad", red=0.3)
            draw_dex(ctx, 540, 1700, 0.95, G, pose, t)
            draw_stink(ctx, 540, 1700 - 640 * 0.95, 0.95, t, amount=0.9)
        elif L == 10:
            dawn = lerp(0.5, 1.0, ease(p(10, t)))
            street_run(ctx, t, dawn=dawn, travel=420 / 25)
            ctx.restore()
            done = e(10) - 0.6
            happy = t > done - 0.3
            draw_dex(ctx, 540, 1700, 0.95, G, dict(base, face="happy" if (happy and mouth < 0.1) else "determined",
                                                   l_up=150 if happy else 12, l_lo=-150 if happy else 8,
                                                   r_up=150 if happy else 12, r_lo=-150 if happy else 8), t)
            glow = GLOW_START + (GLOW_END - GLOW_START) * ease(clamp((t - done) / 0.7))
            if t > done:
                kk = ease_out_back(clamp((t - done) / 0.3))
                ctx.save()
                ctx.translate(800, 600)
                ctx.scale(kk, kk)
                text(ctx, "+4%", 0, 0, 150, "#3ee07a", stroke=24)
                ctx.restore()
        elif L == 11:
            glow = GLOW_END
            street_run(ctx, t, dawn=1.0, travel=420 / 25)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.05, 0.03, 0.1, 0.7)
            ctx.fill()
            ctx.restore()
            story_card(ctx, t, clamp((t - s(11) + 0.1) / 0.35),
                       ["morning 10K w/ babe", "easy pace lol <3"])
        elif L == 12:
            glow = GLOW_END
            k = ease_out_back(clamp((t - s(12) + 0.05) / 0.25))
            rays(ctx, t, c1="#5a0f1a", c2="#8a1f2a")
            ctx.restore()
            draw_dex(ctx, 540, 2250, 1.85, G, dict(base, face="shock", red=0.5), t)
            ctx.save()
            ctx.translate(W / 2, 560)
            ctx.rotate(-0.06)
            ctx.scale(k, k)
            text(ctx, "10K?!", 0, 0, 260, "#ff4b4b", stroke=38)
            ctx.restore()
        else:
            glow = GLOW_END
            rays(ctx, t, cy=H * 0.45)
            ctx.restore()
            k = ease_out_back(clamp((t - s(13) + 0.05) / 0.3))
            ctx.save()
            ctx.translate(W / 2, 330)
            ctx.scale(k, k)
            text(ctx, "WHAT'S", 0, -60, 110, "#ffffff", stroke=22)
            text(ctx, "TOMORROW?", 0, 60, 120, "#ffd23f", stroke=22)
            ctx.restore()
            a_t, b_t = self._ab(tl)
            ab_cards(ctx, t, clamp((t - a_t) / 0.3), clamp((t - b_t) / 0.3), a=("NO SUGAR", "24 HOURS", "nosugar"),
                     b=("FIX THIS", "FACE", "skincare"), y=830)
            draw_dex(ctx, 540, 1830, 0.42, G, dict(base, face="determined" if L == 13 else "smug", l_up=95,
                                                   l_lo=-125, r_up=95, r_lo=-125), t)
            if L == 14:
                kb = ease_out_back(clamp((t - s(14)) / 0.3))
                ctx.save()
                ctx.translate(W / 2, 1250)
                ctx.rotate(-0.04)
                ctx.scale(kb, kb)
                rrect(ctx, -400, -70, 800, 140, 26, hexc("#e8312f"), lw=8)
                text(ctx, "COMMENT A OR B", 0, 4, 84, "#ffffff", stroke=0, font="Anton")
                ctx.restore()
            hud_alpha = 1 - clamp((t - s(13) + 0.05) / 0.2)

        grain(ctx, t)
        hud(ctx, DAYS_LEFT, glow, alpha=hud_alpha)
        watermark(ctx)
        words, pop = tl.caption(t)
        if words:
            y = 1450 if L < 13 else 1410
            if L == 11:
                y = 1730
            if L in (3, 4, 5, 6, 7, 9, 10):
                y = 820
            caption(ctx, words, self.colors, y=y, pop=pop)


EPISODE = Day()

if __name__ == "__main__":
    from glowup.film import build, Timeline, ensure_fonts
    out = os.path.join(os.path.dirname(os.path.dirname(HERE)), "output", "glowup", "day02")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        ensure_fonts()
        tl = Timeline(EPISODE)
        times = [0.0] + [tl.s(i) + (tl.e(i) - tl.s(i)) * 0.6 for i in range(len(EPISODE.lines))]
        times += [tl.total - 0.3]
        print(build(EPISODE, out, preview=times))
    else:
        build(EPISODE, out)
