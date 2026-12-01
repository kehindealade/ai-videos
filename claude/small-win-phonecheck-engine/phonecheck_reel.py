import os, subprocess, math
import cairo
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "small-win-lastday-engine"))
from ld_common import VW, VH, FPS, WHITE, INK, CREAM, clamp, e, back, lerp, mix, rrect, txt, sprout, txt_width
from pc2_audio import DUR, build_audio

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

SLATE_BG = (0.14, 0.17, 0.22)
TILE_LINE = (0.22, 0.26, 0.33)
CORAL = (0.93, 0.41, 0.34)
TERRACOTTA = (0.78, 0.35, 0.25)
MINT = (0.35, 0.78, 0.66)
SKIN = (0.76, 0.56, 0.44)


def draw_hallway_bg(c, t, scroll=0.0):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, 0.11, 0.14, 0.19)
    g.add_color_stop_rgb(0.55, 0.18, 0.22, 0.29)
    g.add_color_stop_rgb(1, 0.10, 0.12, 0.17)
    c.set_source(g)
    c.rectangle(0, 0, VW, VH)
    c.fill()

    # Tiled corridor lines with gentle parallax drift
    c.set_source_rgba(1, 1, 1, 0.07)
    c.set_line_width(3)
    off = (scroll * 160) % 180
    for x in range(-180, VW + 180, 180):
        c.move_to(x - off, 0)
        c.line_to(x - off, VH)
        c.stroke()
    for y in range(200, VH, 220):
        c.move_to(0, y)
        c.line_to(VW, y)
        c.stroke()

    # Fluorescent ceiling light strips
    c.set_source_rgba(0.95, 0.98, 1.0, 0.14)
    for lx in [180, 540, 900]:
        rrect(c, lx - 110, 110 + math.sin(t * 2) * 4, 220, 20, 10)
        c.fill()


def draw_counter_pill(c, count, status="FAKE CHECKS", y=318):
    rrect(c, 160, y, 760, 96, 48)
    c.set_source_rgba(0.07, 0.09, 0.13, 0.92)
    c.fill()
    rrect(c, 160, y, 760, 96, 48)
    c.set_source_rgb(*CORAL)
    c.set_line_width(5)
    c.stroke()
    txt(c, f"{status}: {count}", VW / 2, y + 64, 48, CREAM, "Inter", "c")


def draw_caption(c, line1, line2="", y=1185):
    lines = [line1] + ([line2] if line2 else [])
    w = max(txt_width(c, l, 52) for l in lines) + 96
    w = max(460, min(900, w))
    h = 96 if len(lines) == 1 else 160
    x = (VW - w) / 2
    top = y - h / 2
    rrect(c, x, top, w, h, 24)
    c.set_source_rgba(0.06, 0.08, 0.12, 0.92)
    c.fill()
    rrect(c, x, top, w, h, 24)
    c.set_source_rgb(*MINT)
    c.set_line_width(4)
    c.stroke()
    if len(lines) == 1:
        txt(c, line1, VW / 2, top + 64, 52, CREAM, "Inter", "c")
    else:
        txt(c, line1, VW / 2, top + 64, 50, CREAM, "Inter", "c")
        txt(c, line2, VW / 2, top + 126, 50, CORAL, "Inter", "c")


