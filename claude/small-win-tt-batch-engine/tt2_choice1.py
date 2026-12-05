"""TikTok revamp 2: 'Your Last 1%' (20s). Look: Electric Cobalt and Lemon, three stacked choice cards."""
import math
import numpy as np
import cairo
from tt_common import *

COB, COB2 = (0.07, 0.16, 0.78), (0.03, 0.07, 0.45)
LEM, RED, NAVY = (1.0, 0.89, 0.23), (1.0, 0.25, 0.30), (0.02, 0.04, 0.2)
CARDS = [("BOARDING PASS", "Gate closes 9:40"), ("WHERE ARE YOU?", "3 missed calls"), ("URGENT: SIGN OFF", "Boss, 9:02 pm")]
HOOK = "One percent. Pick one thing."


def bg(c, t):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, *COB); g.add_color_stop_rgb(1, *COB2)
    c.set_source(g); c.rectangle(0, 0, VW, VH); c.fill()
    c.set_source_rgba(1, 0.89, 0.23, 0.07)
    for i in range(8):
        x = ((i * 190 + t * 160) % (VW + 300)) - 150
        c.arc(x, 220 + (i % 4) * 430, 120, 0, 2 * math.pi); c.fill()


def bat(c, pct, t, y=330):
    rrect(c, 330, y, 420, 84, 42); c.set_source_rgba(0, 0, 0, 0.5); c.fill()
    col = RED if pct <= 1 and int(t * 4) % 2 == 0 else LEM
    rrect(c, 350, y + 16, 22 + 3 * pct, 52, 24); c.set_source_rgb(*col); c.fill()
    txt(c, f"{pct}%", 640, y + 62, 56, WHITE, "Anton", "c")


def card(c, i, y, state, t, label_col=WHITE):
    """state: 0 idle, 1 chosen, 2 dimmed"""
    shake = 7 * math.sin(t * 38) if state == 2 else 0
    rrect(c, 80 + shake, y, 920, 190, 36)
    c.set_source_rgb(*(LEM if state == 1 else (0.98, 0.98, 1.0))); c.fill()
    if state == 2:
        c.set_source_rgba(0.03, 0.07, 0.45, 0.55); rrect(c, 80 + shake, y, 920, 190, 36); c.fill()
    txt(c, CARDS[i][0], 130 + shake, y + 90, 62, NAVY, "Anton", "l")
    txt(c, CARDS[i][1], 130 + shake, y + 156, 48, (0.22, 0.25, 0.5), "Inter", "l")


