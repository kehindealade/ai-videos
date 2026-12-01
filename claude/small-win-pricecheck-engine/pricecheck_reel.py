import os, sys, subprocess, math
import cairo

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "small-win-lastday-engine"))
from ld_common import VW, VH, FPS, WHITE, INK, CREAM, clamp, e, back, lerp, mix, rrect, txt, sprout, txt_width
from pr_audio import DUR, build_audio

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

SAGE = (0.38, 0.52, 0.44)
TAG_YEL = (0.98, 0.82, 0.22)
RED = (0.86, 0.22, 0.22)
GREEN = (0.18, 0.65, 0.36)
SKIN = (0.76, 0.56, 0.44)


def draw_aisle_bg(c, t, shift=0.0):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, 0.24, 0.33, 0.28)
    g.add_color_stop_rgb(0.5, 0.34, 0.46, 0.39)
    g.add_color_stop_rgb(1, 0.20, 0.28, 0.24)
    c.set_source(g)
    c.rectangle(0, 0, VW, VH)
    c.fill()

    # Supermarket shelf lines
    off = (shift * 140) % 240
    for sy in [520, 760, 1000]:
        c.set_source_rgb(0.88, 0.84, 0.76)
        c.rectangle(0, sy, VW, 22)
        c.fill()
        # Jars/boxes on shelves
        for bx in range(-240, VW + 240, 120):
            x = bx - off
            c.set_source_rgba(0.95, 0.91, 0.82, 0.28)
            rrect(c, x, sy - 110, 86, 106, 10)
            c.fill()


def draw_cart_pill(c, cart_val, over=False, y=318):
    rrect(c, 150, y, 780, 96, 22)
    c.set_source_rgba(0.08, 0.11, 0.09, 0.92)
    c.fill()
    rrect(c, 150, y, 780, 96, 22)
    c.set_source_rgb(*(RED if over else TAG_YEL))
    c.set_line_width(5)
    c.stroke()
    txt(c, f"BUDGET: $25  |  CART: ${cart_val:.2f}", VW / 2, y + 64, 48, RED if over else CREAM, "Inter", "c")


def draw_caption(c, line1, line2="", y=1185):
    lines = [line1] + ([line2] if line2 else [])
    w = max(txt_width(c, l, 52) for l in lines) + 96
    w = max(460, min(900, w))
    h = 96 if len(lines) == 1 else 160
    x = (VW - w) / 2
    top = y - h / 2
    rrect(c, x, top, w, h, 24)
    c.set_source_rgba(0.08, 0.11, 0.09, 0.92)
    c.fill()
    rrect(c, x, top, w, h, 24)
    c.set_source_rgb(*TAG_YEL)
    c.set_line_width(4)
    c.stroke()
    if len(lines) == 1:
        txt(c, line1, VW / 2, top + 64, 52, CREAM, "Inter", "c")
    else:
        txt(c, line1, VW / 2, top + 64, 50, CREAM, "Inter", "c")
        txt(c, line2, VW / 2, top + 126, 50, TAG_YEL, "Inter", "c")


def draw_price_tag(c, x, y, price_str, scale=1.0):
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    rrect(c, -150, -75, 300, 150, 16)
    c.set_source_rgb(*TAG_YEL)
    c.fill()
    rrect(c, -150, -75, 300, 50, 16)
    c.set_source_rgb(*RED)
    c.fill()
    txt(c, "SPECIAL", 0, -35, 48, CREAM, "Inter", "c")
    txt(c, price_str, 0, 48, 62, INK, "Inter", "c")
    c.restore()


def draw_jar(c, x, y, label="OLIVE OIL"):
    c.save()
    c.translate(x, y)
    rrect(c, -70, -110, 140, 210, 22)
    c.set_source_rgb(0.42, 0.58, 0.22)
    c.fill()
    rrect(c, -52, -135, 104, 30, 8)
    c.set_source_rgb(0.82, 0.65, 0.24)
    c.fill()
    rrect(c, -56, -45, 112, 86, 8)
    c.set_source_rgb(*CREAM)
    c.fill()
    c.restore()


