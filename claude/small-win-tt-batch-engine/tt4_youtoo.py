"""TikTok revamp 4: 'You Too' (20s). Look: Terracotta Diner and Teal, flat cartoon adults, vertical cringe meter."""
import math
import numpy as np
import cairo
from tt_common import *

TERRA, TERRA2 = (0.78, 0.33, 0.24), (0.55, 0.20, 0.16)
TEAL, CREAMY, INK, YEL = (0.10, 0.50, 0.52), (0.99, 0.94, 0.84), (0.12, 0.07, 0.07), (1.0, 0.82, 0.25)
HOOK = "He said enjoy. I said you too."
SCENES = [("WAITER", "ENJOY YOUR MEAL!"), ("CASHIER", "HAVE A GOOD ONE!"), ("PHARMACIST", "FEEL BETTER!"), ("DOORMAN", "SAFE TRAVELS!")]


def bg(c, t, floor=True):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, *TERRA); g.add_color_stop_rgb(1, *TERRA2)
    c.set_source(g); c.rectangle(0, 0, VW, VH); c.fill()
    c.set_source_rgba(1, 1, 1, 0.06)
    for i in range(6):
        c.arc(((i * 230 + t * 90) % 1400) - 150, 400 + (i % 3) * 300, 160, 0, 2 * math.pi); c.fill()
    if floor:
        c.set_source_rgb(*TEAL); c.rectangle(0, 1180, VW, 220); c.fill()


def bubble(c, s, x, y, col=CREAMY, tcol=INK, size=54, tail_left=True):
    w = txt_width(c, s, size, "Anton") + 70
    rrect(c, x - w / 2, y - 80, w, 120, 36); c.set_source_rgb(*col); c.fill()
    c.move_to(x - 30, y + 38); c.line_to(x - 60 if tail_left else x + 60, y + 90); c.line_to(x + 10, y + 38); c.close_path(); c.fill()
    txt(c, s, x, y, size, tcol, "Anton", "c")


def meter(c, level):
    rrect(c, 930, 420, 70, 700, 35); c.set_source_rgba(0, 0, 0, 0.45); c.fill()
    h = 640 * clamp(level)
    rrect(c, 940, 1110 - h, 50, max(10, h), 25); c.set_source_rgb(*mix(YEL, (1, 0.1, 0.1), clamp(level))); c.fill()


