"""DAY 8 (v2) — vote A: Dex says YES to being Tyler's best man.
Story: the call (Tyler screams) -> Best Man Bootcamp schedule -> 6AM run in the suit -> groomsmen dance practice
(Dex is terrible, stomps Tyler's foot twice) -> hour three: Dex can DANCE -> +7% -> door opens: it's Jess ->
she doesn't recognise him -> vote. British documentary narrator, front view only, Tyler/Jess always silhouettes."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from glowup.toon import draw_dex, draw_stink, silhouette, hexc, clamp, lerp  # noqa: E402
from glowup.rooms import bedroom, grain, rays, rrect, rect, W, H  # noqa: E402
from glowup.hud import (hud, caption, ab_cards, watermark, flash, text, ease, ease_out_back, hook_header,  # noqa: E402
                        invite_card)
from glowup.props import street_run, speed_lines  # noqa: E402
import glowup.sets2  # noqa: E402,F401  (registers the talk icon)
from glowup.sets3 import sparkles, fitting_room, silhouette_of, confetti  # noqa: E402
from glowup.sets4 import phone_call, bubble, schedule_card, dance_studio, door, jess_figure, coffee_cup  # noqa: E402

DAY = 8
DAYS_LEFT = 23
GLOW_START, GLOW_END = 43, 50
G_NOW = 0.56
SUIT = dict(hair="fade", shave=1.0, unibrow=False, outfit="suit")
FRESH = dict(hair="fade", shave=1.0, unibrow=False, outfit="fresh")
MORPH = 2.4
TYLER_RIM = (1.0, 0.25, 0.3)
JESS_RIM = (1.0, 0.45, 0.75)


def _phone(ctx):
    rrect(ctx, -26, -48, 52, 96, 10, hexc("#1d1d24"), lw=5)


class Day:
    slug = "glowup_day08"
    voice = "en-GB-RyanNeural"
    rate = "+6%"
    pitch = "-2Hz"
    tempo = 1.0
    gap = 0.12
    lead_in = 0.0
    tail = 1.2
    music_gain = 0.12
    sfx_gain = 0.4      # user: sound effects way too loud -> SFX sit well under the narrator
    sfx_caps = {"gale": 0.25, "boom": 0.2, "crash": 0.2, "hit": 0.3, "thump": 0.25, "surge": 0.25, "riser": 0.25,
                "whooshbig": 0.25, "wind": 0.2, "stamp": 0.3, "fail": 0.25, "glass": 0.2, "creak": 0.35}
    lufs = -16
    bpm = 118
    cap_words = 2
    cuts = {2, 3, 5, 6, 7, 9, 10, 12, 13, 15, 16, 18}

    lines = [
        dict(text="Day eight. Twenty three days until his ex's wedding.",
             cap="Day 8. 23 days until his ex's wedding.", gap=0.0),                                  # 0
        dict(text="She invited him as a joke.", gap=MORPH + 0.2),                                      # 1
        dict(text="Then her fiancé, Tyler, asked Dex to be his best man.", cap="Then her fiance Tyler asked Dex "
             "to be his best man.", gap=0.25),                                                         # 2
        dict(text="You voted: yes. So Dex called him.", gap=0.6),                                      # 3
        dict(text="Dex said yes.", gap=0.5),                                                           # 4
        dict(text="Tyler screamed. For eleven seconds.", cap="Tyler screamed. For 11 seconds.",
             gap=1.0),                                                                                 # 5
        dict(text="Then he sent a schedule.", gap=1.1),                                                # 6
        dict(text="Six A M. Run with Tyler.", cap="6 AM. Run with Tyler.", gap=0.4),                   # 7
        dict(text="Dex wore the suit. Nobody told him not to.", gap=0.6),                              # 8
        dict(text="Six P M. Groomsmen dance practice.", cap="6 PM. Groomsmen dance practice.",
             gap=0.3),                                                                                 # 9
        dict(text="Dex danced like a dropped phone.", gap=0.9),                                        # 10
        dict(text="He stepped on Tyler's foot. Twice.", gap=0.9),                                      # 11
        dict(text="Hour three.", gap=0.4),                                                             # 12
        dict(text="Dex could dance.", gap=1.3),                                                        # 13
        dict(text="Confidence: up. Glow up: fifty percent.", cap="Confidence: up. Glow up: 50 percent.",
             gap=0.4),                                                                                 # 14
        dict(text="Then the door opened.", gap=0.6),                                                   # 15
        dict(text="It was Jess.", gap=0.8),                                                            # 16
        dict(text="She didn't recognise him.", gap=1.1),                                               # 17
        dict(text="A: say hi. B: keep dancing. Comment.", gap=0.9),                                    # 18
    ]

    colors = {"8.": "#ffd23f", "23": "#ffd23f", "EX'S": "#ff4b4b", "WEDDING.": "#ff4b8a", "JOKE.": "#ff4b4b",
              "TYLER,": "#ff4b4b", "TYLER": "#ff4b4b", "TYLER.": "#ff4b4b", "TYLER'S": "#ff4b4b",
              "BEST": "#ff4b8a", "MAN.": "#ff4b8a", "VOTED:": "#ffd23f", "YES.": "#3ee07a", "SCREAMED.": "#ff4b4b",
              "11": "#ffd23f", "SCHEDULE.": "#5aa0ff", "6": "#ffd23f", "AM.": "#ffd23f", "PM.": "#ffd23f",
              "SUIT.": "#3ee07a", "NOT": "#ff4b4b", "DANCE": "#ff4b8a", "PRACTICE.": "#ff4b8a",
              "DROPPED": "#ff9a3c", "PHONE.": "#ff9a3c", "FOOT.": "#ff4b4b", "TWICE.": "#ff4b4b",
              "THREE.": "#ffd23f", "DANCE.": "#3ee07a", "UP.": "#3ee07a", "50": "#3ee07a", "PERCENT.": "#3ee07a",
              "DOOR": "#ffd23f", "JESS.": "#ff4b8a", "RECOGNISE": "#ff4b8a", "A:": "#3ee07a", "HI.": "#3ee07a",
              "B:": "#ff9a3c", "DANCING.": "#ff9a3c", "COMMENT.": "#ffd23f"}

    def _morph0(self, tl):
        return tl.e(1) + 0.1

    def _ab(self, tl):
        a, b = tl.s(18), tl.e(18)
        return a + (b - a) * 0.08, a + (b - a) * 0.42

    def _stomps(self, tl):
        s, e = tl.s(11), tl.e(11)
        return s + (e - s) * 0.45, s + (e - s) * 0.85

    def sfx(self, tl):
        s, e = tl.s, tl.e
        m0 = self._morph0(tl)
        ev = [(0.0, "whooshbig", 0.6), (0.05, "reveal", 0.5), (s(1), "scratch", 0.6), (m0 - 0.05, "riser", 0.7)]
        for th in (0.55, 0.72, 0.9):
            ev += [(m0 + MORPH * th, "swish", 0.8), (m0 + MORPH * th, "pop", 0.6)]
        ev += [(m0 + MORPH, "reveal", 0.7), (s(2) + 0.2, "dun", 0.8), (e(2) - 0.4, "stamp", 0.9),
               (s(3) + 0.9, "buzz", 0.5), (s(3) + 1.6, "buzz", 0.5), (e(3) + 0.1, "buzz", 0.5),
               (s(4) + 0.5, "pop", 0.4), (e(4) + 0.05, "crickets", 0.7),
               (s(5) - 0.05, "gale", 1.0), (s(5), "boom", 0.6), (s(5) + 0.9, "wind", 0.8),
               (e(5) + 0.4, "ding", 0.6),
               (s(6) + 0.3, "buzz", 0.8), (s(6) + 0.7, "reveal", 0.7), (e(6) + 0.3, "gasp", 0.6),
               (s(7), "whistle", 0.6), (s(7) + 0.2, "run", 0.6), (s(8) + 0.3, "step", 0.5),
               (e(8) + 0.1, "dun", 0.7),
               (s(9), "jam", 0.5), (s(10) + 0.2, "crash", 0.5), (s(10) + 0.8, "boing", 0.7),
               (e(10) + 0.2, "fail", 0.6)]
        a1, a2 = self._stomps(tl)
        ev += [(a1, "hit", 1.0), (a1 + 0.05, "thump", 0.9), (a2, "hit", 1.0), (a2 + 0.05, "thump", 1.0),
               (s(12), "rewind", 0.6), (s(12) + 0.1, "tick", 0.6), (s(13) - 0.1, "riser", 0.8),
               (s(13) + 0.2, "surge", 0.9), (s(13) + 0.25, "reveal", 0.9), (e(13) + 0.3, "whoosh", 0.7),
               (e(13) + 0.6, "pop", 0.6), (s(14) + 0.8, "chaching", 0.6), (e(14) - 0.3, "ding", 0.9),
               (s(15), "creak", 1.0), (s(15) + 0.2, "heartbeat", 0.7), (s(16), "dun", 1.0),
               (s(16) + 0.7, "glass", 0.6), (s(17), "heartbeat", 0.9), (e(17) + 0.3, "gasp", 0.8),
               (s(18) - 0.1, "whooshbig", 0.7)]
        a_t, b_t = self._ab(tl)
        ev += [(a_t, "pop", 0.9), (b_t, "pop", 0.9), (e(18) - 0.3, "stamp", 0.8)]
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

        def since(L_):
            return t - s(L_)

        def tyler(x, y, sc, pose=None):
            silhouette(ctx, x, y, sc, 1.0, dict(dict(face="smug", breathe=False), **(pose or {})), t, rim=TYLER_RIM)

        def run_pose(freq, lift, arm, face, extra=None):
            sn = math.sin(t * freq)
            d = dict(base, face=face, l_leg=max(0, sn) * lift, r_leg=max(0, -sn) * lift,
                     l_up=22 + arm * sn, l_lo=-45, r_up=22 - arm * sn, r_lo=-45, bob=-abs(sn) * 26 * lift,
                     breathe=False)
            d.update(extra or {})
            return d

        def on_phone(x, y, sc, face, extra=None):
            d = dict(base, face=face, hands={1: (x + 120 * sc, y - 600 * sc)}, elbow="down",
                     hold=(1, _phone), **FRESH)
            d.update(extra or {})
            draw_dex(ctx, x, y, sc, G_NOW, d, t)
            ctx.save()   # phone pressed to the ear, drawn on top so it reads
            ctx.translate(x + 112 * sc, y - 590 * sc)
            ctx.rotate(0.25)
            ctx.scale(sc * 1.3, sc * 1.3)
            _phone(ctx)
            ctx.restore()

        def bad_dance(x, y, sc, k, face="shock"):
            a = t * 9
            return draw_dex(ctx, x, y, sc, G_NOW, dict(base, face=face, mouth=0.6, breathe=False,
                                                       l_up=40 + 110 * abs(math.sin(a)), l_lo=-90 * math.sin(a * 1.3),
                                                       r_up=150 * abs(math.cos(a * 0.8)), r_lo=70 * math.cos(a),
                                                       l_leg=max(0, math.sin(a * 0.7)) * 0.9,
                                                       r_leg=max(0, math.sin(a * 1.1 + 2)) * 0.6,
                                                       lean=0.25 * math.sin(a * 0.5) * k, **SUIT), t)

        ctx.save()
        if L == 0:   # HOOK: Day 8 vs Day 1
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
                        outfit="hoodie" if m < 0.72 else "fresh")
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
        elif L == 2:   # recap: Tyler shook his hand -> BEST MAN?!
            rays(ctx, t, c1="#2a0a14", c2="#45101f")
            cam(1.05, 540, 1150)
            draw_dex(ctx, 380, 1720, 0.95, G_NOW, dict(base, face="shock", **FRESH), t)
            tyler(720, 1720, 1.0, dict(l_up=40, l_lo=30))
            ctx.restore()
            ctx.save()
            k = ease_out_back(clamp((t - e(2) + 0.6) / 0.25))
            badge("BEST MAN?!", 640, "#ff4b8a", k, size=120, w=640)
        elif L in (3, 4):   # Dex calls Tyler
            bedroom(ctx, t, mess=0.0, cans_left=0, day_light=0.5)
            if L == 3 and since(3) < 1.4:
                phone_call(ctx, t, "Tyler", "calling", p=clamp(since(3) / 0.35), y=820)
            else:
                cam(1.25, 540, 1050)
                on_phone(540, 1720, 1.0, "scared" if L == 3 else "tired",
                         dict(mouth=0.35 if L == 4 and 0.4 < since(4) < 0.8 else 0.0))
                ctx.restore()
                ctx.save()
                if L == 4:
                    bubble(ctx, "...yes.", 760, 560, 64, clamp((since(4) - 0.4) / 0.2), tail=(-1, 1))
                text(ctx, "ring...", 820, 380, 60, "#ffffff", stroke=12) if L == 3 and (t * 2) % 1 < 0.6 else None
        elif L == 5:   # Tyler SCREAMS
            sh = 14
            rays(ctx, t, c1="#5a0f1a", c2="#a01f2a")
            cam(1.2, 540, 1050, sh=sh)
            ext = clamp(since(5) / 0.3)
            # Dex holds the phone as far away as possible, hair blown back
            draw_dex(ctx, 470, 1720, 1.0, G_NOW, dict(base, face="shock", breathe=False, lean=-0.12,
                                                      hands={1: (lerp(600, 920, ext), lerp(1100, 1000, ext))},
                                                      hold=(1, _phone), r_up=80, **FRESH), t)
            ctx.restore()
            ctx.save()
            for k in range(5):   # shockwave rings out of the phone
                rr = ((t * 2.2 + k * 0.2) % 1)
                ctx.arc(860, 860, 60 + rr * 520, 0, 2 * math.pi)
                ctx.set_source_rgba(1, 0.9, 0.3, 0.6 * (1 - rr))
                ctx.set_line_width(14)
                ctx.stroke()
            ctx.save()
            ctx.translate(math.sin(t * 70) * 10, math.cos(t * 53) * 8)
            bubble(ctx, "AAAAAAAAAA!!", 590, 470, 104, clamp(since(5) / 0.15), tail=(1, 1), col="#ffd23f")
            ctx.restore()
            timer = min(11, int(since(5) * 4))
            text(ctx, f"0:{timer:02d}", 540, 1160, 90, "#ffffff", stroke=18)
        elif L == 6:   # the schedule
            rays(ctx, t, c1="#0f1e3a", c2="#1a3060")
            schedule_card(ctx, t, clamp((since(6) - 0.4) / 0.4), y=820)
            hud_alpha = 0.0
            cap_y = 1420
        elif L in (7, 8):   # 6AM run — Dex in the full suit
            street_run(ctx, t, dawn=0.1, travel=t * 6)
            speed_lines(ctx, t, 0.5)
            tyler(330, 1820, 0.95, run_pose(13, 0.8, 30, "smug"))
            draw_dex(ctx, 720, 1820, 0.95, G_NOW, run_pose(11, 0.7, 25, "determined" if L == 7 else "smug",
                                                           dict(red=0.5, **SUIT)), t)
            if L == 7:
                ctx.save()
                k = ease_out_back(clamp(since(7) / 0.3))
                ctx.translate(W / 2, 620)
                ctx.scale(k, k)
                rrect(ctx, -230, -80, 460, 160, 30, hexc("#15151c"), lw=8)
                text(ctx, "6:00 AM", 0, 0, 110, "#ff4b4b", stroke=0, font="Anton")
                ctx.restore()
            else:
                bubble(ctx, "...why the suit?", 330, 640, 60, clamp((since(8) - 1.2) / 0.2), tail=(-1, 1))
                bubble(ctx, "it's formal.", 760, 860, 60, clamp((since(8) - 2.1) / 0.2), tail=(-1, 1))
        elif L in (9, 10, 11):   # dance practice: Dex is AWFUL
            dance_studio(ctx, t, 0.0)
            hud_alpha = 0.0 if L == 9 and since(9) < 0.5 else 1.0
            a1, a2 = self._stomps(tl)
            stomp = 0.0
            for at in (a1, a2):
                stomp = max(stomp, clamp(1 - abs(t - at) / 0.25))
            cam(1.0 + 0.12 * stomp, 540, 1300, sh=18 * stomp)
            if L == 9:   # demo by Tyler, Dex watching
                tyler(360, 1760, 0.9, dict(l_up=150 + 20 * math.sin(t * 8), l_lo=20, r_up=40, r_lo=-20,
                                          lean=0.15 * math.sin(t * 4)))
                draw_dex(ctx, 760, 1760, 0.9, G_NOW, dict(base, face="scared", **SUIT), t)
            else:
                tyler(330, 1760, 0.9, dict(face="shock", r_leg=0.9 * stomp, l_up=60, l_lo=30))
                bad_dance(720, 1760, 0.9, 1.0)
            ctx.restore()
            ctx.save()
            if L == 9:
                k = ease_out_back(clamp(since(9) / 0.3))
                ctx.save()
                ctx.translate(W / 2, 600)
                ctx.scale(k, k)
                rrect(ctx, -230, -80, 460, 160, 30, hexc("#15151c"), lw=8)
                text(ctx, "6:00 PM", 0, 0, 110, "#ff4b8a", stroke=0, font="Anton")
                ctx.restore()
            if L == 10:
                bubble(ctx, "5, 6, 7, 8!", 330, 680, 64, clamp((since(10) - 0.1) / 0.2), tail=(-1, 1))
            for i, at in enumerate((a1, a2)):
                if t > at:
                    k = ease_out_back(clamp((t - at) / 0.18))
                    bubble(ctx, "OW!" if i == 0 else "OWWW!!", 280 + i * 90, 560 + i * 170, 120 + i * 30, k,
                           tail=(1, 1), col="#ff4b4b", tcol="#ffffff")
                    if t - at < 0.2:
                        flash(ctx, 0.5 * (1 - (t - at) / 0.2), (1, 0.2, 0.2))
        elif L == 12:   # hour three (clock spins)
            dance_studio(ctx, t, 0.0)
            ctx.rectangle(0, 0, W, H)
            ctx.set_source_rgba(0, 0, 0, 0.55)
            ctx.fill()
            ctx.save()
            ctx.translate(W / 2, 820)
            ctx.arc(0, 0, 240, 0, 2 * math.pi)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill_preserve()
            ctx.set_source_rgb(0, 0, 0)
            ctx.set_line_width(14)
            ctx.stroke()
            for a, ln, w in ((since(12) * 30, 190, 10), (since(12) * 3, 120, 18)):
                ctx.move_to(0, 0)
                ctx.line_to(math.sin(a) * ln, -math.cos(a) * ln)
                ctx.set_line_width(w)
                ctx.stroke()
            ctx.restore()
            text(ctx, "3 HOURS LATER", W / 2, 470, 110, "#ffd23f", stroke=22)
            hud_alpha = 0.0
        elif L == 13:   # Dex CAN dance
            dance_studio(ctx, t, 1.0)
            z = lerp(1.25, 1.05, ease(clamp(since(13) / 1.2)))
            cam(z, 540, 1250)
            sp = since(13)
            if 0.2 < sp < 1.0:   # spin: squash horizontally
                ctx.save()
                ctx.translate(560, 0)
                ctx.scale(math.cos((sp - 0.2) / 0.8 * 2 * math.pi), 1)
                ctx.translate(-560, 0)
                draw_dex(ctx, 560, 1760, 0.95, G_NOW, dict(base, face="smug", l_up=100, r_up=100, **SUIT), t)
                ctx.restore()
            else:
                beat = math.sin(t * 7.8)
                draw_dex(ctx, 560, 1760, 0.95, G_NOW, dict(base, face="smug", breathe=False, l_up=150, l_lo=-20,
                                                           r_up=30 + 20 * beat, r_lo=-100, r_leg=max(0, beat) * 0.5,
                                                           lean=0.08 * beat, bob=-abs(beat) * 20, **SUIT), t)
            tyler(220, 1760, 0.75, dict(face="shock", hands={-1: (190, 1330), 1: (250, 1330)}))
            sparkles(ctx, t, [(380, 900), (760, 980), (420, 1350), (700, 1300)], 1.0)
            ctx.restore()
            ctx.save()
            if sp > 1.1:
                bubble(ctx, "*clap clap*", 230, 760, 58, clamp((sp - 1.1) / 0.2), tail=(-1, 1))
        elif L == 14:   # stat payoff
            rays(ctx, t, c1="#b8860b", c2="#e8b84a")
            cam(lerp(1.05, 1.2, ease(p(14, t))), 540, 1100)
            draw_dex(ctx, 540, 1700, 1.0, G_NOW, dict(base, face="smug", l_up=95, l_lo=-125, r_up=95, r_lo=-125,
                                                      **SUIT), t)
            sparkles(ctx, t, [(330, 760), (760, 820), (380, 1250), (720, 1200)], 1.0)
            ctx.restore()
            ctx.save()
            pay = s(14) + (e(14) - s(14)) * 0.4
            glow = GLOW_START + (GLOW_END - GLOW_START) * ease(clamp((t - pay) / 0.6))
            confetti(ctx, t, pay)
            if t > pay:
                kk = ease_out_back(clamp((t - pay) / 0.3))
                ctx.translate(810, 560)
                ctx.scale(kk, kk)
                text(ctx, "+7%", 0, 0, 160, "#3ee07a", stroke=26)
        elif L in (15, 16, 17):   # the door opens... it's Jess
            glow = GLOW_END
            dance_studio(ctx, t, 1.0 if L == 15 and since(15) < 0.3 else 0.0)
            op = ease(clamp((t - s(15)) / 0.8))
            if L == 15:
                cam(lerp(1.0, 1.25, ease(clamp(since(15) / 1.5))), 540, 1000)
                door(ctx, 540, 1240, op)
                draw_dex(ctx, 860, 1850, 0.8, G_NOW, dict(base, face="shock", l_up=150, l_lo=-20, **SUIT), t)
            else:
                z = 1.0 if L == 16 else lerp(1.1, 1.4, ease(clamp(since(17) / 1.5)))
                cam(z, 540, 1150 if L == 16 else 1050)
                door(ctx, 540, 1240, 1.0)
                silhouette_of(ctx, lambda: jess_figure(ctx, 540, 1240, 0.82, t), rim=JESS_RIM)
                drop = clamp((t - s(16) - 0.5) / 0.35)
                if L == 16:
                    coffee_cup(ctx, 700, lerp(880, 1200, drop ** 2), rot=drop * 2.4, s=0.8, spill=0)
                else:
                    coffee_cup(ctx, 720, 1225, rot=2.2, s=0.8, spill=1.0)
                draw_dex(ctx, 900, 1880, 0.75, G_NOW, dict(base, face="shock", breathe=False, l_up=150, l_lo=-20,
                                                           **SUIT), t)
            ctx.restore()
            ctx.save()
            if L == 16:
                text(ctx, "JESS", W / 2, 420, 150, "#ff4b8a", stroke=28)
            if L == 17:
                bubble(ctx, "...excuse me,", 440, 520, 64, clamp((since(17) - 0.2) / 0.2), tail=(1, 1))
                bubble(ctx, "who are YOU?", 560, 680, 80, clamp((since(17) - 0.9) / 0.2), tail=(1, 1),
                       col="#ff4b8a", tcol="#ffffff")
            if L == 15 and since(15) < 0.25:
                flash(ctx, 0.5)
        else:   # vote
            glow = GLOW_END
            rays(ctx, t, cy=H * 0.45)
            k = ease_out_back(clamp((t - s(18) + 0.05) / 0.3))
            ctx.save()
            ctx.translate(W / 2, 330)
            ctx.scale(k, k)
            text(ctx, "JESS IS HERE.", 0, 0, 120, "#ff4b8a", stroke=24)
            ctx.restore()
            a_t, b_t = self._ab(tl)
            ab_cards(ctx, t, clamp((t - a_t) / 0.3), clamp((t - b_t) / 0.3), a=("SAY", "HI", "talk"),
                     b=("KEEP", "DANCING", "music"), y=830)
            draw_dex(ctx, 540, 1830, 0.42, G_NOW, dict(base, face="scared", l_up=150, l_lo=-20, **SUIT), t)
            hud_alpha = 1 - clamp((t - s(18) + 0.05) / 0.2)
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
        times = [0.0] + [tl.s(i) + (tl.e(i) - tl.s(i)) * 0.7 for i in range(2, len(EPISODE.lines))]
        times += [tl.s(3) + 0.5, tl.e(5) + 0.5, EPISODE._stomps(tl)[1] + 0.1, tl.s(13) + 0.5, tl.e(16) + 0.3]
        print(build(EPISODE, out, preview=sorted(times)))
        print("duration", tl.e(len(EPISODE.lines) - 1))
    else:
        build(EPISODE, out)