def draw_phone_hand(c, x, y, screen_title="0 MESSAGES", screen_sub="WEATHER: 64°", nod=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(nod)
    # Terracotta sleeve + hand
    rrect(c, -60, 170, 120, 260, 30)
    c.set_source_rgb(*TERRACOTTA)
    c.fill()
    c.arc(0, 140, 68, 0, 2 * math.pi)
    c.set_source_rgb(*SKIN)
    c.fill()
    # Phone body
    rrect(c, -200, -240, 400, 440, 34)
    c.set_source_rgb(0.08, 0.10, 0.14)
    c.fill()
    rrect(c, -182, -218, 364, 396, 24)
    c.set_source_rgb(0.95, 0.97, 0.99)
    c.fill()
    txt(c, screen_title, 0, -90, 48, INK, "Inter", "c")
    txt(c, screen_sub, 0, 10, 48, CORAL, "Inter", "c")
    c.restore()


def draw_frame(c, t):
    # 0.0 - 3.0: Cold open
    if t < 3.0:
        draw_hallway_bg(c, t, scroll=0.0)
        # Acquaintance waving down the hall
        wave = math.sin(t * 9) * 0.25
        c.save()
        c.translate(780, 660)
        c.arc(0, -60, 42, 0, 2 * math.pi)
        c.set_source_rgb(0.84, 0.68, 0.56)
        c.fill()
        rrect(c, -48, -10, 96, 170, 24)
        c.set_source_rgb(0.28, 0.48, 0.72)
        c.fill()
        c.translate(48, 10)
        c.rotate(-2.2 + wave)
        rrect(c, -14, 0, 28, 95, 14)
        c.set_source_rgb(0.84, 0.68, 0.56)
        c.fill()
        c.restore()

        draw_phone_hand(c, 420, lerp(1100, 790, back(e(t, 0.0, 0.6))), "0 MESSAGES", "NO ALERTS")
        draw_counter_pill(c, 1)
        draw_caption(c, "YOU ALREADY SAID BYE.", "NOW YOU WALK THE SAME WAY.")

    # 3.0 - 8.0: Step 1: Open Weather App
    elif t < 8.0:
        draw_hallway_bg(c, t, scroll=t - 3.0)
        scroll_y = math.sin(t * 7) * 24
        draw_phone_hand(c, 540, 770 + scroll_y * 0.3, "WEATHER", "SUNNY · 64°")
        draw_counter_pill(c, 2)
        draw_caption(c, "STEP 1: OPEN WEATHER APP.", "SCROLL FOR NO REASON.")

    # 8.0 - 14.0: Step 2: Tie an already-tied shoe
    elif t < 14.0:
        draw_hallway_bg(c, t, scroll=1.5)
        # Floor & sneakers passing
        pass_x = lerp(-150, 1200, e(t, 9.0, 13.5))
        rrect(c, pass_x, 760, 180, 74, 24)
        c.set_source_rgb(0.28, 0.48, 0.72)
        c.fill()
        # Your sneaker with neat bow
        rrect(c, 360, 860, 240, 96, 30)
        c.set_source_rgb(*TERRACOTTA)
        c.fill()
        c.set_source_rgb(*WHITE)
        c.set_line_width(10)
        c.arc(460, 860, 28, 0, 2 * math.pi)
        c.stroke()
        draw_counter_pill(c, 3)
        draw_caption(c, "STEP 2: TIE AN", "ALREADY TIED SHOE.")

    # 14.0 - 20.0: Step 3: Nod at nothing
    elif t < 20.0:
        draw_hallway_bg(c, t, scroll=t - 10.0)
        nod = math.sin(t * 8) * 0.08
        draw_phone_hand(c, 540, 780, "HOME SCREEN", "0 APPS OPEN", nod=nod)
        draw_counter_pill(c, 4)
        draw_caption(c, "STEP 3: NOD AT NOTHING.", "\"MMHMM, YEAH, TOTALLY.\"")

    # 20.0 - 26.0: Both reach the exit door at the exact same second
    elif t < 26.0:
        draw_hallway_bg(c, t, scroll=4.0)
        # Exit door frame
        rrect(c, 280, 460, 520, 560, 18)
        c.set_source_rgb(0.26, 0.34, 0.44)
        c.fill()
        txt(c, "EXIT", 540, 540, 52, MINT, "Inter", "c")
        # Both frozen side by side
        for cx, col in [(420, TERRACOTTA), (660, (0.28, 0.48, 0.72))]:
            c.arc(cx, 690, 48, 0, 2 * math.pi)
            c.set_source_rgb(*SKIN)
            c.fill()
            rrect(c, cx - 56, 745, 112, 220, 28)
            c.set_source_rgb(*col)
            c.fill()
        draw_counter_pill(c, 4, status="EYE CONTACT")
        draw_caption(c, "AND THEN YOU BOTH", "REACH THE DOOR.")

    # 26.0 - 30.0: Sprint opposite way
    elif t < 30.0:
        draw_hallway_bg(c, t, scroll=4.0 + (t - 26.0) * 3.0)
        run_x = lerp(540, 1220, e(t, 26.5, 29.8))
        c.arc(run_x, 690 + abs(math.sin(t * 14)) * 14, 48, 0, 2 * math.pi)
        c.set_source_rgb(*SKIN)
        c.fill()
        rrect(c, run_x - 56, 745 + abs(math.sin(t * 14)) * 14, 112, 220, 28)
        c.set_source_rgb(*TERRACOTTA)
        c.fill()
        draw_counter_pill(c, 4, status="ESCAPED")
        draw_caption(c, "\"OH HAHA WEIRD!\"", "SAME TIME TOMORROW.")

    # 30.0 - 34.0: End card (full bleed slate tiles)
    else:
        draw_hallway_bg(c, t, scroll=0.0)
        sprout(c, VW / 2, 460, 0.95, a=1.0)
        txt(c, "IT'S NOT JUST ME", VW / 2, 620, 56, CREAM, "Inter", "c", stroke=INK, sw=8)
        txt(c, "EPISODE 4 · THE FAKE PHONE CHECK", VW / 2, 700, 48, MINT, "Inter", "c", stroke=INK, sw=8)
        pulse = 1.0 + 0.03 * math.sin(t * 5)
        c.save()
        c.translate(VW / 2, 860)
        c.scale(pulse, pulse)
        rrect(c, -310, -55, 620, 110, 55)
        c.set_source_rgb(*CORAL)
        c.fill()
        txt(c, "FOLLOW FOR EPISODE 5", 0, 18, 48, CREAM, "Inter", "c")
        c.restore()


def draw_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, VW, VH)
    c = cairo.Context(surf)
    draw_hallway_bg(c, 0.0, scroll=0.0)
    c.arc(780, 680, 42, 0, 2 * math.pi)
    c.set_source_rgb(0.84, 0.68, 0.56)
    c.fill()
    rrect(c, 732, 730, 96, 170, 24)
    c.set_source_rgb(0.28, 0.48, 0.72)
    c.fill()
    draw_phone_hand(c, 420, 920, "0 MESSAGES", "BLANK SCREEN")
    txt(c, "0 MESSAGES.", VW / 2, 460, 80, CREAM, "Inter", "c", stroke=INK, sw=14)
    txt(c, "WHY IS HE STARING AT IT?", VW / 2, 560, 58, CORAL, "Inter", "c", stroke=INK, sw=12)
    surf.write_to_png(out_png)


def main():
    mp4_raw = os.path.join(OUT_DIR, "phonecheck_raw.mp4")
    wav_path = os.path.join(OUT_DIR, "phonecheck_mix.wav")
    out_mp4 = os.path.join(OUT_DIR, "SmallWinFilms_facebook-reel_pretend-check-phone.mp4")
    cover_png = os.path.join(OUT_DIR, "SmallWinFilms_facebook-reel_pretend-check-phone_cover.png")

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
