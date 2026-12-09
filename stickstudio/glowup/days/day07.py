"""DAY 7 — 3rd-person nature-documentary narrator. Formula: Day 1 vs today hook -> context -> 'Previously' recap ->
plank-off vs Tyler (always a silhouette) -> anime power-up -> Tyler collapses -> gym erupts -> +7% ->
twist: 'be my best man?' -> vote. Front view only."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from glowup.toon import draw_dex, draw_stink, silhouette, hexc, clamp, lerp  # noqa: E402
from glowup.rooms import bedroom, grain, rays, rrect, street, W, H  # noqa: E402
from glowup.hud import (hud, caption, ab_cards, watermark, flash, text, ease, ease_out_back, hook_header,  # noqa: E402
                        invite_card, day_stamp)
from glowup.props import draw_dog  # noqa: E402
from glowup.sets2 import bathroom, gym  # noqa: E402
from glowup.sets3 import (barbershop, sparkles, mall, silhouette_of, aura, confetti, timer_badge)  # noqa: E402
from glowup.front_actions import pushup_front  # noqa: E402

DAY = 7
DAYS_LEFT = 24
GLOW_START, GLOW_END = 36, 43
FRESH = dict(hair="fade", shave=1.0, unibrow=False)
NEW = dict(FRESH, outfit="fresh")
G_NOW = 0.5
RECAP = [(1, 0.0, {}, "THE START", 0, "bedroom"),
         (2, 0.03, {}, "5 AM RUN", 3, "street"),
         (3, 0.12, dict(mask=1.0), "SKINCARE", 9, "bathroom"),
         (4, 0.24, {}, "THE GYM", 14, "gym"),
         (5, 0.27, FRESH, "THE BARBER", 19, "barber"),
         (6, 0.42, NEW, "NEW CLOTHES", 27, "mall")]
BEAT = 0.5
MORPH = 2.6
TYLER_RIM = (1.0, 0.25, 0.3)


class Day:
    slug = "glowup_day07"
    voice = "en-GB-RyanNeural"          # deadpan nature-documentary narrator
    rate = "+18%"
    pitch = "-2Hz"
    tempo = 1.0
    gap = 0.05
    lead_in = 0.0
    tail = 1.2
    music_gain = 0.2
    bpm = 128
    cap_words = 2
    cuts = {2, 4, 6, 7, 9, 10, 11, 12}

    lines = [
        dict(text="Day seven. Twenty four days until his ex's wedding.",
             cap="Day 7. 24 days until his ex's wedding.", gap=0.0),                                  # 0
        dict(text="She invited him as a joke.", gap=0.1),                                              # 1
        dict(text="You voted: ignore Tyler and train.", gap=MORPH + 0.25),                            # 2
        dict(text="Forty seven texts. Left on read.", cap="47 texts. Left on read.", gap=0.1),                             # 3
        dict(text="Instead: a plank. Alone.", gap=0.2),                                                # 4
        dict(text="Minute five. Dex can't feel his arms.", gap=0.1),                                   # 5
        dict(text="Minute twelve. Dex enters another dimension.", gap=0.2),                            # 6
        dict(text="Then Tyler walked in... and challenged him.", gap=0.2),                             # 7
        dict(text="Minute thirteen... Tyler collapses.", gap=0.2),                                     # 8
        dict(text="The gym goes insane.", gap=0.1),                                                    # 9
        dict(text="Glow up: forty three percent.", cap="Glow up: 43 percent.", gap=0.25),              # 10
        dict(text="Then Tyler shakes his hand... and asks him to be his best man.", gap=0.25),         # 11
        dict(text="A: say yes. B: say no. Comment.", gap=0.8),                                         # 12
    ]

    colors = {"7.": "#ffd23f", "DEX": "#5aa0ff", "24": "#ffd23f", "EX'S": "#ff4b4b", "WEDDING.": "#ff4b8a",
              "JOKE.": "#ff4b4b", "PREVIOUSLY.": "#c08aff", "VOTED:": "#ffd23f", "MEET": "#ff4b4b",
              "TYLER.": "#ff4b4b", "FIANCÉ.": "#ff4b8a", "TRAINER.": "#ff4b4b", "TYLER": "#ff4b4b",
              "PLANK-OFF.": "#ffd23f", "ONE.": "#ffd23f", "FIVE.": "#ff9a3c", "ARMS.": "#ff9a3c",
              "TWELVE.": "#ffd23f", "DIMENSION.": "#ffd23f", "THIRTEEN...": "#ffd23f", "COLLAPSES.": "#ff4b4b", "PLANK-OFF.": "#ffd23f", "UNTIL": "#ffd23f",
              "INSANE.": "#3ee07a", "IGNORE": "#ff9a3c", "TRAIN.": "#3ee07a", "47": "#ff4b4b", "READ.": "#5aa0ff", "ALONE.": "#3ee07a", "CHALLENGED": "#ff4b4b", "WALKED": "#ff4b4b", "YES.": "#3ee07a", "COMMENT.": "#ffd23f", "43": "#3ee07a", "PERCENT.": "#3ee07a", "BEST": "#ff4b8a", "MAN.": "#ff4b8a",
              "A:": "#3ee07a", "YES...": "#3ee07a", "B:": "#ff4b4b", "NO.": "#ff4b4b", "COMMENT": "#ffd23f",
              "A": "#3ee07a", "B.": "#ff4b4b"}

    def _recap0(self, tl):
        return tl.e(2) + 0.05

    def _ab(self, tl):
        a, b = tl.s(12), tl.e(12)
        return a + (b - a) * 0.1, a + (b - a) * 0.38

    def _morph0(self, tl):
        return tl.e(1) + 0.15

    def sfx(self, tl):
        s, e = tl.s, tl.e
        m0 = self._morph0(tl)
        ev = [(0.0, "whooshbig", 0.6), (0.05, "reveal", 0.5), (s(1), "scratch", 0.6),
              (m0 - 0.05, "riser", 0.7), (m0 + MORPH * 0.6, "swish", 0.8), (m0 + MORPH * 0.6, "pop", 0.6),
              (m0 + MORPH * 0.78, "swish", 0.8), (m0 + MORPH * 0.78, "pop", 0.6), (m0 + MORPH, "reveal", 0.7),
              (s(2) + 0.6, "buzz", 0.8), (s(2) + 1.1, "buzz", 0.8), (s(3), "buzz", 0.6), (s(3) + 0.3, "buzz", 0.6),
              (s(3) + 1.2, "pop", 0.7), (s(4), "tick", 0.6), (s(5), "heartbeat", 0.8),
              (s(6) - 0.4, "riser", 0.9), (s(6), "whooshbig", 0.9), (s(6) + 0.2, "surge", 0.6), (s(6) + 0.4, "boom", 0.5),
              (s(7), "dun", 0.8), (s(7) + 1.0, "stamp", 0.9), (s(8) + 0.9, "hit", 1.0), (s(8) + 0.95, "crash", 0.4),
              (s(9), "chaching", 0.6), (s(9) + 0.1, "reveal", 0.8), (s(9) + 0.3, "bark", 0.9),
              (e(10) - 0.5, "ding", 0.9), (s(11) + (e(11) - s(11)) * 0.42, "dun", 1.0),
              (s(11) + (e(11) - s(11)) * 0.42 + 0.05, "scratch", 0.6), (s(12) - 0.1, "whooshbig", 0.7)]
        a_t, b_t = self._ab(tl)
        ev += [(a_t, "pop", 0.9), (b_t, "pop", 0.9), (e(12) - 0.3, "stamp", 0.8)]
        return ev

    # ---------------------------------------------------------------- picture
    def draw(self, ctx, t, tl):
        s, e, p = tl.s, tl.e, tl.p
        L0 = tl.line_at(t)
        L = {0: 0, 1: 1, 2: "phone", 3: "phone", 4: "solo", 5: "solo", 6: 7, 7: "tyler_in", 8: 8, 9: 9, 10: 10,
             11: 11, 12: 12}[L0]
        if L0 == 1 and t >= self._morph0(tl):
            L = "morph"
        _s, _e, _p = s, e, p
        OLD2NEW = {7: 6, 4: 7}
        s = lambda i: _s(OLD2NEW.get(i, i))            # noqa: E731
        e = lambda i: _e(OLD2NEW.get(i, i))            # noqa: E731
        p = lambda i, tt: _p(OLD2NEW.get(i, i), tt)    # noqa: E731
        mouth = 0.0            # Dex doesn't talk any more: the narrator does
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

        def split(after, before, sw):
            for side, (g, look, scene, face) in ((1, before), (0, after)):
                ctx.save()
                ctx.rectangle(0, 0, sw, H) if side == 0 else ctx.rectangle(sw, 0, W - sw, H)
                ctx.clip()
                scene_bg(scene, t)
                cx = 270 if side == 0 else 810
                draw_dex(ctx, cx, 1680, 0.82, g, dict(base, face=face, **look), t)
                if side == 1:
                    draw_stink(ctx, cx, 1680 - 640 * 0.82, 0.82, t)
                else:
                    sparkles(ctx, t, [(cx - 170, 1000), (cx + 160, 1080)], 0.7)
                ctx.restore()
            ctx.rectangle(sw - 6, 0, 12, H)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill()
            text(ctx, f"DAY {DAY}", 270, 850, 110, "#3ee07a", stroke=20)
            text(ctx, "DAY 1", 810, 850, 110, "#ff4b4b", stroke=20)

        def tyler(x, y, sc, pose=None):
            silhouette(ctx, x, y, sc, 1.0, dict(dict(face="smug", breathe=False), **(pose or {})), t, rim=TYLER_RIM)

        def plank_pair(dex_down, ty_down, shake=0.0, dex_red=0.4, dex_face="strain", ty_fall=0.0):
            gym(ctx, t)
            ctx.new_path()
            ctx.move_to(100, 1240)
            ctx.line_to(980, 1240)
            ctx.line_to(1180, 1940)
            ctx.line_to(-100, 1940)
            ctx.close_path()
            ctx.set_source_rgba(*hexc("#2f80ff"))
            ctx.fill()
            jx = math.sin(t * 55) * shake
            pushup_front(ctx, t, G_NOW, dex_down, face=dex_face, red=dex_red, bg=False, look=NEW, cx=290 + jx,
                         sc=0.58)
            silhouette_of(ctx, lambda: pushup_front(ctx, t, 1.0, min(1.0, ty_down + ty_fall), face="smug", red=0.0,
                                                    bg=False, look=dict(FRESH, outfit="fresh"), cx=790,
                                                    sc=0.62 - 0.05 * ty_fall), rim=TYLER_RIM)
            text(ctx, "DEX", 290, 1180, 70, "#5aa0ff", stroke=14)
            text(ctx, "TYLER", 790, 1180, 70, "#ff4b4b", stroke=14)

        ctx.save()
        if L == 0:
            ctx.restore()
            ctx.save()
            split((G_NOW, NEW, "gym", "smug"), (0.0, {}, "bedroom", "tired"), W / 2)
            cap_y = 720
        elif L == "morph":   # silent, continuous Day 1 -> Day 7 transformation (no stop-go)
            m = ease(clamp((t - self._morph0(tl)) / MORPH))
            g = lerp(0.0, G_NOW, m)
            look = dict(hair="mop" if m < 0.6 else "fade", shave=1.0 if m >= 0.6 else 0.0, unibrow=m < 0.6,
                        outfit="hoodie" if m < 0.78 else "fresh")
            rays(ctx, t, c1="#1a1440", c2="#2a2260")
            ctx.restore()
            ctx.save()
            cam(1.15, 540, 1150)
            draw_dex(ctx, 540, 1720, 1.0, g, dict(base, face="tired" if m < 0.5 else "smug", breathe=False, **look), t)
            draw_stink(ctx, 540, 1720 - 640, 1.0, t, amount=max(0, 1 - m * 2.5), flies=3 if m < 0.3 else 0)
            ctx.restore()
            ctx.save()
            for th in (0.6, 0.78):  # quick flash on each big jump (haircut, new clothes)
                flash(ctx, 0.6 * clamp(1 - abs(m - th) / 0.04))
            day = 1 + int(m * 6.999)
            text(ctx, f"DAY {day}", W / 2, 560, 170, "#ffffff", stroke=30)
            glow = int(lerp(0, GLOW_START, m))
            cap_y = 99999
        elif L == "phone":
            from glowup.hud import phone_msg
            gym(ctx, t)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0.05, 0.03, 0.1, 0.7)
            ctx.fill()
            ctx.restore()
            ctx.save()
            ts = _s(2)
            phone_msg(ctx, t, [("bro we need to talk", True, clamp((t - ts - 0.4) / 0.2)),
                               ("bro??", True, clamp((t - ts - 0.9) / 0.2)),
                               ("BRO PLEASE", True, clamp((t - ts - 1.4) / 0.2))],
                      p=clamp((t - ts + 0.1) / 0.3), y=720, name="Tyler", avatar="#2f80ff")
            if t > ts + 1.6:
                text(ctx, "Read", 800, 1120, 44, "#8a8a96", stroke=0, font="Anton")
            if L0 == 3:
                badge("47 UNREAD", 1060, "#e8312f", ease_out_back(clamp((t - _s(3) - 0.2) / 0.25)), size=100, w=560)
            hud_alpha = 0.0
            cap_y = 1300
        elif L == "solo":
            ctx.restore()
            ctx.save()
            jx = math.sin(t * 55) * (10 if L0 == 5 else 0)
            ctx.translate(jx, 0)
            pushup_front(ctx, t, G_NOW, 0.1 + (0.1 * abs(math.sin(t * 9)) if L0 == 5 else 0.0),
                         face="determined" if L0 == 4 else "strain", red=0.2 if L0 == 4 else 0.9, look=NEW)
            ctx.restore()
            ctx.save()
            timer_badge(ctx, 60 * ease(clamp((t - _s(4)) / 0.8)) if L0 == 4 else lerp(60, 300, ease(clamp((t - _s(5)) / 0.6))),
                        y=330)
            cap_y = 1300
        elif L == "tyler_in":
            ctx.restore()
            ctx.save()
            plank_pair(0.1, 0.1, dex_face="angry", dex_red=0.3)
            badge("PLANK-OFF", 560, "#e8312f", ease_out_back(clamp((t - _s(7) - 1.0) / 0.25)), size=120, w=620)
            cap_y = 900
        elif L == 1:
            rays(ctx, t, c1="#3a1030", c2="#5a1a48")
            ctx.restore()
            ctx.save()
            invite_card(ctx, t, flip=clamp((t - s(1) - 0.3) * 3), scale=0.85, y=820)
        elif L == 2:
            r0 = self._recap0(tl)
            if t < r0:
                rays(ctx, t, c1="#2a1a5a", c2="#3a2a7a")
                ctx.restore()
                ctx.save()
                text(ctx, "PREVIOUSLY", W / 2, 900, 150, "#c08aff", stroke=28)
            else:
                k = min(len(RECAP) - 1, int((t - r0) / BEAT))
                day, g, look, label, meter, scene = RECAP[k]
                tt = t - r0 - k * BEAT
                cam(1.25 + 0.08 * tt, 540, 1000)
                scene_bg(scene, t)
                draw_dex(ctx, 540, 1560, 1.0, g, dict(base, face=["tired", "scared", "happy", "strain", "smug",
                                                                  "smug"][k], **look), t)
                if k == 0:
                    draw_stink(ctx, 540, 900, 1.0, t)
                ctx.restore()
                ctx.save()
                day_stamp(ctx, day, clamp(tt / 0.2), y=560)
                badge(label, 760, "#15151c", ease_out_back(clamp((tt - 0.05) / 0.2)), size=90, w=600, rot=0.04)
                glow = meter
            cap_y = 99999 if t > self._recap0(tl) else 1300
        elif L == 3:
            cam(lerp(1.0, 1.12, ease(p(3, t))), 540, 1150)
            gym(ctx, t)
            k = ease(clamp((t - s(3) - 0.8) / 0.6))
            tyler(lerp(1300, 760, k), 1900, 1.25, dict(l_up=40, l_lo=-120, r_up=40, r_lo=-120))
            draw_dex(ctx, 330, 1880, 0.8, G_NOW, dict(base, face="scared" if k > 0.5 else "determined",
                                                      look=(1, -0.6), **NEW), t)
            if k > 0.9:
                rrect(ctx, 700, 1270, 200, 80, 12, hexc("#ffffff"), lw=5)
                text(ctx, "TYLER", 800, 1310, 48, "#15151c", stroke=0, font="Anton")
            ctx.restore()
            ctx.save()
            cap_y = 640
        elif L in (4, 5, 6):
            ctx.restore()
            ctx.save()
            if L == 4:
                plank_pair(0.1, 0.1, dex_face="determined", dex_red=0.1)
                badge("PLANK-OFF", 560, "#e8312f", pop_in(4, off=-0.7), size=120, w=620)
            elif L == 5:
                plank_pair(0.12, 0.1, dex_face="determined", dex_red=0.2)
                timer_badge(ctx, 60 * ease(clamp((t - s(5)) / 0.6)), y=560)
            else:
                wob = 0.1 + 0.1 * abs(math.sin(t * 9))
                plank_pair(wob, 0.12, shake=10, dex_red=0.9, dex_face="strain")
                timer_badge(ctx, lerp(60, 300, ease(clamp((t - s(6)) / 0.6))), y=560)
            cap_y = 900
        elif L == 7:
            k = ease(clamp((t - s(7)) / 0.5))
            rays(ctx, t * 3, c1="#1a0a2a", c2="#3a1a4a")
            ctx.restore()
            ctx.save()
            ctx.translate(math.sin(t * 70) * 6 * k, math.cos(t * 53) * 6 * k)
            aura(ctx, t, 540, 1200, 1.2, k)
            pushup_front(ctx, t, G_NOW, 0.12, face="angry", red=0.2, bg=False, look=NEW)
            Y = lerp(1660, 1930, 0.12)
            hy = Y - 621 * 1.45
            for dx in (-87, 87):  # glowing eyes
                ex, ey = 540 + dx, hy - 12
                gg = __import__("cairo").RadialGradient(ex, ey, 2, ex, ey, 80)
                gg.add_color_stop_rgba(0, 1, 1, 1, 1.0 * k)
                gg.add_color_stop_rgba(0.3, 0.6, 0.95, 1, 0.8 * k)
                gg.add_color_stop_rgba(1, 0.4, 0.8, 1, 0)
                ctx.arc(ex, ey, 80, 0, 2 * math.pi)
                ctx.set_source(gg)
                ctx.fill()
            ctx.restore()
            ctx.save()
            timer_badge(ctx, lerp(300, 720, ease(clamp((t - s(7)) / 0.6))), y=440, col="#ffd23f")
            flash(ctx, 0.35 * (0.5 + 0.5 * math.sin(t * 25)) * k)
            cap_y = 1300
        elif L == 8:
            fall = ease(clamp((t - s(8) - 0.75) / 0.25))
            hit = s(8) + 0.95
            sh = 18 * max(0, 1 - (t - hit) / 0.4) if t > hit else 0
            ctx.restore()
            ctx.save()
            ctx.translate(math.sin(t * 61) * sh, math.cos(t * 47) * sh)
            plank_pair(0.1, 0.1, dex_red=0.6, dex_face="determined", ty_fall=fall)
            ctx.restore()
            ctx.save()
            timer_badge(ctx, 780, y=560)
            if t > hit:
                badge("TYLER: OUT", 760, "#15151c", ease_out_back(clamp((t - hit) / 0.25)), size=110, w=640)
            cap_y = 1000
        elif L == 9:
            cam(1.05, 540, 1150, 4)
            gym(ctx, t)
            for i, x in enumerate((180, 900, 330, 750)):
                jump = abs(math.sin(t * 9 + i)) * 40
                silhouette(ctx, x, 1700 - jump, 0.8 if i < 2 else 0.7, 1.0,
                           dict(face="happy", l_up=150, l_lo=-150, r_up=150, r_lo=-150, breathe=False), t,
                           rim=(0.9, 0.3, 0.5))
            draw_dex(ctx, 540, 1820 - abs(math.sin(t * 8)) * 30, 0.95, G_NOW,
                     dict(base, face="happy", l_up=150, l_lo=-160, r_up=150, r_lo=-160, **NEW), t)
            draw_dog(ctx, 820, 1880 - abs(math.sin(t * 11)) * 60, 0.4, t, "happy")
            ctx.restore()
            ctx.save()
            confetti(ctx, t, s(9))
            cap_y = 640
        elif L == 10:
            rays(ctx, t, c1="#b8860b", c2="#e8b84a")
            cam(lerp(1.05, 1.2, ease(p(10, t))), 540, 1100)
            draw_dex(ctx, 540, 1700, 1.0, G_NOW, dict(base, face="smug", l_up=95, l_lo=-125, r_up=95, r_lo=-125,
                                                      **NEW), t)
            sparkles(ctx, t, [(330, 760), (760, 820), (380, 1250), (720, 1200)], 1.0)
            ctx.restore()
            ctx.save()
            pay = s(10) + (e(10) - s(10)) * 0.3
            glow = GLOW_START + (GLOW_END - GLOW_START) * ease(clamp((t - pay) / 0.6))
            if t > pay:
                kk = ease_out_back(clamp((t - pay) / 0.3))
                ctx.translate(810, 560)
                ctx.scale(kk, kk)
                text(ctx, "+7%", 0, 0, 160, "#3ee07a", stroke=26)
        elif L == 11:
            glow = GLOW_END
            twist = s(11) + (e(11) - s(11)) * 0.42
            if t < twist:   # handshake
                cam(1.1, 540, 1150)
                gym(ctx, t)
                pump = math.sin(t * 14) * 18
                tyler(760, 1880, 1.1, dict(hands={-1: (555, 1330 + pump)}))
                draw_dex(ctx, 320, 1880, 0.9, G_NOW, dict(base, face="tired", hands={1: (530, 1330 + pump)}, **NEW), t)
                from glowup.toon import _sk
                ctx.save()
                ctx.translate(545, 1335 + pump)
                rrect(ctx, -50, -36, 100, 72, 30, _sk(), lw=7)
                rrect(ctx, 0, -38, 56, 76, 28, (0.04, 0.03, 0.08, 1), lw=6)
                ctx.restore()
                ctx.restore()
                ctx.save()
                cap_y = 640
            else:           # the twist
                k = ease_out_back(clamp((t - twist) / 0.3))
                rays(ctx, t, c1="#5a0f1a", c2="#8a1f2a")
                ctx.restore()
                ctx.save()
                draw_dex(ctx, 540, 2250, 1.85, G_NOW, dict(base, face="shock", **NEW), t)
                badge("BEST MAN?!", 560, "#e8312f", k, size=140, w=720)
                flash(ctx, 0.7 * (1 - (t - twist) / 0.15))
                cap_y = 820
        else:
            glow = GLOW_END
            rays(ctx, t, cy=H * 0.45)
            ctx.restore()
            ctx.save()
            k = pop_in(12, d=0.3)
            ctx.translate(W / 2, 330)
            ctx.scale(k, k)
            text(ctx, "BEST MAN?", 0, 0, 130, "#ffd23f", stroke=24)
            ctx.restore()
            ctx.save()
            a_t, b_t = self._ab(tl)
            ab_cards(ctx, t, clamp((t - a_t) / 0.3), clamp((t - b_t) / 0.3), a=("SAY", "YES", "check"),
                     b=("SAY", "NO", "cross"), y=830)
            draw_dex(ctx, 450, 1830, 0.42, G_NOW, dict(base, face="scared", l_up=95, l_lo=-125, r_up=95,
                                                       r_lo=-125, **NEW), t)
            draw_dog(ctx, 680, 1830, 0.3, t, "happy")
            hud_alpha = 1 - clamp((t - s(12) + 0.05) / 0.2)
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
    out = os.path.join(os.path.dirname(os.path.dirname(HERE)), "output", "glowup", "day07")
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        ensure_fonts()
        tl = Timeline(EPISODE)
        r0 = EPISODE._recap0(tl)
        times = [0.0] + [tl.s(i) + (tl.e(i) - tl.s(i)) * 0.7 for i in range(len(EPISODE.lines))]
        times += [r0 + 5 * BEAT + 0.3, tl.s(8) + 1.2, tl.s(11) + 0.8]
        print(build(EPISODE, out, preview=sorted(times)))
    else:
        build(EPISODE, out)
