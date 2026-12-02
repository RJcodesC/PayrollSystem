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
                        vhs, desaturate, hook_header)
from glowup.sets2 import (bathroom, mirror_frame, crime_tape, kitchen, fridge, sink_pour, frying_pan,  # noqa: E402
                          steam_fog, music_notes, timelapse, slam_hand)
from glowup.props import (alarm_clock, bed_scene, street_run, speed_lines, distance_bar, story_card,  # noqa: E402
                          draw_dog, hearts, dizzy)

DAY = 2
G = 0.03
GLOW_START, GLOW_END = 3, 9
DAYS_LEFT = 29


class Day:
    slug = "glowup_day02"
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
    cuts = set(range(2, 22)) - {13}

    lines = [
        dict(text="You voted for the five A.M. run...", cap="You voted for the 5 AM run...", gap=0.0),  # 0
        dict(text="and it almost killed me.", gap=0.05),                                               # 1
        dict(text="Twenty nine days till her wedding. From the start.",
             cap="29 days till her wedding. From the start.", gap=0.2),                                                   # 2
        dict(text="Four fifty nine.", cap="4:59.", gap=0.15),                                          # 3
        dict(text="Snooze.", gap=0.1),                                                                 # 4
        dict(text="No! You voted. Get up.", gap=0.15),                                                 # 5
        dict(text="A hundred metres in... I'm dying.", cap="100 metres in... I'm dying.", gap=0.15),   # 6
        dict(text="Then... a dog.", gap=0.15),                                                         # 7
        dict(text="Fastest kilometre of my life.", gap=0.3),                                           # 8
        dict(text="Turns out, it just wanted to play.", gap=0.15),                                     # 9
        dict(text="Back home. First look in the mirror... in daylight.", gap=0.3),                     # 10
        dict(text="I look like a crime scene.", gap=0.1),                                              # 11
        dict(text="Then I opened the fridge.", gap=0.25),                                              # 12
        dict(text="Forty cans. One lemon.", cap="40 cans. 1 lemon.", gap=0.1),                         # 13
        dict(text="All of it. Gone.", gap=0.15),                                                       # 14
        dict(text="First real breakfast in three years.", cap="First real breakfast in 3 years.",
             gap=0.15),                                                                                # 15
        dict(text="Then a shower. A long one.", gap=0.2),                                              # 16
        dict(text="Room cleaned at eight times speed.", cap="Room: cleaned at 8x speed.", gap=0.15),   # 17
        dict(text="Glow up: nine percent!", cap="Glow up: 9 percent!", gap=0.25),                      # 18
        dict(text="And then Jess posted this.", gap=0.35),                                             # 19
        dict(text="Ten K?!", cap="10K?!", gap=1.1),                                                    # 20
        dict(text="Tomorrow. A: no sugar for twenty four hours... or B: fix this face.",
             cap="Tomorrow. A: no sugar for 24 hours... or B: fix this face.", gap=0.4),             # 21
        dict(text="Comment A or B!", gap=0.1),                                                         # 22
    ]

    colors = {"VOTED": "#ffd23f", "5": "#ff9a3c", "AM": "#ff9a3c", "RUN...": "#ff9a3c", "KILLED": "#ff4b4b",
              "ME.": "#ff4b4b", "START.": "#c08aff", "29": "#ffd23f", "WEDDING.": "#ff4b8a", "4:59.": "#ff4b4b", "SNOOZE.": "#5aa0ff", "UP.": "#ff4b4b",
              "100": "#ffd23f", "DYING.": "#ff4b4b", "DOG.": "#ff4b4b", "FASTEST": "#ffd23f", "KILOMETRE": "#ffd23f",
              "PLAY.": "#ff7ab0", "MIRROR...": "#5aa0ff", "DAYLIGHT.": "#ffd23f", "CRIME": "#ff4b4b",
              "SCENE.": "#ff4b4b", "FRIDGE.": "#5aa0ff", "40": "#3ee07a", "CANS.": "#3ee07a", "1": "#ffd23f",
              "LEMON.": "#ffd23f", "GONE.": "#ff4b4b", "BREAKFAST": "#ffd23f", "3": "#ffd23f", "YEARS.": "#ffd23f",
              "SHOWER.": "#5aa0ff", "LONG": "#5aa0ff", "8X": "#3ee07a", "SPEED.": "#3ee07a", "9": "#3ee07a",
              "PERCENT!": "#3ee07a", "JESS": "#ff4b8a", "10K?!": "#ff4b4b", "A:": "#5aa0ff", "B:": "#ff9a3c",
              "A": "#5aa0ff", "B!": "#ff9a3c", "SUGAR": "#5aa0ff", "24": "#5aa0ff", "FACE.": "#ff9a3c"}

    # ---------------------------------------------------------------- timing helpers
    def _ab(self, tl):
        a, b = tl.s(21), tl.e(21)
        return a + (b - a) * 0.12, a + (b - a) * 0.62

    def _ring(self, tl):
        return tl.e(3) - 0.15

    def metres(self, t, tl):
        s, e = tl.s, tl.e
        if t < s(6):
            return 0
        if t < s(8):
            return min(100, lerp(0, 100, (t - s(6)) / max(1e-6, e(6) - s(6))))
        return min(1000, lerp(100, 1000, ease((t - s(8)) / max(1e-6, e(8) + 0.25 - s(8)))))

    # ---------------------------------------------------------------- sound
    def sfx(self, tl):
        s, e = tl.s, tl.e
        r = self._ring(tl)
        ev = [(0.0, "bark", 1.0), (0.05, "whooshbig", 0.7), (0.1, "stamp", 0.8), (0.0, "pant", 0.6),
              (0.7, "bark", 0.9), (s(1), "scratch", 0.9), (s(1) + 0.02, "hit", 0.7), (s(2) - 0.05, "rewind", 0.8),
              (s(3), "tick", 0.6), (r, "buzz", 1.0), (s(4) + 0.15, "hit", 0.5), (s(4) + 0.15, "boing", 0.7),
              (s(5), "buzz", 1.0), (s(5) + 0.4, "buzz", 1.0), (s(6), "pant", 0.7), (s(7) - 0.1, "growl", 0.9),
              (s(7) + 0.4, "bark", 1.0), (s(7) + 0.85, "bark", 1.0), (s(8) - 0.1, "whooshbig", 0.9),
              (s(8), "pant", 0.8), (s(8) + 0.4, "bark", 0.8), (s(9), "ding", 0.8), (s(9) + 0.6, "boing", 0.5),
              (s(10) + 0.2, "creak", 0.5), (s(11), "dun", 0.9), (s(11) + 0.3, "stamp", 0.8), (s(11) + 0.5, "stamp", 0.8),
              (s(12), "creak", 0.7), (s(12) + 0.4, "reveal", 0.5), (s(13), "pop", 0.8), (s(13) + 0.6, "pop", 0.8),
              (s(13) + 0.9, "crickets", 0.5), (s(14), "glass", 0.4), (s(14) + 0.2, "zip", 0.6),
              (s(15), "ding", 0.6), (s(16), "waves", 0.5), (s(17), "rewind", 0.5),
              (e(18) - 0.6, "ding", 0.9), (e(18) - 0.3, "chaching", 0.6), (s(19), "buzz", 0.6), (s(20), "dun", 0.9),
              (s(21) - 0.1, "whooshbig", 0.7)]
        for k in range(int((e(8) - s(8)) * 7)):
            ev.append((s(8) + k / 7, "step", 0.35))
        for k in range(int((e(17) - s(17)) * 6)):
            ev.append((s(17) + k / 6, "clink", 0.35))
        a_t, b_t = self._ab(tl)
        ev += [(a_t, "pop", 0.9), (b_t, "pop", 0.9), (s(22), "stamp", 0.8)]
        return ev

    # ---------------------------------------------------------------- shots
    def chase(self, ctx, t, metres, dog_dist=0.0, sh=0.0, bar=True):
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
        if bar:
            distance_bar(ctx, metres)

    def draw(self, ctx, t, tl):
        s, e, p = tl.s, tl.e, tl.p
        L = tl.line_at(t)
        mouth = tl.mouth(t)
        glow = GLOW_START
        hud_alpha = 1.0
        cap_y = 1450
        g_now = G if L < 16 else 0.07
        stink = 1.0 if L < 16 else 0.25
        base = dict(face="tired", mouth=mouth)

        def cam(z, fx, fy, sh=0.0):
            fx = clamp(fx, 540 / z, W - 540 / z)
            fy = clamp(fy, 960 / z, H - 960 / z)
            ctx.translate(W / 2 + math.sin(t * 61) * sh, H / 2 + math.cos(t * 47) * sh)
            ctx.scale(z, z)
            ctx.translate(-fx, -fy)

        def run_pose(freq, lift, arm, face, red=0.0, lean=0.0):
            sn = math.sin(t * freq)
            return dict(base, face=face, red=red, l_leg=max(0, sn) * lift, r_leg=max(0, -sn) * lift,
                        l_up=22 + arm * sn, l_lo=-45, r_up=22 - arm * sn, r_lo=-45, bob=-abs(sn) * 26 * lift,
                        lean=lean, breathe=False)

        def lying(x, y, face="tired", blink=1.0, look=(0, 0)):
            ctx.save()
            ctx.translate(x, y)
            ctx.rotate(-math.pi / 2)
            draw_dex(ctx, 0, 430, 0.8, g_now, dict(base, face=face, blink=blink, look=look, mouth=0.5, shadow=False,
                                                   breathe=False, l_up=60, r_up=60, l_lo=0, r_lo=0, red=0.7), t)
            ctx.restore()

        def badge(label, y, col, k, size=110, w=720):
            ctx.save()
            ctx.translate(W / 2, y)
            ctx.rotate(-0.06)
            ctx.scale(k, k)
            rrect(ctx, -w / 2, -85, w, 170, 22, hexc(col), lw=9)
            text(ctx, label, 0, 0, size, "#ffffff", stroke=0, font="Anton")
            ctx.restore()

        def pop_in(L_, d=0.25, off=0.05):
            return ease_out_back(clamp((t - s(L_) + off) / d))

        ctx.save()
        if L == 0:      # COLD OPEN — the climax first
            self.chase(ctx, t, lerp(640, 870, clamp(t / 2.5)), sh=5, bar=False)
            ctx.restore()
            cap_y = 820
        elif L in (1, 2):  # freeze -> tape rewind (no reversed motion)
            tf = s(1)
            self.chase(ctx, tf, lerp(640, 870, clamp(tf / 2.5)), bar=False)
            ctx.restore()
            desaturate(ctx, 0.85)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.6, 0.0, 0.0, 0.18)
            ctx.fill()
            if L == 1:
                flash(ctx, 0.7 * (1 - (t - s(1)) / 0.12))
                badge("ALMOST DIED", 600, "#e8312f", ease_out_back(clamp((t - s(1) - 0.15) / 0.25)))
            else:
                vhs(ctx, t, 1.0)
        elif L in (3, 4, 5):
            r = self._ring(tl)
            if L == 3 or (L == 4 and t < s(4) + 0.35):
                ring = 1.0 if t >= r else 0.0
                slam = clamp((t - s(4)) / 0.15) if L == 4 else 0.0
                cam(lerp(1.0, 1.15, ease(clamp((t - s(3)) / 1.0))), 540, 930, 6 * ring + 14 * slam)
                bedroom(ctx, t)
                ctx.rectangle(0, 0, W, H)
                ctx.set_source_rgba(0.02, 0.02, 0.06, 0.55)
                ctx.fill()
                ctx.save()
                ctx.translate(540, 1080)
                ctx.scale(1, 1 - 0.35 * slam)
                ctx.translate(-540, -1080)
                alarm_clock(ctx, t, 540, 900, 1.25, "5:00" if t >= r else "4:59", ring * (1 - slam))
                ctx.restore()
                if L == 4:
                    slam_hand(ctx, t, slam, 540, 700 + 120 * slam)
                ctx.restore()
            elif L == 4:   # snoozing: back asleep for a beat
                cam(1.3, 600, 1060)
                bedroom(ctx, t)
                bed_scene(ctx, t, g_now, dict(base, face="tired", blink=1.0))
                bedroom_fx(ctx, t)
                ctx.restore()
                text(ctx, "Z", 380 + 30 * math.sin(t * 3), 820 - (t * 120) % 200, 120, "#ffffff", stroke=18)
            else:          # "No! You voted. Get up." — ring again, he's up and mad
                cam(1.25, 540, 1000, 6)
                bedroom(ctx, t)
                fl = math.sin(t * 25)
                draw_dex(ctx, 540, 1560, 1.0, g_now, dict(base, face="angry", l_up=60 + 30 * fl, l_lo=-80,
                                                          r_up=60 - 30 * fl, r_lo=-80, bob=-abs(fl) * 20), t)
                alarm_clock(ctx, t, 860, 1000, 0.35, "5:00", 1.0)
                draw_stink(ctx, 540, 900, 1.0, t, amount=0.8)
                bedroom_fx(ctx, t)
                ctx.restore()
        elif L == 6:
            cam(1.35, 540, 1150, 2)
            m = self.metres(t, tl)
            street_run(ctx, t, dawn=0.05, travel=t * 3)
            speed_lines(ctx, t, 0.5)
            draw_dex(ctx, 540, 1700, 0.95, g_now, run_pose(10, 0.65, 30, "sad", red=0.7), t)
            for i in range(4):
                yy = 1050 + ((t * 420 + i * 90) % 220)
                ctx.arc(420 + i * 80, yy, 9, 0, 2 * math.pi)
                ctx.set_source_rgba(0.55, 0.8, 1.0, 0.9)
                ctx.fill()
            ctx.restore()
            distance_bar(ctx, m)
            cap_y = 760
        elif L == 7:
            pp = p(7, t)
            if pp < 0.45:  # stops, looks back
                k = ease(clamp((t - s(7)) / 0.4))
                cam(lerp(1.45, 1.8, k), 540, 1030)
                street_run(ctx, t, dawn=0.05, travel=s(7) * 3)
                draw_dex(ctx, 540, 1700, 0.95, g_now, dict(base, face="scared", look=(-1, -0.2), red=0.6,
                                                           breathe=False), t)
                ctx.restore()
                ctx.rectangle(0, 0, W, H)
                ctx.set_source_rgba(0, 0, 0, 0.35 * k)
                ctx.fill()
                cap_y = 1500
            else:          # the dog
                k = ease_out_back(clamp((pp - 0.45) / 0.15))
                rays(ctx, t, c1="#3a0a0a", c2="#6a1414")
                ctx.restore()
                ctx.save()
                ctx.translate(math.sin(t * 70) * 8, 0)
                draw_dog(ctx, 540, 2050 + (1 - k) * 300, 2.3, t, "angry")
                ctx.restore()
                cap_y = 520
        elif L == 8:
            self.chase(ctx, t, self.metres(t, tl), dog_dist=0.25 * p(8, t), sh=6)
            ctx.restore()
            cap_y = 760
        elif L == 9:
            cam(1.2, 560, 1500)
            street_run(ctx, t, dawn=0.5, travel=s(9) * 3)
            lying(560, 1720, blink=0.0, look=(0.4, -1))
            draw_dog(ctx, 760, 1560, 0.62, t, "happy")
            hearts(ctx, t, 760, 1200, 5, 0.8)
            ctx.restore()
            distance_bar(ctx, 1000)
            badge("1 KM DONE", 620, "#1fa85a", pop_in(9))
            cap_y = 1000
        elif L in (10, 11):  # mirror POV in harsh daylight
            if L == 10:
                z = lerp(1.0, 1.25, ease(p(10, t)))
                face = "tired" if p(10, t) < 0.7 else "shock"
            else:
                z = lerp(1.6, 1.9, ease(p(11, t)))
                face = "shock"
            cam(z, 540, 1000 if L == 10 else 930, 0 if L == 10 else 4)
            bathroom(ctx, t)
            draw_dex(ctx, 540, 1640, 1.0, g_now, dict(base, face=face, look=(0, 0)), t)
            draw_stink(ctx, 540, 980, 1.0, t, amount=stink)
            ctx.restore()
            mirror_frame(ctx, t)
            if L == 11:
                crime_tape(ctx, t, clamp((t - s(11) - 0.2) / 0.7))
                cap_y = 1500
        elif L in (12, 13):
            kitchen(ctx, t)
            op = ease(clamp((t - s(12) - 0.3) / 0.5)) if L == 12 else 1.0
            fridge(ctx, t, open_p=op, x=600, y=1060, s=1.0)
            ctx.restore()
            draw_dex(ctx, 170, 1900, 0.75, g_now, dict(base, face="shock" if L == 13 else "tired"), t)
            if L == 13:
                pp = p(13, t)
                from glowup.hud import tag
                tag(ctx, "40 CANS", 300, 360, 420, 640, clamp(pp / 0.2), "#3ee07a", size=60)
                tag(ctx, "1 LEMON", 860, 1760, 790, 1600, clamp((pp - 0.45) / 0.2), "#ffd23f", size=60)
            cap_y = 1450
        elif L == 14:
            kitchen(ctx, t)
            sink_pour(ctx, t, p(14, t), y=1200)
            ctx.restore()
            badge("GOODBYE", 520, "#e8312f", pop_in(14, off=-0.3), size=100, w=560)
            cap_y = 1620
        elif L == 15:
            cam(1.05, 540, 1000)
            kitchen(ctx, t)
            frying_pan(ctx, t, 540, 1180, 1.0, done=p(15, t))
            ctx.restore()
            draw_dex(ctx, 860, 1980, 0.7, g_now, dict(base, face="happy" if mouth < 0.1 else "determined",
                                                      l_up=150, l_lo=-160), t)
            cap_y = 640
        elif L == 16:
            cam(1.0, 540, 960)
            bathroom(ctx, t, light=0.5)
            draw_dex(ctx, 540, 2200, 1.6, 0.05, dict(base, face="happy" if mouth < 0.1 else "smug", breathe=False), t)
            for k in range(26):  # water streaks
                x = (k * 83) % W
                y = (t * 1400 + k * 211) % (H + 200) - 200
                ctx.new_path()
                ctx.move_to(x, y)
                ctx.line_to(x - 10, y + 120)
                ctx.set_source_rgba(0.7, 0.9, 1, 0.55)
                ctx.set_line_width(6)
                ctx.stroke()
            draw_stink(ctx, 540, 1150, 1.6, t, amount=max(0, 1 - p(16, t) * 1.5), flies=0)
            steam_fog(ctx, t, 0.6 + 0.4 * p(16, t))
            music_notes(ctx, t, 760, 900)
            ctx.restore()
            from glowup.hud import tag
            tag(ctx, "STINK -75%", 300, 520, 420, 820, clamp((p(16, t) - 0.35) / 0.2), "#3ee07a", size=60)
            cap_y = 1500
        elif L == 17:
            pp = p(17, t)
            mess = lerp(1.0, 0.3, pp)
            from glowup.rooms import FLOOR_CANS
            bedroom(ctx, t, mess=mess, cans_left=int(len(FLOOR_CANS) * (1 - pp)), day_light=0.4 * pp)
            for k in range(3):  # zipping Dex with ghost copies
                tt = t - k * 0.04
                x = 540 + 330 * math.sin(tt * 11)
                ctx.push_group()
                draw_dex(ctx, x, 1560, 0.95, g_now, dict(base, face="determined", l_up=90 + 40 * math.sin(tt * 20),
                                                         r_up=90 - 40 * math.sin(tt * 20), l_lo=-30, r_lo=-30,
                                                         breathe=False), tt)
                ctx.pop_group_to_source()
                ctx.paint_with_alpha(1.0 if k == 0 else 0.35 / k)
            bedroom_fx(ctx, t, mess=mess, day_light=0.4 * pp)
            ctx.restore()
            timelapse(ctx, t)
            cap_y = 1450
        elif L == 18:
            cam(1.1, 540, 1000)
            bedroom(ctx, t, mess=0.3, cans_left=0, day_light=0.5)
            draw_dex(ctx, 540, 1560, 1.0, g_now, dict(base, face="happy" if mouth < 0.1 else "determined", r_up=150,
                                                      r_lo=-160), t)
            draw_stink(ctx, 540, 900, 1.0, t, amount=stink, flies=1)
            bedroom_fx(ctx, t, mess=0.3, day_light=0.5)
            ctx.restore()
            pay = s(18) + (e(18) - s(18)) * 0.4
            glow = GLOW_START + (GLOW_END - GLOW_START) * ease(clamp((t - pay) / 0.6))
            if t > pay:
                kk = ease_out_back(clamp((t - pay) / 0.3))
                ctx.save()
                ctx.translate(800, 560)
                ctx.scale(kk, kk)
                text(ctx, "+6%", 0, 0, 150, "#3ee07a", stroke=24)
                ctx.restore()
        elif L == 19:
            glow = GLOW_END
            bedroom(ctx, t, mess=0.3, cans_left=0, day_light=0.5)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.05, 0.03, 0.1, 0.7)
            ctx.fill()
            ctx.restore()
            story_card(ctx, t, clamp((t - s(19) + 0.1) / 0.3), ["morning 10K w/ babe", "easy pace lol <3"], y=700)
            hud_alpha = 0.0
            cap_y = 1300
        elif L == 20:
            glow = GLOW_END
            rays(ctx, t, c1="#5a0f1a", c2="#8a1f2a")
            ctx.restore()
            draw_dex(ctx, 540, 2250, 1.85, g_now, dict(base, face="shock", red=0.5), t)
            k = pop_in(20)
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
            k = pop_in(21, d=0.3)
            ctx.save()
            ctx.translate(W / 2, 330)
            ctx.scale(k, k)
            text(ctx, "WHAT'S", 0, -60, 110, "#ffffff", stroke=22)
            text(ctx, "TOMORROW?", 0, 60, 120, "#ffd23f", stroke=22)
            ctx.restore()
            a_t, b_t = self._ab(tl)
            ab_cards(ctx, t, clamp((t - a_t) / 0.3), clamp((t - b_t) / 0.3), a=("NO SUGAR", "24 HOURS", "nosugar"),
                     b=("FIX THIS", "FACE", "skincare"), y=830)
            draw_dex(ctx, 450, 1830, 0.42, g_now, dict(base, face="determined" if L == 21 else "smug", l_up=95,
                                                       l_lo=-125, r_up=95, r_lo=-125), t)
            draw_dog(ctx, 680, 1830, 0.3, t, "happy")
            if L == 22:
                kb = pop_in(22, d=0.3, off=0)
                ctx.save()
                ctx.translate(W / 2, 1250)
                ctx.rotate(-0.04)
                ctx.scale(kb, kb)
                rrect(ctx, -400, -70, 800, 140, 26, hexc("#e8312f"), lw=8)
                text(ctx, "COMMENT A OR B", 0, 4, 84, "#ffffff", stroke=0, font="Anton")
                ctx.restore()
            hud_alpha = 1 - clamp((t - s(21) + 0.05) / 0.2)
            cap_y = 1410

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
    out = os.path.join(os.path.dirname(os.path.dirname(HERE)), "output", "glowup", "day02")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        ensure_fonts()
        tl = Timeline(EPISODE)
        times = [0.0] + [tl.s(i) + (tl.e(i) - tl.s(i)) * 0.6 for i in range(len(EPISODE.lines))]
        times += [tl.s(7) + (tl.e(7) - tl.s(7)) * 0.2, tl.s(4) + 0.1]
        print(build(EPISODE, out, preview=times))
    else:
        build(EPISODE, out)
