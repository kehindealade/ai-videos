"""TikTok revamp 1: 'The Reply You Typed 9 Times' (20s). Look: Midnight Plum keyboard macro, hot pink + mint."""
import math
import numpy as np
import cairo
from tt_common import *

PLUM, PLUM2 = (0.10, 0.06, 0.20), (0.19, 0.09, 0.30)
PINK, MINT, LILAC = (1.0, 0.31, 0.60), (0.45, 1.0, 0.82), (0.78, 0.70, 0.95)
DRAFTS = ["Hey!! Long time no see!!", "hey, hope you're good", "Sorry I disappeared", "I miss you, tbh",
          "No pressure but...", "Hope all is well", "thinking of u", "hey stranger", "hey"]
HOOK = "Nine drafts. Still not sent."
T_D0, T_D1 = 2.0, 14.0
PER = (T_D1 - T_D0) / 9


def bg(c, t, dim=0.0):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, *PLUM); g.add_color_stop_rgb(1, *PLUM2)
    c.set_source(g); c.rectangle(0, 0, VW, VH); c.fill()


def keyboard(c, t, press=None, shake=0.0):
    """Macro keyboard filling the lower band (y 880 to 1340), rows slide a little so it always moves."""
    off = math.sin(t * 3) * 6 + shake
    rows = [10, 10, 9]
    for r, n in enumerate(rows):
        kw = 92
        x0 = (VW - n * (kw + 8)) / 2 + (r * 24) + off
        for i in range(n):
            x, y = x0 + i * (kw + 8), 950 + r * 130
            down = press is not None and (i + r * 3) % 7 == press % 7
            rrect(c, x, y + (10 if down else 0), kw, 112, 22)
            c.set_source_rgb(*(PINK if down else (0.26, 0.17, 0.40))); c.fill()
    rrect(c, 250 + off, 1318, 580, 14, 7); c.set_source_rgb(0.26, 0.17, 0.40); c.fill()


def field(c, text, cursor=True, t=0.0, sent_glow=0.0):
    rrect(c, 70, 440, 940, 150, 75)
    c.set_source_rgb(0.97, 0.94, 1.0); c.fill()
    s = text
    w = txt(c, s, 130, 535, 52, PLUM, "Inter", "l", bold=True)
    if cursor and int(t * 3) % 2 == 0:
        c.set_source_rgb(*PINK); c.rectangle(130 + w + 8, 478, 7, 70); c.fill()
    # send arrow
    c.save(); c.translate(930, 515)
    pulse = 1 + 0.1 * math.sin(t * 9) + sent_glow
    c.scale(pulse, pulse)
    c.arc(0, 0, 46, 0, 2 * math.pi); c.set_source_rgb(*PINK); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, 20); c.line_to(0, -22); c.move_to(-18, -4); c.line_to(0, -24); c.line_to(18, -4); c.stroke()
    c.restore()


def counter(c, n):
    rrect(c, 300, 330, 480, 80, 40); c.set_source_rgba(0, 0, 0, 0.55); c.fill()
    txt(c, f"DRAFT {n} / 9", VW / 2, 388, 52, MINT, "Anton", "c")


def thumb(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.86, 0.62, 0.48)
    rrect(c, -50, -30, 100, 260, 50); c.fill()
    c.set_source_rgba(0, 0, 0, 0.18); c.arc(0, 0, 50, 0, 2 * math.pi); c.fill()
    c.restore()


