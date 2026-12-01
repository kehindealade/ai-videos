import os, subprocess, math
import cairo
from ld_common import (
    VW, VH, FPS, RUST, AMBER, GLASS, SLATE, CREAM, INK, GREEN_LED, RED_LED,
    WHITE, SKIN, SILVER, clamp, e, back, lerp, mix, rrect, txt, sprout,
    draw_woman, caption_card,
)
from ld_audio import DUR, build_audio

OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def draw_corridor_bg(c, t, dark=False, golden=1.0):
    g = cairo.LinearGradient(0, 0, 0, VH)
    if dark:
        g.add_color_stop_rgb(0, 0.06, 0.08, 0.13)
        g.add_color_stop_rgb(0.6, 0.09, 0.12, 0.18)
        g.add_color_stop_rgb(1, 0.05, 0.07, 0.11)
    else:
        c_top = mix((0.16, 0.22, 0.30), (0.34, 0.24, 0.18), golden)
        c_mid = mix((0.42, 0.56, 0.66), (0.86, 0.64, 0.38), golden)
        c_bot = mix((0.20, 0.26, 0.34), (0.32, 0.24, 0.19), golden)
        g.add_color_stop_rgb(0, *c_top)
        g.add_color_stop_rgb(0.55, *c_mid)
        g.add_color_stop_rgb(1, *c_bot)
    c.set_source(g)
    c.rectangle(0, 0, VW, VH)
    c.fill()

    # Frosted glass door mullions & subtle moving light reflection
    drift = math.sin(t * 0.7) * 18
    c.set_source_rgba(1, 1, 1, 0.06 if dark else 0.14)
    c.move_to(0, 500 + drift)
    c.line_to(VW, 200 + drift)
    c.line_to(VW, 360 + drift)
    c.line_to(0, 660 + drift)
    c.close_path()
    c.fill()

    # Glass door vertical frame line
    c.set_source_rgba(0.85, 0.92, 0.96, 0.20)
    c.set_line_width(8)
    c.move_to(720, 0)
    c.line_to(720, VH)
    c.stroke()


def draw_reader_pill(c, swipe_count, is_red=False, time_str="5:00 PM", y=318, scale=1.0, label="SWIPE"):
    c.save()
    c.translate(VW / 2, y + 48)
    c.scale(scale, scale)
    rrect(c, -370, -48, 740, 96, 22)
    c.set_source_rgb(0.08, 0.10, 0.15)
    c.fill()
    rrect(c, -370, -48, 740, 96, 22)
    led = RED_LED if is_red else GREEN_LED
    c.set_source_rgba(*led, 0.92)
    c.set_line_width(5)
    c.stroke()

    # LED dot
    c.arc(-325, 0, 14, 0, 2 * math.pi)
    c.set_source_rgb(*led)
    c.fill()

    if is_red:
        txt(c, f"ACCESS ENDED · {time_str}", 25, 17, 48, RED_LED, "DejaVu Sans Mono", "c")
    else:
        txt(c, f"{label} {swipe_count:,}", 10, 17, 50, GREEN_LED, "DejaVu Sans Mono", "c")
    c.restore()


def draw_badge_reader_closeup(c, t, is_red=True, badge_slide=1.0):
    # Wall plate
    rrect(c, 580, 560, 240, 420, 26)
    c.set_source_rgb(0.16, 0.19, 0.25)
    c.fill()
    rrect(c, 598, 580, 204, 150, 14)
    c.set_source_rgb(0.05, 0.07, 0.10)
    c.fill()
    led = RED_LED if is_red else GREEN_LED
    c.arc(700, 622, 16, 0, 2 * math.pi)
    c.set_source_rgb(*led)
    c.fill()
    txt(c, "DENIED" if is_red else "OPEN", 700, 700, 48, led, "DejaVu Sans Mono", "c")

    # Badge held up
    bx = lerp(340, 610, badge_slide)
    by = 760 + math.sin(t * 4) * 5
    c.save()
    c.translate(bx, by)
    c.rotate(-0.12)
    rrect(c, -90, -58, 180, 116, 14)
    c.set_source_rgb(*CREAM)
    c.fill()
    rrect(c, -90, -58, 180, 32, 14)
    c.set_source_rgb(*RUST)
    c.fill()
    txt(c, "STAFF", 0, 28, 48, INK, "Inter", "c")
    c.restore()


