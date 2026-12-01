import os, sys, subprocess, math
import cairo

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "money-map-reels-engine"))
from common import VW, VH, FPS, GOLD, WHITE, clamp, e, back, lerp, mix, rrect, txt, logo, tw
from cn_audio import DUR, build_audio

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

EMERALD_DARK = (0.06, 0.16, 0.13)
EMERALD = (0.14, 0.58, 0.42)
CREAM = (0.97, 0.95, 0.89)
CORAL = (0.92, 0.34, 0.28)
INK = (0.09, 0.12, 0.10)
MUTED = (0.48, 0.52, 0.50)
H = "Inter"
MONO = "DejaVu Sans Mono"


def draw_bg(c, t):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, 0.05, 0.13, 0.10)
    g.add_color_stop_rgb(0.5, 0.09, 0.22, 0.17)
    g.add_color_stop_rgb(1, 0.04, 0.11, 0.08)
    c.set_source(g)
    c.rectangle(0, 0, VW, VH)
    c.fill()

    # Subtle animated diagonal grid
    off = (t * 40) % 120
    c.set_source_rgba(1, 1, 1, 0.04)
    c.set_line_width(2)
    for x in range(-120, VW + 120, 120):
        c.move_to(x + off, 0)
        c.line_to(x + off, VH)
        c.stroke()


def draw_clicks_pill(c, clicks, y=318):
    rrect(c, 220, y, 640, 96, 48)
    c.set_source_rgba(0.04, 0.09, 0.07, 0.92)
    c.fill()
    rrect(c, 220, y, 640, 96, 48)
    c.set_source_rgb(*(CORAL if clicks > 1 else EMERALD))
    c.set_line_width(5)
    c.stroke()
    txt(c, f"CLICKS: {clicks} / 9", VW / 2, y + 64, 48, CREAM, MONO, "c")


def draw_cursor(c, x, y, clicking=False):
    c.save()
    c.translate(x, y)
    s = 0.85 if clicking else 1.0
    c.scale(s, s)
    c.move_to(0, 0)
    c.line_to(0, 56)
    c.line_to(16, 42)
    c.line_to(30, 66)
    c.line_to(40, 60)
    c.line_to(26, 36)
    c.line_to(46, 34)
    c.close_path()
    c.set_source_rgb(*WHITE)
    c.fill_preserve()
    c.set_source_rgb(*INK)
    c.set_line_width(4)
    c.stroke()
    c.restore()


def draw_caption(c, line1, line2="", y=1185):
    lines = [line1] + ([line2] if line2 else [])
    w = max(tw(c, l, 50, H) for l in lines) + 96
    w = max(480, min(900, w))
    h = 96 if len(lines) == 1 else 160
    x = (VW - w) / 2
    top = y - h / 2
    rrect(c, x, top, w, h, 22)
    c.set_source_rgba(0.04, 0.09, 0.07, 0.94)
    c.fill()
    rrect(c, x, top, w, h, 22)
    c.set_source_rgb(*GOLD)
    c.set_line_width(4)
    c.stroke()
    if len(lines) == 1:
        txt(c, line1, VW / 2, top + 64, 50, CREAM, H, "c")
    else:
        txt(c, line1, VW / 2, top + 62, 48, CREAM, H, "c")
        txt(c, line2, VW / 2, top + 124, 48, GOLD, H, "c")


def draw_modal(c, title, big_btn, small_link, y=470):
    rrect(c, 120, y, 840, 520, 28)
    c.set_source_rgb(*CREAM)
    c.fill()
    txt(c, title, VW / 2, y + 100, 52, INK, H, "c")
    # Big glowing KEEP button
    rrect(c, 200, y + 185, 680, 120, 24)
    c.set_source_rgb(*EMERALD)
    c.fill()
    txt(c, big_btn, VW / 2, y + 262, 50, CREAM, H, "c")
    # Tiny muted cancel link (still >= 48px for readability!)
    txt(c, small_link, VW / 2, y + 430, 48, MUTED, H, "c")


