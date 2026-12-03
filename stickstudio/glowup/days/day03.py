"""DAY 3 — viewers voted B: fix this face.
Cold open: green face mask + his own dog barking at him -> freeze -> rewind -> 4 steps -> before/after -> vote."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from glowup.toon import draw_dex, draw_stink, hexc, clamp, lerp  # noqa: E402
from glowup.rooms import bedroom, bedroom_fx, grain, rays, rrect, W, H  # noqa: E402
from glowup.hud import (hud, caption, ab_cards, watermark, flash, text, ease, ease_out_back, vhs,  # noqa: E402
                        desaturate, hook_header, phone_msg, tag)
from glowup.props import draw_dog  # noqa: E402
from glowup.sets2 import (bathroom, mirror_frame, crime_tape, steam_fog, big_x, dish_soap, cleanser,  # noqa: E402
                          pillowcase, washing_machine, tip_icon)

DAY = 3
G0, G1 = 0.06, 0.22          # rig glow before / after today's skincare
GLOW_START, GLOW_END = 9, 14
DAYS_LEFT = 28


class Day:
    slug = "glowup_day03"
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
    cuts = set(range(2, 24)) - {4, 6, 7, 9, 12, 16, 18}

    lines = [
        dict(text="You voted: fix this face.", gap=0.0),                                               # 0
        dict(text="My own dog didn't recognise me.", gap=0.05),                                        # 1
        dict(text="Twenty eight days till her wedding. From the start.",
             cap="28 days till her wedding. From the start.", gap=0.2),                                # 2
        dict(text="Step one: stop touching your face.", gap=0.15),                                     # 3
        dict(text="Forty seven times... before nine A.M.", cap="47 times... before 9 AM.", gap=0.1),   # 4
        dict(text="Step two: wash it properly.", gap=0.15),                                            # 5
        dict(text="Not with dish soap, Dex.", gap=0.05),                                               # 6
        dict(text="Foam. Everywhere.", gap=0.1),                                                       # 7
        dict(text="Step three: my pillowcase.", gap=0.15),                                             # 8
        dict(text="It was... alive.", gap=0.1),                                                        # 9
        dict(text="Washed. On hot.", gap=0.1),                                                         # 10
        dict(text="Step four: the face mask.", gap=0.15),                                              # 11
        dict(text="Which is when my dog walked in.", gap=0.1),                                         # 12
        dict(text="Ten minutes later.", cap="10 minutes later.", gap=0.4),                             # 13
        dict(text="Moisturiser. Sunscreen. Water. Sleep.", gap=0.15),                                  # 14
        dict(text="Then the pimple on my nose... begged me to pop it.", gap=0.15),                     # 15
        dict(text="I said no.", gap=0.1),                                                              # 16
        dict(text="Results. Day three.", cap="Results: day 3.", gap=0.3),                              # 17
        dict(text="Still a crime scene... but a cleaner one.", gap=0.1),                               # 18
        dict(text="Glow up: fourteen percent!", cap="Glow up: 14 percent!", gap=0.2),                  # 19
        dict(text="Then Jess texted me.", gap=0.3),                                                    # 20
        dict(text="She's watching.", gap=0.9),                                                         # 21
        dict(text="Tomorrow. A: the barber... or B: the gym.", gap=0.4),                               # 22
        dict(text="Comment A or B!", gap=0.1),                                                         # 23
    ]

    colors = {"VOTED:": "#ffd23f", "FIX": "#ff9a3c", "THIS": "#ff9a3c", "FACE.": "#ff9a3c", "DOG": "#ff4b4b",
              "RECOGNISE": "#ff4b4b", "ME.": "#ff4b4b", "28": "#ffd23f", "WEDDING.": "#ff4b8a", "START.": "#c08aff",
              "STOP": "#ff4b4b", "TOUCHING": "#ff4b4b", "47": "#ff4b4b", "TIMES...": "#ff4b4b", "9": "#ffd23f",
              "AM.": "#ffd23f", "WASH": "#5aa0ff", "PROPERLY.": "#5aa0ff", "DISH": "#ffd23f", "SOAP,": "#ffd23f",
              "DEX.": "#ff4b4b", "FOAM.": "#5aa0ff", "EVERYWHERE.": "#5aa0ff", "PILLOWCASE.": "#c8a85a",
              "ALIVE.": "#3ee07a", "HOT.": "#ff4b4b", "MASK.": "#3ee07a", "WALKED": "#ff4b4b", "10": "#ffd23f",
              "MOISTURISER.": "#ff9ac0", "SUNSCREEN.": "#ffb02e", "WATER.": "#5aa0ff", "SLEEP.": "#c08aff",
              "PIMPLE": "#ff4b4b", "POP": "#ff4b4b", "NO.": "#3ee07a", "RESULTS:": "#3ee07a", "3.": "#3ee07a",
              "CRIME": "#ff4b4b", "SCENE...": "#ff4b4b", "CLEANER": "#3ee07a", "14": "#3ee07a", "PERCENT!": "#3ee07a",
              "JESS": "#ff4b8a", "WATCHING.": "#ff4b4b", "A:": "#5aa0ff", "BARBER...": "#5aa0ff", "B:": "#ff9a3c",
              "GYM.": "#ff9a3c", "A": "#5aa0ff", "B!": "#ff9a3c"}

    # ---------------------------------------------------------------- timing helpers
    def _ab(self, tl):
        a, b = tl.s(22), tl.e(22)
        return a + (b - a) * 0.12, a + (b - a) * 0.6

    def _touches(self, tl):
        a, b = tl.s(3) + 0.3, tl.e(3)
        return [a + k * 0.55 for k in range(int((b - a) / 0.55) + 1)]

    # ---------------------------------------------------------------- sound
    def sfx(self, tl):
        s, e = tl.s, tl.e
        ev = [(0.0, "bark", 1.0), (0.05, "whooshbig", 0.6), (0.6, "bark", 1.0), (0.0, "growl", 0.6),
              (s(1), "scratch", 0.9), (s(1) + 0.02, "hit", 0.6), (s(2) - 0.05, "rewind", 0.8)]
        for k in self._touches(tl):
            ev += [(k + 0.25, "buzz", 0.6), (k + 0.25, "pop", 0.5)]
        ev += [(s(4), "stamp", 0.8), (s(5), "glass", 0.4), (s(6), "buzz", 0.9), (s(6) + 0.5, "ding", 0.6),
               (s(7), "zip", 0.5), (s(8), "dun", 0.6), (s(9), "heartbeat", 0.8), (s(9) + 0.3, "creak", 0.6),
               (s(10), "waves", 0.6), (s(10) + 0.2, "engine", 0.25), (s(11), "pop", 0.6), (s(12) + 0.5, "growl", 0.9),
               (s(12) + 0.9, "bark", 1.0), (s(13), "accordion", 0.5), (s(15), "heartbeat", 0.7),
               (s(16), "stamp", 0.8), (s(17) - 0.1, "riser", 0.5), (s(17) + 0.4, "reveal", 0.7),
               (e(19) - 0.6, "ding", 0.9), (e(19) - 0.3, "chaching", 0.6), (s(20), "buzz", 0.7), (s(20) + 0.6, "pop", 0.6),
               (s(20) + 1.2, "pop", 0.6), (s(21), "dun", 0.9), (s(22) - 0.1, "whooshbig", 0.7)]
        for k in range(4):
            ev.append((s(14) + (e(14) - s(14)) * k / 4, "pop", 0.8))
        a_t, b_t = self._ab(tl)
        ev += [(a_t, "pop", 0.9), (b_t, "pop", 0.9), (s(23), "stamp", 0.8)]
        return ev

    # ---------------------------------------------------------------- picture
    def draw(self, ctx, t, tl):
        s, e, p = tl.s, tl.e, tl.p
        L = tl.line_at(t)
        mouth = tl.mouth(t)
        glow = GLOW_START
        hud_alpha = 1.0
        cap_y = 1250
        g_now = G0 if L < 17 else G1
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

        def masked_dog_scene(tt, mood="angry", dog_in=1.0):
            bathroom(ctx, tt, light=0.7)
            draw_dex(ctx, 420, 1700, 0.95, g_now, dict(base, face="shock", mask=1.0, mouth=0.6, l_up=110, l_lo=-60,
                                                       r_up=110, r_lo=-60), tt)
            draw_dog(ctx, lerp(1300, 860, dog_in), 1720, 0.62, tt, mood, run=0.0)

        ctx.save()
        if L == 0:
            cam(1.3, 640, 1330, 6)
            masked_dog_scene(t)
            ctx.restore()
            cap_y = 1280
        elif L in (1, 2):
            cam(1.3, 640, 1330)
            masked_dog_scene(s(1))
            ctx.restore()
            desaturate(ctx, 0.85)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.6, 0.0, 0.0, 0.16)
            ctx.fill()
            if L == 1:
                flash(ctx, 0.7 * (1 - (t - s(1)) / 0.12))
                badge("WHO ARE YOU?!", 620, "#e8312f", ease_out_back(clamp((t - s(1) - 0.15) / 0.25)))
            else:
                vhs(ctx, t, 1.0)
        elif L in (3, 4):
            cam(1.4, 540, 960)
            bedroom(ctx, t, mess=0.3, cans_left=0, day_light=0.5)
            if L == 3:
                ph = ((t - s(3) - 0.3) % 0.55) / 0.55 if t > s(3) + 0.3 else 0
                u = math.sin(math.pi * ph) if t > s(3) + 0.3 else 0
                pose = dict(base, face="tired", r_up=12 + 140 * u, r_lo=8 - 172 * u)
            else:
                pose = dict(base, face="sad", r_up=152, r_lo=-172, look=(0.4, 0.3))
            draw_dex(ctx, 540, 1560, 1.0, g_now, pose, t)
            draw_stink(ctx, 540, 900, 1.0, t, amount=0.25, flies=1)
            bedroom_fx(ctx, t, mess=0.3, day_light=0.5)
            ctx.restore()
            if L == 3:
                hits = [k for k in self._touches(tl) if k + 0.2 <= t < k + 0.5]
                if hits:
                    big_x(ctx, clamp((t - hits[0] - 0.2) / 0.12), y=850, s=0.75)
            else:
                k = pop_in(4)
                ctx.save()
                ctx.translate(W / 2, 560)
                ctx.rotate(-0.06)
                ctx.scale(k, k)
                text(ctx, "x47", 0, 0, 240, "#ff4b4b", stroke=36)
                ctx.restore()
        elif L in (5, 6, 7, 11, 18):
            # mirror POV
            foam = 1.0 if L == 7 else 0.0
            mask = ease(clamp((t - s(11)) / (e(11) - s(11)))) if L == 11 else 0.0
            if L == 18:
                cam(1.55, 540, 930)
            else:
                cam(1.3, 540, 960)
            bathroom(ctx, t)
            scrub = math.sin(t * 18) if L == 7 else 0
            pose = dict(base, face="happy" if L == 7 and mouth < 0.1 else ("shock" if L == 6 else "tired"),
                        foam=foam, mask=mask)
            if L == 7:
                pose.update(l_up=150 + 10 * scrub, l_lo=-170, r_up=150 - 10 * scrub, r_lo=-170)
            if L in (5, 6):
                pose.update(r_up=40, r_lo=-90)
            draw_dex(ctx, 540, 1640, 1.0, g_now, pose, t)
            if L == 7:
                steam_fog(ctx, t, 0.4)
            ctx.restore()
            mirror_frame(ctx, t)
            if L in (5, 6):
                dish_soap(ctx, 780, 1000, 1.1, -0.15)
                if L == 6:
                    big_x(ctx, clamp((t - s(6)) / 0.15), x=780, y=1000, s=0.55)
                    if t > s(6) + 0.55:
                        k = ease_out_back(clamp((t - s(6) - 0.55) / 0.25))
                        ctx.save()
                        ctx.translate(300, 1060)
                        ctx.scale(k, k)
                        cleanser(ctx, 0, 0, 1.1)
                        ctx.restore()
            if L == 18:
                crime_tape(ctx, t, 1.0)
                ctx.save()  # one tape peeled away
                ctx.translate(W / 2, 1240)
                ctx.rotate(0.18)
                ctx.rectangle(-900, -80, 1800, 160)
                ctx.restore()
            cap_y = 1250
        elif L in (8, 9):
            rays(ctx, t, c1="#2a2a1a", c2="#3a3a24") if L == 8 else rays(ctx, t, c1="#1a2a1a", c2="#2a4a24")
            ctx.restore()
            pillowcase(ctx, t, y=900, alive=0.0 if L == 8 else 1.0)
            if L == 9:
                tag(ctx, "LAST WASHED:\n???", 760, 420, 600, 700, clamp((t - s(9) - 0.2) / 0.2), "#ff4b4b", size=56)
            cap_y = 1300
        elif L == 10:
            rays(ctx, t, c1="#1d3a5a", c2="#2a5080")
            ctx.restore()
            washing_machine(ctx, t, y=900, contents="#b8a878")
            badge("90°C", 320, "#e8312f", pop_in(10), size=90, w=300)
            cap_y = 1300
        elif L == 12:
            pp = p(12, t)
            masked_dog_scene(t, mood="happy" if pp < 0.55 else "angry", dog_in=ease(clamp(pp / 0.4)))
            ctx.restore()
            cap_y = 900
        elif L == 13:
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(*hexc("#3fa7d6"))
            ctx.fill()
            rays(ctx, t, c1="#3fa7d6", c2="#58bde6")
            ctx.restore()
            k = pop_in(13)
            ctx.save()
            ctx.translate(W / 2, 860)
            ctx.rotate(-0.04)
            ctx.scale(k, k)
            text(ctx, "10 MINUTES", 0, -80, 140, "#ffd23f", stroke=26)
            text(ctx, "LATER...", 0, 80, 140, "#ffffff", stroke=26)
            ctx.restore()
            cap_y = 99999
        elif L == 14:
            q = min(3, int((t - s(14)) / max(1e-6, (e(14) - s(14)) / 4)))
            cols = [("#ff9ac0", "#ffb8d4"), ("#ffb02e", "#ffc860"), ("#3f7fd6", "#5a9ae6"), ("#5a3fa0", "#7a5ac0")]
            rays(ctx, t, c1=cols[q][0], c2=cols[q][1])
            ctx.restore()
            kq = ease_out_back(clamp((t - s(14) - q * (e(14) - s(14)) / 4) / 0.2))
            ctx.save()
            ctx.translate(W / 2, 760)
            ctx.scale(kq, kq)
            tip_icon(ctx, ["moist", "sun", "water", "sleep"][q], 0, 0, 1.6)
            ctx.restore()
            draw_dex(ctx, 540, 1900, 0.62, g_now, dict(base, face="happy" if mouth < 0.1 else "determined",
                                                       r_up=150, r_lo=-160), t)
            cap_y = 1250
        elif L in (15, 16):
            if L == 15:
                z = lerp(2.2, 3.6, ease(p(15, t)))
                cam(z, 562, 1035)
                bathroom(ctx, t)
                draw_dex(ctx, 540, 1640, 1.0, g_now, dict(base, face="scared", breathe=False), t)
                pulse = 0.5 + 0.5 * math.sin(t * 10)
                ctx.arc(562, 1035, 40 + 10 * pulse, 0, 2 * math.pi)
                ctx.set_source_rgba(1, 0.2, 0.2, 0.25 + 0.2 * pulse)
                ctx.fill()
                ctx.restore()
                if p(15, t) > 0.5:
                    text(ctx, "pop me...", 720, 560, 70, "#ffffff", stroke=12, font="Bangers")
                cap_y = 1300
            else:
                cam(1.35, 540, 960)
                bathroom(ctx, t)
                draw_dex(ctx, 540, 1640, 1.0, g_now, dict(base, face="determined" if mouth < 0.1 else "angry",
                                                          l_up=40, l_lo=-125, r_up=40, r_lo=-125), t)
                ctx.restore()
                mirror_frame(ctx, t)
                badge("NO.", 500, "#1fa85a", pop_in(16), size=120, w=320)
        elif L == 17:
            sw = W / 2 * ease(clamp((t - s(17)) / 0.7))
            for side, gg, lab in ((0, G0, "BEFORE"), (1, G1, "AFTER")):
                ctx.save()
                ctx.rectangle(0 if side == 0 else sw, 0, sw if side == 0 else W - sw, H) if False else None
                if side == 0:
                    ctx.rectangle(sw, 0, W - sw, H)
                else:
                    ctx.rectangle(0, 0, sw, H)
                ctx.clip()
                cam(1.4, 540, 940)
                bathroom(ctx, t)
                draw_dex(ctx, 540, 1640, 1.0, gg, dict(base, face="tired" if side == 0 else "happy",
                                                       breathe=False), t)
                if side == 0:
                    draw_stink(ctx, 540, 980, 1.0, t, amount=0.6)
                ctx.restore()
            ctx.restore()
            ctx.rectangle(sw - 6, 0, 12, H)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill()
            text(ctx, "AFTER", 260, 420, 90, "#3ee07a", stroke=18)
            text(ctx, "BEFORE", 820, 420, 90, "#ff4b4b", stroke=18)
            cap_y = 1250
        elif L == 19:
            cam(1.1, 540, 1000)
            bedroom(ctx, t, mess=0.2, cans_left=0, day_light=0.6)
            draw_dex(ctx, 540, 1560, 1.0, g_now, dict(base, face="happy" if mouth < 0.1 else "determined", r_up=150,
                                                      r_lo=-160), t)
            draw_dog(ctx, 850, 1600, 0.5, t, "happy")
            bedroom_fx(ctx, t, mess=0.2, day_light=0.6)
            ctx.restore()
            pay = s(19) + (e(19) - s(19)) * 0.4
            glow = GLOW_START + (GLOW_END - GLOW_START) * ease(clamp((t - pay) / 0.6))
            if t > pay:
                kk = ease_out_back(clamp((t - pay) / 0.3))
                ctx.save()
                ctx.translate(800, 560)
                ctx.scale(kk, kk)
                text(ctx, "+5%", 0, 0, 150, "#3ee07a", stroke=24)
                ctx.restore()
        elif L == 20:
            glow = GLOW_END
            bedroom(ctx, t, mess=0.2, cans_left=0, day_light=0.6)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.05, 0.03, 0.1, 0.7)
            ctx.fill()
            ctx.restore()
            phone_msg(ctx, t, [("heard you're\n'glowing up' lol", True, clamp((t - s(20) - 0.4) / 0.25)),
                               ("see you in 28 days ;)", True, clamp((t - s(20) - 1.0) / 0.25))],
                      p=clamp((t - s(20) + 0.1) / 0.3), y=720)
            hud_alpha = 0.0
            cap_y = 1300
        elif L == 21:
            glow = GLOW_END
            rays(ctx, t, c1="#5a0f1a", c2="#8a1f2a")
            ctx.restore()
            k = clamp((t - s(21)) / 1.2)
            draw_dex(ctx, 540, lerp(2250, 2400, k), lerp(1.85, 2.1, k), g_now, dict(base, face="determined", red=0.3),
                     t)
            cap_y = 600
        else:
            glow = GLOW_END
            rays(ctx, t, cy=H * 0.45)
            ctx.restore()
            k = pop_in(22, d=0.3)
            ctx.save()
            ctx.translate(W / 2, 330)
            ctx.scale(k, k)
            text(ctx, "WHAT'S", 0, -60, 110, "#ffffff", stroke=22)
            text(ctx, "TOMORROW?", 0, 60, 120, "#ffd23f", stroke=22)
            ctx.restore()
            a_t, b_t = self._ab(tl)
            ab_cards(ctx, t, clamp((t - a_t) / 0.3), clamp((t - b_t) / 0.3), a=("THE", "BARBER", "scissors"),
                     b=("THE", "GYM", "dumbbell"), y=830)
            draw_dex(ctx, 450, 1830, 0.42, g_now, dict(base, face="determined" if L == 22 else "smug", l_up=95,
                                                       l_lo=-125, r_up=95, r_lo=-125), t)
            draw_dog(ctx, 680, 1830, 0.3, t, "happy")
            if L == 23:
                cap_y = 99999
                kb = pop_in(23, d=0.3, off=0)
                ctx.save()
                ctx.translate(W / 2, 1250)
                ctx.rotate(-0.04)
                ctx.scale(kb, kb)
                rrect(ctx, -400, -70, 800, 140, 26, hexc("#e8312f"), lw=8)
                text(ctx, "COMMENT A OR B", 0, 4, 84, "#ffffff", stroke=0, font="Anton")
                ctx.restore()
            hud_alpha = 1 - clamp((t - s(22) + 0.05) / 0.2)
            cap_y = 1410 if L == 22 else 99999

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
    out = os.path.join(os.path.dirname(os.path.dirname(HERE)), "output", "glowup", "day03")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        ensure_fonts()
        tl = Timeline(EPISODE)
        times = [0.0] + [tl.s(i) + (tl.e(i) - tl.s(i)) * 0.65 for i in range(len(EPISODE.lines))]
        print(build(EPISODE, out, preview=times))
    else:
        build(EPISODE, out)
