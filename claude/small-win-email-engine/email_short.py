import cairo, math, os, subprocess, sys

W, H, FPS = 1080, 1920, 30
DUR = 32.0

F_HEAD = "M PLUS Rounded 1c"
F_MONO = "DejaVu Sans Mono"
F_BODY = "Inter"

SLATE_BG = (0.08, 0.11, 0.18)
SLATE_TOP = (0.05, 0.07, 0.13)
AMBER = (0.96, 0.72, 0.28)
CREAM = (0.98, 0.95, 0.88)
PAPER = (0.96, 0.94, 0.89)
INK = (0.10, 0.13, 0.20)
MUTED = (0.44, 0.48, 0.56)
BLUE_GLOW = (0.55, 0.78, 0.98)
CORAL = (0.90, 0.36, 0.32)
GREEN = (0.20, 0.72, 0.45)
SKIN = (0.64, 0.44, 0.32)
HAIR = (0.11, 0.10, 0.13)
SHIRT = (0.20, 0.28, 0.38)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t, a, b):
    x = clamp((t - a) / max(1e-6, b - a))
    return x * x * (3 - 2 * x)


def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


def txt(c, s, x, y, size, col, f=F_HEAD, align="c", a=1.0, bold=True, stroke=None, sw=10):
    c.select_font_face(f, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    ex = c.text_extents(s)
    if align == "c":
        x -= ex.width / 2 + ex.x_bearing
    elif align == "r":
        x -= ex.width + ex.x_bearing
    c.move_to(x, y)
    if stroke:
        c.text_path(s)
        c.set_source_rgba(*stroke, a)
        c.set_line_width(sw)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve()
        c.set_source_rgba(*col, a)
        c.fill()
    else:
        c.set_source_rgba(*col, a)
        c.show_text(s)
    c.new_path()
    return ex.width


def sprout(c, cx, cy, r):
    c.set_source_rgb(0.95, 0.72, 0.25)
    c.arc(cx, cy, r * 0.62, math.pi, 2 * math.pi)
    c.fill()
    c.set_source_rgb(0.24, 0.66, 0.36)
    c.set_line_width(r * 0.11)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(cx, cy + r * 0.25)
    c.line_to(cx, cy - r * 0.45)
    c.stroke()
    for side in (-1, 1):
        c.save()
        c.translate(cx + side * r * 0.26, cy - r * 0.35)
        c.rotate(side * 0.5)
        c.scale(1.0, 0.48)
        c.arc(0, 0, r * 0.34, 0, 2 * math.pi)
        c.fill()
        c.restore()
    c.set_source_rgb(*CREAM)
    c.set_line_width(r * 0.08)
    c.move_to(cx - r * 0.9, cy + r * 0.25)
    c.line_to(cx + r * 0.9, cy + r * 0.25)
    c.stroke()


def bg_room(c, t, lamp_on=True):
    pat = cairo.LinearGradient(0, 0, 0, H)
    pat.add_color_stop_rgb(0, *SLATE_TOP)
    pat.add_color_stop_rgb(1, *SLATE_BG)
    c.set_source(pat)
    c.rectangle(0, 0, W, H)
    c.fill()

    # Night window (full-bleed room detail)
    c.set_source_rgba(0.14, 0.20, 0.32, 0.55)
    c.rectangle(660, 140, 420, 620)
    c.fill()
    c.set_source_rgba(0.22, 0.30, 0.44, 0.4)
    c.set_line_width(12)
    c.move_to(660, 140)
    c.line_to(660, 760)
    c.line_to(1080, 760)
    c.stroke()

    # Soft amber desk lamp cone
    if lamp_on:
        rg = cairo.RadialGradient(250, 560, 40, 320, 820, 760)
        rg.add_color_stop_rgba(0, 0.98, 0.76, 0.34, 0.24)
        rg.add_color_stop_rgba(1, 0.98, 0.76, 0.34, 0.0)
        c.set_source(rg)
        c.rectangle(0, 0, W, H)
        c.fill()

    # Desk surface across bottom
    c.set_source_rgb(0.16, 0.13, 0.11)
    c.rectangle(0, 1380, W, H - 1380)
    c.fill()


def draw_person_closeup(c, t, smile=False, wide_eyes=False):
    # Shoulders
    c.set_source_rgb(*SHIRT)
    rrect(c, 220, 960, 640, 480, 160)
    c.fill()
    # Neck
    c.set_source_rgb(*SKIN)
    c.rectangle(480, 860, 120, 140)
    c.fill()
    # Head (large for phone: >1/3 height)
    c.arc(540, 680, 210, 0, 2 * math.pi)
    c.set_source_rgb(*SKIN)
    c.fill()
    # Hair
    c.set_source_rgb(*HAIR)
    c.arc(540, 640, 214, math.pi * 0.95, math.pi * 2.05)
    c.fill()
    # Laptop glow on face
    glow = cairo.RadialGradient(540, 780, 20, 540, 700, 260)
    glow.add_color_stop_rgba(0, *BLUE_GLOW, 0.28)
    glow.add_color_stop_rgba(1, *BLUE_GLOW, 0.0)
    c.set_source(glow)
    c.arc(540, 680, 210, 0, 2 * math.pi)
    c.fill()

    # Eyes
    er = 20 if wide_eyes else 14
    for ex in (465, 615):
        c.set_source_rgb(0.08, 0.08, 0.10)
        c.arc(ex, 670, er, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgb(1, 1, 1)
        c.arc(ex - 4, 665, 5, 0, 2 * math.pi)
        c.fill()
    # Brows
    c.set_source_rgb(*HAIR)
    c.set_line_width(12)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    tilt = -12 if not smile else 8
    c.move_to(430, 628 + tilt * 0.3)
    c.line_to(500, 622 - tilt * 0.3)
    c.stroke()
    c.move_to(580, 622 - tilt * 0.3)
    c.line_to(650, 628 + tilt * 0.3)
    c.stroke()
    # Mouth
    c.set_source_rgb(0.28, 0.16, 0.14)
    c.set_line_width(10)
    if smile:
        c.arc(540, 748, 42, 0.15 * math.pi, 0.85 * math.pi)
    else:
        c.move_to(505, 768)
        c.line_to(575, 768)
    c.stroke()


def draw_draft_pill(c, draft_n, time_str):
    # Safe band y=318..414
    rrect(c, 130, 318, 820, 96, 48)
    c.set_source_rgb(*CREAM)
    c.fill()
    txt(c, f"DRAFT {draft_n} OF 6   |   {time_str}", 540, 382, 48, INK, F_MONO, "c")


def draw_editor(c, lines, highlight=False, strike=False, badge=None):
    rrect(c, 90, 480, 900, 600, 28)
    c.set_source_rgb(*PAPER)
    c.fill()
    # Top bar
    rrect(c, 90, 480, 900, 90, 28)
    c.set_source_rgb(0.88, 0.86, 0.81)
    c.fill()
    c.rectangle(90, 542, 900, 28)
    c.fill()
    txt(c, "TO: (NO SUBJECT)", 135, 540, 48, MUTED, F_MONO, "l")

    y0 = 670
    for i, ln in enumerate(lines):
        if highlight:
            c.set_source_rgba(0.25, 0.55, 0.95, 0.28)
            c.rectangle(130, y0 + i * 95 - 52, 820, 72)
            c.fill()
        txt(c, ln, 140, y0 + i * 95, 50, INK, F_BODY, "l", bold=True)
        if strike:
            c.set_source_rgb(*CORAL)
            c.set_line_width(8)
            c.move_to(135, y0 + i * 95 - 16)
            c.line_to(930, y0 + i * 95 - 16)
            c.stroke()

    if badge:
        rrect(c, 660, 960, 290, 84, 20)
        c.set_source_rgb(*CORAL)
        c.fill()
        txt(c, badge, 805, 1018, 48, CREAM, F_HEAD, "c")


def caption(c, line1, line2=None):
    # Safe band y=1140..1310
    h = 158 if line2 else 104
    y = 1140 if line2 else 1175
    rrect(c, 90, y, 900, h, 24)
    c.set_source_rgba(0.05, 0.07, 0.12, 0.90)
    c.fill()
    if line2:
        txt(c, line1, 540, y + 66, 52, CREAM, F_HEAD, "c")
        txt(c, line2, 540, y + 128, 52, AMBER, F_HEAD, "c")
    else:
        txt(c, line1, 540, y + 68, 54, CREAM, F_HEAD, "c")


def draw(c, t):
    if t < 2.5:
        # Beat 1: Cold open hook - backspace deletes paragraph
        bg_room(c, t)
        draw_person_closeup(c, t)
        draw_draft_pill(c, 6, "11:47 PM")
        hl = t < 1.2
        st = 0.8 <= t < 1.6
        # Keep editor compact below pill
        rrect(c, 90, 860, 900, 240, 24)
        c.set_source_rgb(*PAPER)
        c.fill()
        if hl:
            c.set_source_rgba(0.25, 0.55, 0.95, 0.30)
            c.rectangle(130, 910, 820, 74)
            c.fill()
        msg = "I still think about..." if t < 1.6 else "Hope you're good."
        txt(c, msg, 145, 965, 50, INK, F_BODY, "l")
        if st:
            c.set_source_rgb(*CORAL)
            c.set_line_width(8)
            c.move_to(135, 948)
            c.line_to(880, 948)
            c.stroke()
        caption(c, "Six drafts.", "Two words sent.")

    elif t < 7.0:
        # Beat 2: Drafts 1 and 2 deleted
        bg_room(c, t)
        n = 1 if t < 4.7 else 2
        draw_draft_pill(c, n, "11:04 PM" if n == 1 else "11:16 PM")
        if n == 1:
            draw_editor(c, ["I still miss how", "we used to talk."], highlight=(t > 3.8), badge=("DELETED" if t > 4.3 else None))
        else:
            draw_editor(c, ["I'm sorry about", "how things ended."], highlight=(t > 6.1), badge=("DELETED" if t > 6.5 else None))
        caption(c, "He wrote the truth.")

    elif t < 13.0:
        # Beat 3: Drafts 3, 4, 5 erased faster
        bg_room(c, t)
        if t < 9.0:
            n, ts, ln = 3, "11:25 PM", ["Maybe we could", "meet for coffee?"]
            bd = "DELETED" if t > 8.4 else None
        elif t < 11.0:
            n, ts, ln = 4, "11:34 PM", ["I wrote this", "five times now."]
            bd = "DELETED" if t > 10.4 else None
        else:
            n, ts, ln = 5, "11:41 PM", ["You were right", "about everything."]
            bd = "DELETED" if t > 12.3 else None
        draw_draft_pill(c, n, ts)
        draw_editor(c, ln, strike=(bd is not None), badge=bd)
        caption(c, "Deleted it five times.")

    elif t < 19.0:
        # Beat 4: Draft 6 -> erased -> "Hope you're good." -> Sent
        bg_room(c, t)
        draw_draft_pill(c, 6, "11:47 PM")
        if t < 15.8:
            draw_editor(c, ["I never stopped", "caring about you."], highlight=(t > 14.8), badge=("DELETED" if t > 15.4 else None))
            caption(c, "He typed it all out.")
        else:
            sent = t >= 18.0
            draw_editor(c, ["Hope you're good."], badge=("SENT" if sent else None))
            if sent:
                rrect(c, 660, 960, 290, 84, 20)
                c.set_source_rgb(*GREEN)
                c.fill()
                txt(c, "SENT", 805, 1018, 48, CREAM, F_HEAD, "c")
            caption(c, "Sent two words instead.")

    elif t < 25.0:
        # Beat 5: Chime -> reply arrives
        lamp = t >= 21.5
        bg_room(c, t, lamp_on=lamp)
        draw_person_closeup(c, t, smile=(t >= 22.8), wide_eyes=(21.5 <= t < 22.8))
        draw_draft_pill(c, 6, "11:50 PM")
        if t >= 21.5:
            p = ease(t, 21.5, 22.0)
            y_card = 850 + (1 - p) * 60
            rrect(c, 90, y_card, 900, 220, 28)
            c.set_source_rgb(*CREAM)
            c.fill()
            txt(c, "NEW REPLY", 140, y_card + 70, 48, GREEN, F_MONO, "l")
            txt(c, "I waited for the", 140, y_card + 138, 50, INK, F_BODY, "l")
            txt(c, "longer version.", 140, y_card + 195, 50, INK, F_BODY, "l")
            caption(c, "Then his screen lit up.")
        else:
            caption(c, "He closed the laptop.")

    else:
        # Beat 6: End card (loops cleanly)
        bg_room(c, t, lamp_on=True)
        sprout(c, 540, 480, 120)
        txt(c, "Small Win Films", 540, 680, 64, CREAM, F_HEAD, "c")
        txt(c, "What did you", 540, 840, 56, AMBER, F_HEAD, "c")
        txt(c, "delete instead?", 540, 915, 56, AMBER, F_HEAD, "c")
        rrect(c, 290, 1020, 500, 110, 55)
        c.set_source_rgb(*AMBER)
        c.fill()
        txt(c, "SUBSCRIBE", 540, 1094, 52, INK, F_HEAD, "c")


def render_video(out_mp4):
    here = os.path.dirname(os.path.abspath(__file__))
    wav = os.path.join(here, "email_mix.wav")
    silent = os.path.join(here, "email_silent.mp4")
    subprocess.run([sys.executable, os.path.join(here, "email_audio.py"), wav], check=True)

    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    p = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "19", "-pix_fmt", "yuv420p", silent],
        stdin=subprocess.PIPE,
    )
    for f in range(int(DUR * FPS)):
        c.save()
        draw(c, f / FPS)
        c.restore()
        p.stdin.write(surf.get_data())
    p.stdin.close()
    p.wait()

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav,
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-af", "loudnorm=I=-16:TP=-2.0:LRA=11,aresample=48000,alimiter=limit=0.65:level=false",
        "-shortest", "-movflags", "+faststart", out_mp4
    ], check=True)
    os.remove(silent)


def render_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    bg_room(c, 0.5, lamp_on=True)
    draw_person_closeup(c, 0.5)
    rrect(c, 130, 318, 820, 96, 48)
    c.set_source_rgb(*CREAM)
    c.fill()
    txt(c, "DRAFT 6   |   11:47 PM", 540, 382, 48, INK, F_MONO, "c")
    txt(c, "HE WROTE A PAGE.", 540, 1020, 68, CREAM, F_HEAD, "c", stroke=INK, sw=14)
    txt(c, "SENT TWO WORDS.", 540, 1110, 68, AMBER, F_HEAD, "c", stroke=INK, sw=14)
    surf.write_to_png(out_png)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "render":
        render_video(sys.argv[2])
    elif cmd == "cover":
        render_cover(sys.argv[2])