def draw_frame(c, t):
    # 0.0 - 3.0: Cold open (badge denied at 5:00 PM)
    if t < 3.0:
        draw_corridor_bg(c, t, dark=True)
        draw_woman(c, 340, 860, scale=1.45, age=1.0, smile=-0.4, holding_box=True, profile=True)
        draw_badge_reader_closeup(c, t, is_red=True, badge_slide=e(t, 0.0, 0.4))
        s = lerp(1.18, 1.0, e(t, 0.6, 1.6))
        draw_reader_pill(c, 2750, is_red=True, time_str="5:00 PM", y=318, scale=s)
        caption_card(c, "11 years.", "Badge denied.", y=1200, a=e(t, 0.2, 0.7))

    # 3.0 - 5.0: That morning
    elif t < 5.0:
        draw_corridor_bg(c, t, dark=False, golden=0.8)
        draw_woman(c, lerp(220, 420, e(t, 3.0, 5.0)), 860, scale=1.35, age=1.0, smile=0.5, profile=True)
        draw_badge_reader_closeup(c, t, is_red=False, badge_slide=e(t, 3.0, 3.5))
        draw_reader_pill(c, 2750, is_red=False, y=318)
        caption_card(c, "That morning.", y=1200, a=e(t, 3.1, 3.6))

    # 5.0 - 12.0: Montage of 2,750 mornings (rain, snow, sun, hair turns silver)
    elif t < 12.0:
        p = (t - 5.0) / 7.0
        step = int(p * 5)
        golden = [0.2, 0.0, 0.9, 0.5, 1.0][min(4, step)]
        draw_corridor_bg(c, t, dark=False, golden=golden)
        # Weather particles outside glass
        c.set_source_rgba(1, 1, 1, 0.35)
        for i in range(18):
            px = (i * 73 + t * 140) % VW
            py = (i * 117 + t * 260) % 1000
            c.arc(px, py, 5 if step == 1 else 3, 0, 2 * math.pi)
            c.fill()
        counts = [1, 250, 900, 1800, 2750]
        cnt = counts[min(4, step)]
        mugs = [(0.9, 0.4, 0.3), (0.3, 0.7, 0.8), (0.9, 0.8, 0.3), (0.6, 0.4, 0.8), RUST]
        draw_woman(c, 480 + math.sin(t * 2) * 14, 860, scale=1.32, age=p, smile=0.4, mug_col=mugs[min(4, step)])
        draw_reader_pill(c, cnt, is_red=False, y=318)
        if t < 8.5:
            caption_card(c, "Every morning.", "Same door.", y=1200, a=1.0)
        else:
            caption_card(c, "2,750 mornings.", y=1200, a=1.0)

    # 12.0 - 19.0: Packing her desk (11 YEARS = 1 BOX, huge plant left behind)
    elif t < 19.0:
        draw_corridor_bg(c, t, dark=False, golden=0.95)
        # Desk surface
        rrect(c, 60, 920, 960, 240, 18)
        c.set_source_rgb(0.45, 0.33, 0.22)
        c.fill()
        # Cardboard box on desk
        rrect(c, 220, 720, 380, 230, 12)
        c.set_source_rgb(0.78, 0.62, 0.42)
        c.fill()
        rrect(c, 250, 760, 320, 120, 8)
        c.set_source_rgb(*CREAM)
        c.fill()
        txt(c, "11 YEARS", 410, 815, 50, INK, "Inter", "c")
        txt(c, "= 1 BOX", 410, 865, 50, RUST, "Inter", "c")
        # Huge potted plant on right that doesn't fit
        rrect(c, 700, 810, 130, 130, 14)
        c.set_source_rgb(*RUST)
        c.fill()
        c.set_source_rgb(0.18, 0.54, 0.30)
        for ang in (-0.6, -0.2, 0.2, 0.6):
            c.save()
            c.translate(765, 810)
            c.rotate(ang + math.sin(t * 2 + ang) * 0.04)
            rrect(c, -22, -160, 44, 160, 22)
            c.fill()
            c.restore()
        draw_reader_pill(c, 2750, is_red=False, y=318)
        caption_card(c, "11 years. One box.", y=1200, a=1.0)

    # 19.0 - 25.0: Walking empty floor
    elif t < 25.0:
        draw_corridor_bg(c, t, dark=False, golden=0.6)
        # Empty desks sliding past
        shift = ((t - 19.0) * 90) % 420
        for dx in (-200, 220, 640, 1060):
            rrect(c, dx - shift, 880, 220, 110, 12)
            c.set_source_rgba(0.25, 0.28, 0.34, 0.55)
            c.fill()
        draw_woman(c, 480, 840 + abs(math.sin(t * 5)) * 8, scale=1.25, age=1.0, smile=-0.2, holding_box=True)
        draw_reader_pill(c, 2750, is_red=False, y=318)
        caption_card(c, "Nobody said goodbye.", y=1200, a=1.0)

    # 25.0 - 29.0: 5:00 PM dark lobby, badge denied again
    elif t < 29.0:
        draw_corridor_bg(c, t, dark=True)
        draw_woman(c, 340, 860, scale=1.45, age=1.0, smile=-0.3, holding_box=True, profile=True)
        draw_badge_reader_closeup(c, t, is_red=True, badge_slide=1.0)
        draw_reader_pill(c, 2750, is_red=True, time_str="5:00 PM", y=318)
        caption_card(c, "5:00 pm.", y=1200, a=1.0)

    # 29.0 - 38.0: Lights clunk on! HAPPY RETIREMENT + plant returned!
    elif t < 38.0:
        flash = e(t, 29.0, 29.35)
        draw_corridor_bg(c, t, dark=False, golden=flash)
        # Banner
        b_y = lerp(380, 480, back(e(t, 29.2, 29.8)))
        rrect(c, 100, b_y, 880, 120, 20)
        c.set_source_rgb(*RUST)
        c.fill()
        txt(c, "HAPPY RETIREMENT!", VW / 2, b_y + 78, 56, CREAM, "Inter", "c")

        # Team silhouettes cheering
        cols = [(0.24, 0.45, 0.62), (0.35, 0.62, 0.45), (0.72, 0.48, 0.26), (0.55, 0.34, 0.62)]
        for idx, cx in enumerate([210, 360, 740, 880]):
            bounce = abs(math.sin(t * 6 + idx)) * 16
            c.set_source_rgb(*cols[idx])
            c.arc(cx, 740 - bounce, 34, 0, 2 * math.pi)
            c.fill()
            rrect(c, cx - 38, 780 - bounce, 76, 150, 24)
            c.fill()

        draw_woman(c, 540, 820, scale=1.22, age=1.0, smile=1.0, holding_box=False)

        # Big card 2,750 MORNINGS. THANK YOU.
        if t < 34.5:
            caption_card(c, "They were waiting", "downstairs.", y=1200, a=1.0)
        else:
            caption_card(c, "2,750 mornings.", "Worth every one.", y=1200, a=1.0)

    # 38.0 - 42.86: End card (full-bleed amber glass gradient, no solid borders)
    else:
        draw_corridor_bg(c, t, dark=False, golden=0.9)
        sprout(c, VW / 2, 460, 0.95, a=1.0)
        txt(c, "NUMBERS THAT SAY EVERYTHING", VW / 2, 620, 48, CREAM, "Inter", "c", stroke=INK, sw=8)
        txt(c, "EPISODE 4 · THE LAST DAY", VW / 2, 700, 52, AMBER, "Inter", "c", stroke=INK, sw=8)
        pulse = 1.0 + 0.03 * math.sin(t * 5)
        c.save()
        c.translate(VW / 2, 860)
        c.scale(pulse, pulse)
        rrect(c, -310, -55, 620, 110, 55)
        c.set_source_rgb(*RUST)
        c.fill()
        txt(c, "FOLLOW FOR EPISODE 5", 0, 18, 48, CREAM, "Inter", "c")
        c.restore()


def draw_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, VW, VH)
    c = cairo.Context(surf)
    draw_corridor_bg(c, 0.0, dark=True)
    draw_woman(c, 330, 960, scale=1.55, age=1.0, smile=-0.35, holding_box=True, profile=True)
    draw_badge_reader_closeup(c, 0.0, is_red=True, badge_slide=1.0)
    txt(c, "11 YEARS.", VW / 2, 460, 84, CREAM, "Inter", "c", stroke=INK, sw=14)
    txt(c, "WHY IS SHE LEAVING?", VW / 2, 560, 64, AMBER, "Inter", "c", stroke=INK, sw=12)
    surf.write_to_png(out_png)


def main():
    mp4_raw = os.path.join(OUT_DIR, "lastday_raw.mp4")
    wav_path = os.path.join(OUT_DIR, "lastday_mix.wav")
    out_mp4 = os.path.join(OUT_DIR, "SmallWinFilms_facebook-reel_11-years-badge-denied.mp4")
    cover_png = os.path.join(OUT_DIR, "SmallWinFilms_facebook-reel_11-years-badge-denied_cover.png")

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
    total_frames = int(round(DUR * FPS))
    for f in range(total_frames):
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