def draw_frame(c, t):
    bg(c, t)
    if t < T_D0:  # hook
        k = e(t, 0, 0.12)
        press = int(t * 14)
        keyboard(c, t, press)
        field(c, "hey, I was thinking" if t < 1.0 else "hey, I was thinking about", True, t)
        txt(c, "YOU TYPED IT", VW / 2, 730, 98, WHITE, "Anton", "c", stroke=PLUM, sw=14)
        txt(c, "9 TIMES.", VW / 2, 860, 118, PINK, "Anton", "c", stroke=PLUM, sw=14)
        flash(c, t, 0.0, PINK, 0.15, 0.5)
    elif t < T_D1:
        i = min(8, int((t - T_D0) / PER))
        lt = (t - T_D0) - i * PER
        s = DRAFTS[i]
        typed = clamp(lt / (PER * 0.55))
        erase = clamp((lt - PER * 0.78) / (PER * 0.2)) if i < 8 else 0
        n = int(len(s) * typed * (1 - erase))
        keyboard(c, t, int(t * 16) if (typed < 1 and erase == 0) else None, shake=8 * math.sin(t * 40) * erase)
        field(c, s[:n], True, t)
        counter(c, i + 1)
        if lt < 0.14:
            flash(c, t, T_D0 + i * PER, MINT, 0.14, 0.3)
        # pattern interrupt at 4.0: zoom punch
        txt(c, "NOT SENT", VW / 2, 780, 76, mix(LILAC, PINK, 0.5 + 0.5 * math.sin(t * 5)), "Anton", "c")
    elif t < 17.0:  # thumb hovers
        lt = t - T_D1
        keyboard(c, t)
        field(c, "hey", True, t, sent_glow=0.08)
        hov = abs(math.sin(lt * 2.2))
        thumb(c, lerp(760, 925, hov), lerp(1000, 560, hov), 1.3)
        txt(c, "ONE TAP.", VW / 2, 740, 100, WHITE, "Anton", "c", stroke=PLUM, sw=14)
        txt(c, "NOT TODAY.", VW / 2, 860, 100, PINK, "Anton", "c", stroke=PLUM, sw=14)
        c.set_source_rgba(0, 0, 0, 0.45 * e(t, 15.5, 17.0)); c.rectangle(0, 0, VW, VH); c.fill()
    elif t < 18.4:  # locked screen
        c.set_source_rgb(0.02, 0.01, 0.05); c.rectangle(0, 0, VW, VH); c.fill()
        txt(c, "11:47", VW / 2, 760, 220, (0.5, 0.45, 0.65), "Anton", "c")
        txt(c, "sent: nothing", VW / 2, 860, 56, (0.5, 0.45, 0.65), "Inter", "c")
    else:  # loop back: their message arrives
        k = back(e(t, 18.4, 18.8))
        c.save(); c.translate(0, lerp(-300, 0, k)); 
        rrect(c, 90, 440, 620, 150, 40); c.set_source_rgb(*MINT); c.fill()
        txt(c, "hey :)", 130, 535, 66, PLUM, "Inter", "l")
        c.restore()
        txt(c, "NOW WHAT?", VW / 2, 800, 118, WHITE, "Anton", "c", stroke=PLUM, sw=14)
        follow_pill(c, "FOLLOW FOR MORE", 1000, PINK)
        flash(c, t, 18.4, MINT, 0.2, 0.5)


def audio(out):
    buf = np.zeros(N)
    bpm = 92.0; beat = 60 / bpm
    prog = [(57, [64, 69, 72]), (53, [60, 65, 69]), (48, [64, 67, 72]), (55, [62, 67, 71])]
    for b in range(int(DUR / beat)):
        t = b * beat
        root, ch = prog[(b // 4) % 4]
        place(buf, tone(root - 12, beat * 0.9, "pluck", 1.0, 0.25), t)
        place(buf, tone(ch[b % 3], beat * 0.5, "marimba", 0.8, 0.18), t + beat * 0.5)
    for i in range(int(T_D0 * 14)):
        place(buf, click(1800 + 60 * (i % 5), 0.6), i / 14)
    for i in range(9):
        t0 = T_D0 + i * PER
        for j in range(int(PER * 0.5 * 12)):
            place(buf, click(2000 + 80 * (j % 4), 0.5), t0 + j / 12)
        place(buf, whoosh(0.25, 0.6), t0 + PER * 0.78)
    place(buf, thud(1.0), 0.0)
    place(buf, sweep(300, 90, 0.5, 0.8), 17.0)
    place(buf, thud(0.8), 18.4)
    place(buf, tone(76, 0.6, "marimba", 1.0, 0.3), 18.45)
    place(buf, tone(83, 0.6, "marimba", 1.0, 0.3), 18.65)
    wv, sr = gen_hook("draft9", HOOK, "Honestly, I typed the whole message nine times, and every single time I deleted it before sending.",
                      "af_sky", "am_michael", 0.47)
    add_voice(buf, wv, sr, 0.05)
    finish_audio(buf, out)


def cover(c):
    bg(c, 0)
    # extreme macro: one giant key + send arrow, text lower-left corner
    rrect(c, 120, 420, 840, 620, 80); c.set_source_rgb(0.30, 0.19, 0.45); c.fill()
    rrect(c, 140, 440, 800, 560, 70); c.set_source_rgb(*PINK); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(46); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(540, 880); c.line_to(540, 560); c.move_to(400, 700); c.line_to(540, 550); c.line_to(680, 700); c.stroke()
    txt(c, "ALMOST.", 120, 1250, 150, WHITE, "Anton", "l", stroke=PLUM, sw=16)


if __name__ == "__main__":
    render("typed-9-times", draw_frame, audio, cover)