def draw_frame(c, t):
    bg(c, t)
    if t < 2.0:
        k = back(e(t, 0, 0.3))
        figure(c, 300, 1230, 1.0, shirt=(0.95, 0.95, 0.95), arm=t * 8)  # waiter (white shirt)
        figure(c, 700, 1230, 1.05, shirt=TEAL, arm=t * 3, face="grin")
        bubble(c, "ENJOY YOUR MEAL!", 380, 560, size=50)
        if t > 0.7:
            kk = back(e(t, 0.7, 1.0))
            c.save(); c.translate(0, lerp(120, 0, kk)); bubble(c, "YOU TOO!", 700, 760, YEL, INK, 84, False); c.restore()
        txt(c, "YOU DID IT", VW / 2, 360, 96, WHITE, "Anton", "c", stroke=INK, sw=14) if False else None
        txt(c, "YOU DID", VW / 2, 340, 100, WHITE, "Anton", "c", stroke=INK, sw=14)
        txt(c, "IT AGAIN.", VW / 2, 450, 100, YEL, "Anton", "c", stroke=INK, sw=14)
        meter(c, 0.1 + 0.2 * e(t, 0.7, 1.2))
        flash(c, t, 0.7, WHITE, 0.15, 0.6)
    elif t < 8.0:  # replay + record scratch
        lt = t - 2.0
        bg(c, t)
        figure(c, 700, 1230, 1.05, shirt=TEAL, face="grin", arm=t * 3)
        sc = 1 + 0.12 * math.sin(lt * 18) * (1 - e(lt, 0, 1.0))
        c.save(); c.translate(540, 560); c.scale(sc, sc)
        txt(c, "YOU TOO!", 0, 0, 170, YEL, "Anton", "c", stroke=INK, sw=18)
        c.restore()
        txt(c, "HE MEANT THE FOOD.", VW / 2, 670, 62, WHITE, "Anton", "c", stroke=INK, sw=12)
        meter(c, 0.2 + 0.5 * e(lt, 0.5, 5.5))
    elif t < 14.0:
        lt = t - 8.0
        i = min(3, int(lt / 1.5))
        li = lt - i * 1.5
        who, line = SCENES[i]
        figure(c, 270, 1230, 0.95, shirt=((0.9, 0.9, 0.95), (0.5, 0.2, 0.2), (0.9, 0.9, 0.2), (0.2, 0.2, 0.5))[i], arm=t * 6)
        figure(c, 700, 1230, 1.05, shirt=TEAL, face="grin", arm=t * 3)
        bubble(c, line, 400, 560, size=50)
        if li > 0.5:
            kk = back(e(li, 0.5, 0.8))
            c.save(); c.translate(0, lerp(100, 0, kk)); bubble(c, "YOU TOO!", 700, 780, YEL, INK, 80, False); c.restore()
        txt(c, who, VW / 2, 400, 80, WHITE, "Anton", "c", stroke=INK, sw=12)
        meter(c, 0.7 + 0.08 * (i + 1) + 0.03 * math.sin(t * 20))
        if li < 0.12:
            flash(c, t, 8 + i * 1.5, WHITE, 0.12, 0.35)
    elif t < 18.0:
        lt = t - 14.0
        bg(c, t, floor=False)
        meter(c, 1.0)
        c.save(); c.translate(540 + 7 * math.sin(t * 50) * (lt < 1.6), 1000)
        figure(c, 0, 400, 1.2, shirt=TEAL, hands_face=True); c.restore()
        txt(c, "METER MAXED.", VW / 2, 420, 100, WHITE, "Anton", "c", stroke=INK, sw=14)
        txt(c, "NO REGRETS.", VW / 2, 540, 100, YEL, "Anton", "c", stroke=INK, sw=14) if lt > 1.5 else None
        if lt > 1.5:
            txt(c, "(JUST ONE.)", VW / 2, 1280, 70, INK, "Anton", "c") if False else None
    else:  # loop back to the waiter
        k = back(e(t, 18.0, 18.4))
        figure(c, 300, 1230, 1.0, shirt=(0.95, 0.95, 0.95), arm=t * 8)
        figure(c, 700, 1230, 1.05, shirt=TEAL, face="grin", arm=t * 3)
        bubble(c, "ENJOY YOUR MEAL!", 380, 560, size=50)
        txt(c, "DON'T SAY IT.", VW / 2, 400, 100, YEL, "Anton", "c", stroke=INK, sw=14)
        follow_pill(c, "FOLLOW FOR MORE", 1250, INK)
        flash(c, t, 18.0, YEL, 0.2, 0.4)


def audio(out):
    buf = np.zeros(N)
    bpm = 118.0; beat = 60 / bpm
    prog = [(48, [60, 64, 67]), (53, [60, 65, 69]), (55, [62, 67, 71]), (48, [60, 64, 67])]
    for b in range(int(DUR / beat)):
        t = b * beat
        root, ch = prog[(b // 4) % 4]
        place(buf, tone(root - 12 + (12 if b % 2 else 0), beat * 0.4, "pluck", 1.0, 0.12), t)
        place(buf, tone(ch[(b // 2) % 3], beat * 0.35, "marimba", 0.7, 0.12), t + beat * 0.5)
    place(buf, thud(1.0), 0.0)
    place(buf, tone(72, 0.2, "marimba", 1.0, 0.1), 0.7)
    place(buf, sweep(1200, 120, 0.5, 1.0), 2.0)  # record scratch
    for i in range(4):
        place(buf, thud(0.9), 8 + i * 1.5 + 0.5)
        place(buf, tone(60 + i * 2, 0.15, "marimba", 1.0, 0.1), 8 + i * 1.5 + 0.5)
    place(buf, sweep(200, 1500, 1.5, 0.6), 14.0)
    place(buf, thud(1.3), 15.6)
    place(buf, tone(84, 0.4, "marimba", 1.0, 0.2), 18.0)
    wv, sr = gen_hook("youtoo4", HOOK, "The waiter told me to enjoy my meal, and I looked him dead in the eye and said you too, and then I just wanted to disappear into the floor.",
                      "am_fenrir", "bf_isabella", 0.41)
    add_voice(buf, wv, sr, 0.05)
    finish_audio(buf, out)


def cover(c):
    bg(c, 0, floor=False)
    # wide low-angle: floor strip, figure small and low, text bottom
    c.set_source_rgb(*TEAL); c.rectangle(0, 900, VW, 520); c.fill()
    figure(c, 540, 1100, 1.3, shirt=(0.95, 0.95, 0.95), face="grin")
    bubble(c, "ENJOY!", 330, 420, size=110)
    txt(c, "DON'T.", VW / 2, 1320, 190, YEL, "Anton", "c", stroke=INK, sw=20)


if __name__ == "__main__":
    render("you-too-waiter", draw_frame, audio, cover)
