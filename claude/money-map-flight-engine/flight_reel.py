import os, sys, subprocess, math
import cairo

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "money-map-reels-engine"))
from common import VW, VH, FPS, GOLD, WHITE, clamp, e, back, lerp, mix, rrect, txt, logo, tw
from fl_audio import DUR, build_audio

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

SLATE_DARK = (0.09, 0.11, 0.15)
AMBER = (0.98, 0.74, 0.20)
RED_FEE = (0.94, 0.30, 0.28)
CREAM = (0.97, 0.96, 0.93)
INK = (0.10, 0.12, 0.16)
H = "Inter"
MONO = "DejaVu Sans Mono"


def draw_board_bg(c, t):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, 0.07, 0.09, 0.13)
    g.add_color_stop_rgb(0.5, 0.11, 0.14, 0.19)
    g.add_color_stop_rgb(1, 0.06, 0.08, 0.12)
    c.set_source(g)
    c.rectangle(0, 0, VW, VH)
    c.fill()

    # Subtle departure board grid rows with gentle shimmer
    c.set_source_rgba(1, 1, 1, 0.04)
    for y in range(180, VH, 140):
        c.rectangle(0, y, VW, 4)
        c.fill()
    shimmer = (t * 160) % (VW + 400) - 200
    c.set_source_rgba(0.98, 0.74, 0.20, 0.06)
    c.rectangle(shimmer, 0, 120, VH)
    c.fill()


def draw_total_flap(c, total, y=318):
    rrect(c, 150, y, 780, 96, 20)
    c.set_source_rgb(0.05, 0.07, 0.10)
    c.fill()
    rrect(c, 150, y, 780, 96, 20)
    c.set_source_rgb(*(RED_FEE if total > 99 else AMBER))
    c.set_line_width(5)
    c.stroke()
    txt(c, f"CHECKOUT TOTAL: ${total}", VW / 2, y + 64, 48, RED_FEE if total > 99 else AMBER, MONO, "c")


def draw_caption(c, line1, line2="", y=1185):
    lines = [line1] + ([line2] if line2 else [])
    w = max(tw(c, l, 50, H) for l in lines) + 96
    w = max(480, min(900, w))
    h = 96 if len(lines) == 1 else 160
    x = (VW - w) / 2
    top = y - h / 2
    rrect(c, x, top, w, h, 22)
    c.set_source_rgba(0.06, 0.08, 0.12, 0.94)
    c.fill()
    rrect(c, x, top, w, h, 22)
    c.set_source_rgb(*AMBER)
    c.set_line_width(4)
    c.stroke()
    if len(lines) == 1:
        txt(c, line1, VW / 2, top + 64, 50, CREAM, H, "c")
    else:
        txt(c, line1, VW / 2, top + 62, 48, CREAM, H, "c")
        txt(c, line2, VW / 2, top + 124, 48, AMBER, H, "c")


def draw_boarding_pass(c, rows, total):
    px, py, pw = 120, 460, 840
    ph = 160 + len(rows) * 95
    rrect(c, px, py, pw, ph, 26)
    c.set_source_rgb(*CREAM)
    c.fill()
    rrect(c, px, py, pw, 88, 26)
    c.set_source_rgb(*AMBER)
    c.fill()
    txt(c, "EXAMPLE · HOLIDAY FARE", VW / 2, py + 60, 48, INK, H, "c")

    for i, (lbl, amt, col) in enumerate(rows):
        ry = py + 150 + i * 95
        txt(c, lbl, px + 44, ry, 48, INK, H, "l")
        txt(c, amt, px + pw - 44, ry, 48, col, MONO, "r")