def draw_frame(c, t):
    draw_bg(c, t)

    if t < 3.0:
        draw_clicks_pill(c, 1)
        rrect(c, 140, 510, 800, 380, 28)
        c.set_source_rgb(*CREAM)
        c.fill()
        txt(c, "$12 / MONTH", VW / 2, 620, 58, INK, H, "c")
        rrect(c, 220, 680, 640, 130, 26)
        c.set_source_rgb(*EMERALD)
        c.fill()
        txt(c, "SUBSCRIBE NOW", VW / 2, 764, 52, CREAM, H, "c")
        draw_cursor(c, lerp(720, 560, e(t, 0.2, 1.0)), lerp(880, 745, e(t, 0.2, 1.0)), clicking=(0.9 < t < 1.3))
        draw_caption(c, "1 CLICK TO JOIN.", "9 CLICKS TO LEAVE.")

    elif t < 9.0:
        clk = 2 if t < 5.5 else 3
        draw_clicks_pill(c, clk)
        draw_modal(c, "ACCOUNT SETTINGS", "UPGRADE PLAN", "manage billing", y=470)
        draw_cursor(c, 560 + math.sin(t * 3) * 40, lerp(730, 880, e(t, 4.0, 7.0)))
        draw_caption(c, "FIRST, FIND THE", "HIDDEN LINK.")

    elif t < 15.0:
        clk = 4 + int((t - 9.0) / 2.2)
        draw_clicks_pill(c, min(6, clk))
        draw_modal(c, "YOU'LL LOSE ACCESS!", "KEEP MY PLAN", "continue to cancel", y=470)
        draw_cursor(c, 580 + math.sin(t * 4) * 30, 890)
        draw_caption(c, "THE GUILT-TRIP SCREEN.")

    elif t < 21.0:
        clk = 7 if t < 18.0 else 8
        draw_clicks_pill(c, clk)
        draw_modal(c, "WAIT! TAKE 50% OFF!", "CLAIM 50% OFF", "no thanks, cancel", y=470)
        draw_cursor(c, 560 + math.cos(t * 4) * 35, 890)
        draw_caption(c, "THE LAST-SECOND BRIBE.")

    elif t < 28.0:
        draw_clicks_pill(c, 9)
        rrect(c, 120, 490, 840, 460, 28)
        c.set_source_rgb(*CREAM)
        c.fill()
        txt(c, "WHY THE MAZE?", VW / 2, 585, 56, INK, H, "c")
        txt(c, "1 CLICK TO ENTER", VW / 2, 690, 48, EMERALD, H, "c")
        txt(c, "9 CLICKS TO EXIT", VW / 2, 770, 48, CORAL, H, "c")
        txt(c, "MORE DROPOFFS = MORE BILLING", VW / 2, 865, 48, INK, H, "c")
        draw_caption(c, "FRICTION IS A", "BUSINESS MODEL.")

    else:
        logo(c, VW / 2 - 42, 420, 1.4, 1.0, GOLD)
        txt(c, "MONEY MAP", VW / 2, 590, 56, CREAM, H, "c")
        txt(c, "Follow the money.", VW / 2, 665, 48, GOLD, H, "c")
        rrect(c, 110, 770, 860, 150, 28)
        c.set_source_rgb(*CORAL)
        c.fill()
        txt(c, "HOW MANY UNUSED APPS", VW / 2, 835, 48, CREAM, H, "c")
        txt(c, "ARE YOU PAYING FOR?", VW / 2, 895, 48, CREAM, H, "c")


def draw_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, VW, VH)
    c = cairo.Context(surf)
    draw_bg(c, 0.0)
    txt(c, "1 CLICK TO JOIN.", VW / 2, 435, 68, CREAM, H, "c", stroke=INK, sw=14)
    txt(c, "WHY IS CANCEL HIDDEN?", VW / 2, 525, 58, GOLD, H, "c", stroke=INK, sw=12)
    draw_clicks_pill(c, 7, y=590)
    draw_modal(c, "WAIT! DON'T GO!", "KEEP MY PLAN", "cancel anyway", y=725)
    draw_cursor(c, 580, 1150)
    surf.write_to_png(out_png)


def main():
    mp4_raw = os.path.join(OUT_DIR, "cancel_raw.mp4")
    wav_path = os.path.join(OUT_DIR, "cancel_mix.wav")
    out_mp4 = os.path.join(OUT_DIR, "MoneyMap_facebook-reel_cancel-subscription-9-clicks.mp4")
    cover_png = os.path.join(OUT_DIR, "MoneyMap_facebook-reel_cancel-subscription-9-clicks_cover.png")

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
