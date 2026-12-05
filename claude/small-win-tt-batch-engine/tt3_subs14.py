"""TikTok revamp 3: '14 Months of Nothing' (20s). Look: Ledger Paper and Bank Green, statement scroll + flipping calendar."""
import math
import numpy as np
import cairo
from tt_common import *

PAPER, INK, GREEN, STAMP = (0.94, 0.91, 0.82), (0.06, 0.24, 0.18), (0.13, 0.62, 0.42), (0.85, 0.15, 0.15)
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC", "JAN", "FEB"]
HOOK = "Fourteen months. Never opened."


def bg(c, t):
    c.set_source_rgb(*PAPER); c.rectangle(0, 0, VW, VH); c.fill()
    c.set_source_rgba(*INK, 0.08); c.set_line_width(3)
    for y in range(0, VH, 64):
        yy = (y + t * 40) % VH
        c.move_to(0, yy); c.line_to(VW, yy); c.stroke()


def row(c, y, label, amt, hi=False):
    if hi:
        c.set_source_rgba(1, 0.85, 0.2, 0.7); c.rectangle(40, y - 70, 1000, 100); c.fill()
    txt(c, label, 70, y, 52, INK, "DejaVu Sans Mono", "l")
    txt(c, amt, 1010, y, 52, INK, "DejaVu Sans Mono", "r")


def stamp(c, s, x, y, size, a=1.0, rot=-0.12):
    c.save(); c.translate(x, y); c.rotate(rot)
    w = txt_width(c, s, size, "Anton")
    c.set_source_rgba(*STAMP, a); c.set_line_width(14)
    rrect(c, -w / 2 - 30, -size - 10, w + 60, size + 60, 18); c.stroke()
    txt(c, s, 0, 0, size, STAMP, "Anton", "c", a=a)
    c.restore()


def draw_frame(c, t):
    bg(c, t)
    if t < 2.0:  # statement scrolls fast then freezes on the line
        sc = (1 - e(t, 0, 1.6)) * 260
        lines = [("COFFEE CO", "-4.80"), ("GAS STATION", "-38.10"), ("RENT", "-1,150.00"), ("STREAMBOX+", "-9.99"),
                 ("GROCERY", "-62.41"), ("PHARMACY", "-14.20"), ("STREAMBOX+", "-9.99"), ("TAXI", "-17.50")]
        for i in range(6):
            yy = 700 + i * 130 + sc
            row(c, yy, *lines[i], hi=(i == 3 and sc < 5))
        txt(c, "YOU PAID FOR THIS", VW / 2, 400, 78, INK, "Anton", "c")
        txt(c, "AND NEVER OPENED IT.", VW / 2, 490, 78, STAMP, "Anton", "c")
        flash(c, t, 0.0, (1, 0.85, 0.2), 0.15, 0.6)
    elif t < 14.0:
        lt = t - 2.0
        m = min(13, int(lt / (12.0 / 14)))
        ml = lt - m * (12.0 / 14)
        # app icon gathering dust: big icon, cobwebs of dots
        rrect(c, 330, 480, 420, 420, 90); c.set_source_rgb(*GREEN); c.fill()
        c.set_source_rgb(1, 1, 1); c.move_to(470, 590); c.line_to(470, 790); c.line_to(650, 690); c.close_path(); c.fill()
        c.set_source_rgba(0.6, 0.55, 0.45, min(0.75, lt / 12 * 0.8))
        for i in range(int(lt * 10)):
            c.arc(330 + (i * 97) % 420, 480 + (i * 61) % 420, 8, 0, 2 * math.pi); c.fill()
        # calendar page flipping
        k = e(ml, 0, 0.18)
        rrect(c, 270, 960, 540, 200, 26); c.set_source_rgb(1, 1, 1); c.fill()
        c.set_source_rgb(*STAMP); rrect(c, 270, 960, 540, 56, 26); c.fill()
        c.save(); c.translate(540, 1100); c.scale(1, 1 - 0.5 * (1 - k)); txt(c, MONTHS[m], 0, 50, 110, INK, "Anton", "c"); c.restore()
        txt(c, f"MONTH {m + 1}", VW / 2, 1260, 64, INK, "Anton", "c")
        txt(c, f"-${(m + 1) * 9.99:,.2f}", VW / 2, 1340, 64, STAMP, "DejaVu Sans Mono", "c")
        if ml < 0.1:
            flash(c, t, 2.0 + m * (12 / 14), GREEN, 0.1, 0.3)
    elif t < 18.0:
        lt = t - 14.0
        txt(c, "TOTAL", VW / 2, 700, 80, INK, "Anton", "c")
        txt(c, f"${139.86 * e(lt, 0, 1.0):,.2f}", VW / 2, 900, 170, STAMP, "Anton", "c")
        txt(c, "FOR NOTHING.", VW / 2, 1020, 90, INK, "Anton", "c")
        if lt > 1.8:
            k = back(e(lt, 1.8, 2.3))
            rrect(c, 230, 1100, 620, 130, 40); c.set_source_rgb(0.85, 0.85, 0.85); c.fill()
            txt(c, "CANCEL", VW / 2, 1190, 80, INK, "Anton", "c")
        if lt > 2.6:
            stamp(c, "CANCELLED", 540, 1300, 110, e(lt, 2.6, 2.75))
            flash(c, t, 16.6, GREEN, 0.2, 0.5)
    else:  # loop back: second forgotten icon
        k = back(e(t, 18.0, 18.5))
        c.save(); c.translate(lerp(1200, 0, k), 0)
        rrect(c, 330, 480, 420, 420, 90); c.set_source_rgb(0.9, 0.35, 0.2); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(540, 690, 90, 0, 2 * math.pi); c.fill()
        c.restore()
        txt(c, "THERE'S ANOTHER.", VW / 2, 1100, 92, STAMP, "Anton", "c")
        follow_pill(c, "FOLLOW FOR MORE", 1180, GREEN)
        flash(c, t, 18.0, STAMP, 0.2, 0.4)