def draw_frame(c, t):
    draw_board_bg(c, t)

    if t < 3.0:
        draw_total_flap(c, 99)
        draw_boarding_pass(c, [("BASE FARE", "$99", INK)], 99)
        draw_caption(c, "A $99 FLIGHT.", "UNTIL CHECKOUT.")

    elif t < 9.0:
        p = e(t, 3.0, 4.0)
        tot = int(round(lerp(99, 134, p)))
        draw_total_flap(c, tot)
        draw_boarding_pass(c, [("BASE FARE", "$99", INK), ("CARRY-ON BAG", "+$35", RED_FEE)], tot)
        draw_caption(c, "YOUR BACKPACK FITS.", "YOUR ROLLER DOESN'T.")

    elif t < 15.0:
        p = e(t, 9.0, 10.0)
        tot = int(round(lerp(134, 158, p)))
        draw_total_flap(c, tot)
        draw_boarding_pass(
            c,
            [("BASE FARE", "$99", INK), ("CARRY-ON BAG", "+$35", RED_FEE), ("MIDDLE SEAT", "+$24", RED_FEE)],
            tot,
        )
        draw_caption(c, "SITTING NEXT TO", "YOUR BAG: +$24.")

    elif t < 21.0:
        p = e(t, 15.0, 16.0)
        tot = int(round(lerp(158, 187, p)))
        draw_total_flap(c, tot)
        draw_boarding_pass(
            c,
            [
                ("BASE FARE", "$99", INK),
                ("CARRY-ON BAG", "+$35", RED_FEE),
                ("MIDDLE SEAT", "+$24", RED_FEE),
                ("TAXES & FEES", "+$29", RED_FEE),
            ],
            tot,
        )
        draw_caption(c, "TAXES & AIRPORT FEES:", "+$29 AT THE END.")

    elif t < 28.0:
        draw_total_flap(c, 187)
        # Split bar chart: $99 base vs $88 add-ons (47%)
        rrect(c, 130, 520, 820, 460, 26)
        c.set_source_rgb(0.14, 0.17, 0.23)
        c.fill()
        txt(c, "WHAT YOU ACTUALLY PAID", VW / 2, 595, 48, CREAM, H, "c")

        # Bar
        bw = 700
        bx = 190
        w_base = bw * (99 / 187.0)
        rrect(c, bx, 660, w_base, 110, 16)
        c.set_source_rgb(*AMBER)
        c.fill()
        rrect(c, bx + w_base + 8, 660, bw - w_base - 8, 110, 16)
        c.set_source_rgb(*RED_FEE)
        c.fill()
        txt(c, "$99 BASE", bx + w_base / 2, 732, 48, INK, H, "c")
        txt(c, "+$88 FEES", bx + w_base + (bw - w_base) / 2, 732, 48, CREAM, H, "c")
        txt(c, "47% OF THE TICKET = ADD-ONS", VW / 2, 880, 48, RED_FEE, H, "c")
        draw_caption(c, "THE $99 PRICE ONLY", "WINS THE SEARCH BAR.")

    else:
        logo(c, VW / 2 - 42, 420, 1.4, 1.0, GOLD)
        txt(c, "MONEY MAP", VW / 2, 590, 56, CREAM, H, "c")
        txt(c, "Follow the money.", VW / 2, 665, 48, AMBER, H, "c")
        rrect(c, 140, 770, 800, 140, 28)
        c.set_source_rgb(*RED_FEE)
        c.fill()
        txt(c, "WOULD YOU STILL BOOK IT?", VW / 2, 858, 48, CREAM, H, "c")


def draw_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, VW, VH)
    c = cairo.Context(surf)
    draw_board_bg(c, 0.0)
    txt(c, "$99 TICKET.", VW / 2, 435, 76, CREAM, H, "c", stroke=INK, sw=14)
    txt(c, "$187 CHECKOUT.", VW / 2, 530, 72, RED_FEE, H, "c", stroke=INK, sw=14)
    # Draw boarding pass at y=600
    px, py, pw = 120, 600, 840
    rows = [("BASE FARE", "$99", INK), ("ADD-ON FEES", "+$??", RED_FEE), ("CHECKOUT", "$187", RED_FEE)]
    ph = 160 + len(rows) * 95
    rrect(c, px, py, pw, ph, 26)
    c.set_source_rgb(*CREAM)
    c.fill()
    rrect(c, px, py, pw, 88, 26)
    c.set_source_rgb(*AMBER)
    c.fill()
    txt(c, "EXAMPLE · HOLIDAY FARE", VW / 2, py + 60, 48, INK, H, "c")
    for i, (lbl, amt, col) in enumerate(rows):
        ry = py + 150 + i * 95
        txt(c, lbl, px + 44, ry, 48, INK, H, "l")
        txt(c, amt, px + pw - 44, ry, 48, col, MONO, "r")
    surf.write_to_png(out_png)


def main():
    mp4_raw = os.path.join(OUT_DIR, "flight_raw.mp4")
    wav_path = os.path.join(OUT_DIR, "flight_mix.wav")
    out_mp4 = os.path.join(OUT_DIR, "MoneyMap_facebook-reel_99-flight-187-checkout.mp4")
    cover_png = os.path.join(OUT_DIR, "MoneyMap_facebook-reel_99-flight-187-checkout_cover.png")

    build_audio(wav_path)
    draw_cover(cover_png)

    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, VW, VH)
    c = cairo.Context(surf)
    p = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "bgr0",
            "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
            mp4_raw,
        ],
        stdin=subprocess.PIPE,
    )
    for f in range(int(round(DUR * FPS))):
        c.save()
        draw_frame(c, f / FPS)
        c.restore()
        p.stdin.write(surf.get_data())
    p.stdin.close()
    p.wait()

    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", mp4_raw, "-i", wav_path,
            "-map", "0:v", "-map", "1:a",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.79:level=false",
            "-shortest", "-movflags", "+faststart",
            out_mp4,
        ],
        check=True,
    )
    os.remove(mp4_raw)
    os.remove(wav_path)
    print("Rendered:", out_mp4, cover_png)


if __name__ == "__main__":
    main()