def draw_frame(c, t):
    # 0.0 - 3.0: Cold open - grabbing jar, freezing at $14.99 tag
    if t < 3.0:
        draw_aisle_bg(c, t, shift=0.0)
        draw_jar(c, 540, 620)
        draw_price_tag(c, 540, 845, "$14.99", scale=lerp(1.2, 1.0, e(t, 0.3, 1.0)))
        # Hand hovering
        c.arc(640, 620 + math.sin(t * 6) * 8, 46, 0, 2 * math.pi)
        c.set_source_rgb(*SKIN)
        c.fill()
        draw_cart_pill(c, 14.99, over=False)
        draw_caption(c, "IT LOOKED CHEAP.", "UNTIL THE TAG.")

    # 3.0 - 8.0: Put it back like nothing happened
    elif t < 8.0:
        draw_aisle_bg(c, t, shift=0.0)
        jy = lerp(700, 640, e(t, 3.0, 5.0))
        draw_jar(c, 540, jy)
        draw_price_tag(c, 540, 845, "$14.99")
        draw_cart_pill(c, 0.00, over=False)
        draw_caption(c, "PUT IT BACK LIKE", "NOTHING HAPPENED.")

    # 8.0 - 14.0: Pick up fancy cheese ($11.50), cart goes $26.49 RED
    elif t < 14.0:
        draw_aisle_bg(c, t, shift=t - 8.0)
        # Cheese wedge
        c.move_to(440, 720)
        c.line_to(650, 640)
        c.line_to(650, 760)
        c.close_path()
        c.set_source_rgb(0.96, 0.78, 0.24)
        c.fill()
        draw_price_tag(c, 540, 855, "$11.50")
        draw_cart_pill(c, 26.49, over=True)
        draw_caption(c, "CHECK IF ANYONE SAW.")

    # 14.0 - 21.0: Slip it behind cereal & walk away fast
    elif t < 21.0:
        draw_aisle_bg(c, t, shift=(t - 14.0) * 1.8)
        # Cereal box
        rrect(c, 420, 540, 240, 320, 14)
        c.set_source_rgb(0.24, 0.48, 0.76)
        c.fill()
        txt(c, "OATS", 540, 690, 56, CREAM, "Inter", "c")
        draw_cart_pill(c, 9.80, over=False)
        draw_caption(c, "THE WALK OF SHAME.")

    # 21.0 - 27.0: Checkout with bread, eggs, bananas ($9.80)
    elif t < 27.0:
        draw_aisle_bg(c, t, shift=6.0)
        rrect(c, 160, 680, 760, 220, 20)
        c.set_source_rgb(0.18, 0.22, 0.20)
        c.fill()
        txt(c, "BREAD · EGGS · BANANAS", VW / 2, 775, 48, CREAM, "Inter", "c")
        txt(c, "TOTAL: $9.80", VW / 2, 845, 56, GREEN, "Inter", "c")
        draw_cart_pill(c, 9.80, over=False)
        draw_caption(c, "WE ALL DO THE MATH.")

    # 27.0 - 31.0: Walking out with 1 light bag
    elif t < 31.0:
        draw_aisle_bg(c, t, shift=6.0 + (t - 27.0) * 2.0)
        rrect(c, 430, 580 + abs(math.sin(t * 7)) * 12, 220, 270, 16)
        c.set_source_rgb(0.80, 0.64, 0.44)
        c.fill()
        txt(c, "$9.80", 540, 740, 56, INK, "Inter", "c")
        draw_cart_pill(c, 9.80, over=False)
        draw_caption(c, "ADULTING: PASSED.")

    # 31.0 - 35.0: End card
    else:
        draw_aisle_bg(c, t, shift=0.0)
        sprout(c, VW / 2, 460, 0.95, a=1.0)
        txt(c, "IT'S NOT JUST ME", VW / 2, 620, 56, CREAM, "Inter", "c", stroke=INK, sw=8)
        txt(c, "EPISODE 5 · THE PRICE CHECK", VW / 2, 700, 48, TAG_YEL, "Inter", "c", stroke=INK, sw=8)
        pulse = 1.0 + 0.03 * math.sin(t * 5)
        c.save()
        c.translate(VW / 2, 860)
        c.scale(pulse, pulse)
        rrect(c, -310, -55, 620, 110, 55)
        c.set_source_rgb(*RED)
        c.fill()
        txt(c, "FOLLOW FOR EPISODE 6", 0, 18, 48, CREAM, "Inter", "c")
        c.restore()


def draw_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, VW, VH)
    c = cairo.Context(surf)
    draw_aisle_bg(c, 0.0, shift=0.0)
    draw_jar(c, 540, 720)
    draw_price_tag(c, 540, 940, "$14.99")
    c.arc(640, 720, 46, 0, 2 * math.pi)
    c.set_source_rgb(*SKIN)
    c.fill()
    txt(c, "NOBODY SAW.", VW / 2, 450, 82, CREAM, "Inter", "c", stroke=INK, sw=14)
    txt(c, "OR DID THEY?", VW / 2, 550, 64, TAG_YEL, "Inter", "c", stroke=INK, sw=12)
    surf.write_to_png(out_png)


def main():
    mp4_raw = os.path.join(OUT_DIR, "pricecheck_raw.mp4")
    wav_path = os.path.join(OUT_DIR, "pricecheck_mix.wav")
    out_mp4 = os.path.join(OUT_DIR, "SmallWinFilms_facebook-reel_put-back-after-price.mp4")
    cover_png = os.path.join(OUT_DIR, "SmallWinFilms_facebook-reel_put-back-after-price_cover.png")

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