def draw_frame(c, t):
    bg(c, t)
    if t < 2.0:
        bat(c, 1, t)
        for i in range(3):
            k = back(e(t, 0.0 + i * 0.12, 0.4 + i * 0.12))
            c.save(); c.translate(lerp(900, 0, k), 0); card(c, i, 480 + i * 215, 0, t); c.restore()
        txt(c, "ONE MESSAGE.", VW / 2, 1230, 92, LEM, "Anton", "c", stroke=NAVY, sw=14)
        txt(c, "CHOOSE.", VW / 2, 1330, 92, WHITE, "Anton", "c", stroke=NAVY, sw=14)
        flash(c, t, 0.0, LEM, 0.15, 0.6)
    elif t < 14.0:
        seg = int((t - 2.0) / 4.0)  # 3 segments: thumb picks each card in turn
        lt = (t - 2.0) % 4.0
        pct = 1
        bat(c, pct, t)
        for i in range(3):
            st = 1 if (i == seg and lt > 1.2) else (2 if i != seg and lt > 1.2 else 0)
            card(c, i, 480 + i * 215, st, t)
        # thumb approaching the targeted card
        tx = lerp(1000, 900, e(lt, 0, 1.2)) + 18 * math.sin(t * 6)
        ty = lerp(1500, 480 + seg * 215 + 150, e(lt, 0, 1.2))
        c.set_source_rgb(0.86, 0.62, 0.48); rrect(c, tx - 50, ty - 30, 100, 300, 50); c.fill()
        verdict = ["BOARDING PASS?", "OR THE TEXT?", "OR WORK?"][seg]
        txt(c, verdict, VW / 2, 1250, 84, LEM, "Anton", "c", stroke=NAVY, sw=14)
        if 1.2 < lt < 1.35:
            flash(c, t, 2.0 + seg * 4 + 1.2, WHITE, 0.15, 0.5)
    elif t < 17.0:
        bat(c, 1, t)
        rrect(c, 80, 560, 920, 340, 40); c.set_source_rgb(0.98, 0.98, 1.0); c.fill()
        n = int(clamp((t - 14.2) / 1.2) * 3)
        txt(c, "omw"[:n], 130, 760, 150, NAVY, "Anton", "l")
        s = e(t, 16.2, 16.5)
        txt(c, "SENT", VW / 2, 1100, 120, LEM, "Anton", "c", a=s, stroke=NAVY, sw=14)
        txt(c, "AT 1%.", VW / 2, 1210, 120, WHITE, "Anton", "c", a=s, stroke=NAVY, sw=14)
    elif t < 18.5:
        k = e(t, 17.0, 17.6)
        c.set_source_rgb(0.01, 0.02, 0.1); c.rectangle(0, 0, VW, VH); c.fill()
        txt(c, "0%", VW / 2, 900, 300, (0.35, 0.4, 0.7), "Anton", "c")
        cx = lerp(1300, 540, back(k))
        c.set_source_rgb(0.9, 0.93, 1.0); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(cx, 1500); c.curve_to(cx - 100, 1250, cx + 100, 1100, cx, 1000); c.stroke()
    else:
        bat(c, 1, t)
        for i in range(3):
            card(c, i, 480 + i * 215, 0, t)
        txt(c, "WHAT'S YOURS?", VW / 2, 1195, 92, LEM, "Anton", "c", stroke=NAVY, sw=14)
        follow_pill(c, "FOLLOW FOR MORE", 1225, RED)
        flash(c, t, 18.5, LEM, 0.2, 0.5)


def audio(out):
    buf = np.zeros(N)
    bpm = 132.0; beat = 60 / bpm
    arp = [57, 64, 69, 72, 69, 64, 60, 67, 72, 76, 72, 67]
    for b in range(int(17.0 / (beat / 2))):
        t = b * beat / 2
        place(buf, tone(arp[b % len(arp)], beat * 0.4, "square", 0.55, 0.09), t)
        if b % 2 == 0:
            place(buf, thud(0.55), t)
    for k in range(3):
        place(buf, tone(88, 0.3, "square", 1.0, 0.1), 2.0 + 4 * k + 1.2)
        place(buf, click(3000, 1.0), 2.0 + 4 * k + 1.2)
        place(buf, whoosh(0.3, 0.7), 2.0 + 4 * k)
    place(buf, tone(88, 0.12, "square", 1.2, 0.06), 0.0)
    place(buf, tone(80, 0.18, "square", 1.2, 0.08), 0.12)
    for i in range(3):
        place(buf, click(1500, 0.9), 14.2 + i * 0.4)
    place(buf, whoosh(0.4, 1.0), 16.2)
    place(buf, sweep(900, 80, 0.8, 1.0), 17.0)
    place(buf, thud(1.0), 17.9)
    place(buf, tone(81, 0.5, "square", 1.0, 0.2), 18.5)
    wv, sr = gen_hook("choice1", HOOK, "I have one percent battery left, and I get exactly one thing to do before it dies, so honestly I need to choose very carefully right now.",
                      "bf_emma", "am_eric", 0.44)
    add_voice(buf, wv, sr, 0.05)
    finish_audio(buf, out)


def cover(c):
    bg(c, 1.0)
    # centered subject, text top-center
    rrect(c, 290, 520, 500, 900, 80); c.set_source_rgb(0.03, 0.04, 0.12); c.fill()
    rrect(c, 310, 540, 460, 860, 66); c.set_source_rgb(0.08, 0.1, 0.25); c.fill()
    txt(c, "1%", 540, 1020, 300, RED, "Anton", "c")
    for i in range(3):
        rrect(c, 340, 640 + i * 70, 400, 46, 14); c.set_source_rgba(1, 1, 1, 0.9 - i * 0.25); c.fill()
    txt(c, "WHICH ONE?", VW / 2, 400, 130, LEM, "Anton", "c", stroke=NAVY, sw=16)


if __name__ == "__main__":
    render("last-one-percent", draw_frame, audio, cover)