def audio(out):
    buf = np.zeros(N)
    bpm = 100.0; beat = 60 / bpm
    prog = [(45, 57), (41, 53), (43, 55), (40, 52)]
    for b in range(int(DUR / beat)):
        t = b * beat
        root, up = prog[(b // 4) % 4]
        place(buf, tone(root, beat * 0.85, "sine", 1.0, 0.3), t)
        place(buf, tone(up + (7 if b % 2 else 0), beat * 0.4, "pluck", 0.6, 0.12), t + beat * 0.5)
        place(buf, click(1400, 0.9), t)
    for i in range(14):
        t0 = 2.0 + i * 12.0 / 14
        place(buf, tone(96 if i % 2 == 0 else 91, 0.1, "sine", 1.4, 0.05), t0)
        place(buf, whoosh(0.15, 0.5), t0)
    for i in range(30):
        place(buf, click(2500 + 90 * (i % 3), 0.5), i * 0.05)
    place(buf, thud(1.2), 0.0)
    place(buf, sweep(180, 700, 0.9, 0.7), 14.0)
    place(buf, thud(1.3), 16.6 + 0.05)
    place(buf, click(1000, 1.4, 0.06), 16.6)
    place(buf, tone(84, 0.5, "pluck", 1.0, 0.3), 18.0)
    wv, sr = gen_hook("subs14", HOOK, "I looked at my bank statement and found one little subscription that I forgot to cancel fourteen months ago.",
                      "af_nova", "bm_george", 0.58)
    add_voice(buf, wv, sr, 0.05)
    finish_audio(buf, out)


def cover(c):
    bg(c, 0)
    # subject left (app icon, dusty), text right
    rrect(c, 50, 560, 430, 430, 100); c.set_source_rgb(*GREEN); c.fill()
    c.set_source_rgb(1, 1, 1); c.move_to(190, 670); c.line_to(190, 880); c.line_to(370, 775); c.close_path(); c.fill()
    c.set_source_rgba(0.6, 0.55, 0.45, 0.6)
    for i in range(70):
        c.arc(50 + (i * 97) % 430, 560 + (i * 61) % 430, 9, 0, 2 * math.pi); c.fill()
    txt(c, "STILL", 1020, 700, 130, INK, "Anton", "r")
    txt(c, "PAYING?", 1020, 840, 130, STAMP, "Anton", "r")
    stamp(c, "14 MO.", 770, 1130, 90)


if __name__ == "__main__":
    render("forgotten-14-months", draw_frame, audio, cover)
