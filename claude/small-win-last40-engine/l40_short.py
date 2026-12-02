"""Renderer for Small Win Films 'The Last $40 Before Friday' companion YouTube Short (1080x1920, 31s) + Cover."""
import math
import os
import subprocess
import sys
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import l40_common as C
import l40_audio

W, H, FPS = 1080, 1920, 30
TOTAL_DUR = 31.0
OUT_DIR = "/tmp/last40_out"


def draw_panel_card(ctx, x, y, w, h, day_lbl, amount_big, detail, accent, lt):
    p = C.ease_out(min(1.0, lt / 0.30))
    sy = y + (1.0 - p) * 55
    C.rounded_rect(ctx, x + 10, sy + 12, w, h, 24)
    ctx.set_source_rgba(0, 0, 0, 0.42)
    ctx.fill()
    C.rounded_rect(ctx, x, sy, w, h, 24)
    ctx.set_source_rgb(*C.PAPER)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.INK)
    ctx.set_line_width(6)
    ctx.stroke()

    ctx.set_source_rgb(*accent)
    ctx.rectangle(x + 28, sy + 28, w - 56, 14)
    ctx.fill()

    C.draw_text(ctx, day_lbl, x + w / 2, sy + 115, size=60, color=C.INK, font=C.FONT_HEAD, bold=False, align="center", max_w=w - 60)
    C.draw_text(ctx, amount_big, x + w / 2, sy + 275, size=142, color=accent, font=C.FONT_HEAD, bold=False, align="center", max_w=w - 60)
    C.draw_text(ctx, detail, x + w / 2, sy + 375, size=52, color=C.INK, font=C.FONT_HEAD, bold=False, align="center", max_w=w - 60)


def render_short_frame(ctx, t):
    SX, SW = 64, 840  # 100% clear of YT Shorts right-side buttons and bottom overlay

    if t < 4.5:
        C.draw_bg_mood(ctx, W, H, t, "night")
        C.draw_text(ctx, "$40.00 LEFT.", SX + SW / 2, 420, size=112, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "4 DAYS TO PAYDAY.", SX + SW / 2, 545, size=92, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        draw_panel_card(ctx, SX, 600, SW, 450, "MONDAY • 7:10 AM", "$40.00", "EMPTY WALLET. LOW FUEL.", C.CRIMSON, t)
        C.draw_text(ctx, "EVERY DOLLAR COUNTS.", SX + SW / 2, 1185, size=58, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    elif t < 9.5:
        lt = t - 4.5
        C.draw_bg_mood(ctx, W, H, t, "day")
        C.draw_text(ctx, "MONDAY: GAS STOP", SX + SW / 2, 410, size=82, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")
        draw_panel_card(ctx, SX, 470, SW, 460, "STOPPED PUMP AT $18", "$22.00", "HALF A TANK. 4 DAYS LEFT.", C.AMBER, lt)
        C.draw_text(ctx, "BALANCE: $22.00", SX + SW / 2, 1080, size=68, color=C.CRIMSON, font=C.FONT_HEAD, bold=False, align="center")

    elif t < 14.5:
        lt = t - 9.5
        C.draw_bg_mood(ctx, W, H, t, "day")
        C.draw_text(ctx, "TUESDAY: GROCERIES", SX + SW / 2, 410, size=82, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")
        draw_panel_card(ctx, SX, 470, SW, 460, "PUT $8.50 CHICKEN BACK", "$12.40", "RICE, EGGS, BREAD (-$9.60)", C.AMBER, lt)
        C.draw_text(ctx, "DINNER FOR 3 NIGHTS.", SX + SW / 2, 1080, size=62, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")

    elif t < 18.0:
        lt = t - 14.5
        C.draw_bg_mood(ctx, W, H, t, "rain")
        C.draw_rain(ctx, W, H, t, count=50)
        C.draw_text(ctx, "THURSDAY MORNING...", SX + SW / 2, 410, size=80, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        draw_panel_card(ctx, SX, 470, SW, 460, "NAIL IN THE REAR TIRE", "-$12.00", "CORNER SHOP FLAT PATCH", C.CRIMSON, lt)
        C.draw_text(ctx, "WAIT FOR THE BALANCE.", SX + SW / 2, 1080, size=60, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")

    elif t < 22.5:
        lt = t - 18.0
        C.draw_bg_mood(ctx, W, H, t, "night")
        C.draw_rain(ctx, W, H, t, count=35)
        C.draw_text(ctx, "THURSDAY • 11:58 PM", SX + SW / 2, 410, size=80, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        draw_panel_card(ctx, SX, 470, SW, 460, "CHECKING ACCOUNT", "$0.40", "FORTY CENTS. ONE NIGHT.", C.CRIMSON, lt)
        C.draw_text(ctx, "6 HOURS TO PAYDAY.", SX + SW / 2, 1080, size=64, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    elif t < 27.5:
        lt = t - 22.5
        C.draw_bg_mood(ctx, W, H, t, "sunrise")
        C.draw_text(ctx, "FRIDAY • 6:00 AM", SX + SW / 2, 410, size=86, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")
        draw_panel_card(ctx, SX, 470, SW, 460, "DIRECT DEPOSIT RECEIVED", "MADE IT.", "$3 PASTRY & $2 COFFEE.", C.EMERALD, lt)
        C.draw_text(ctx, "SMALL STORIES. SMALL WINS.", SX + SW / 2, 1080, size=58, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")

    else:
        lt = t - 27.5
        C.draw_bg_mood(ctx, W, H, t, "night")
        C.draw_text(ctx, "WATCH FULL 3-MIN FILM", SX + SW / 2, 420, size=76, color=C.EMERALD, font=C.FONT_HEAD, bold=False, align="center")
        draw_panel_card(ctx, SX, 480, SW, 450, "NEXT FILM THURSDAY", "$14 RECEIPT", "HE KEPT IT FOR 4 YEARS.", C.AMBER, lt)
        C.draw_text(ctx, "LINKED BELOW • SUBSCRIBE", SX + SW / 2, 1085, size=58, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    # Subtle progress strip inside top of safe band (y=310)
    C.rounded_rect(ctx, SX, 310, SW, 12, 6)
    ctx.set_source_rgba(0, 0, 0, 0.20)
    ctx.fill()
    C.rounded_rect(ctx, SX, 310, SW * C.clamp(t / TOTAL_DUR), 12, 6)
    ctx.set_source_rgb(*C.AMBER)
    ctx.fill()


def render_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    C.draw_bg_mood(ctx, W, H, 0.6, "rain")
    C.draw_rain(ctx, W, H, 0.6, count=45)
    SX, SW = 64, 952
    C.draw_text(ctx, "$40.00 LEFT.", W / 2, 430, size=128, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "4 DAYS TO PAYDAY.", W / 2, 560, size=98, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
    draw_panel_card(ctx, SX, 620, SW, 470, "THURSDAY • 11:58 PM", "$0.40", "CAN HE MAKE IT TO FRIDAY?", C.CRIMSON, 1.0)
    C.draw_text(ctx, "SMALL WIN FILMS", W / 2, 1220, size=56, color=C.PAPER, font=C.FONT_HEAD, bold=False, align="center")
    surf.write_to_png(out_png)
    print("saved short cover:", out_png, flush=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    cover_p = os.path.join(OUT_DIR, "SmallWinFilms_youtube-short_last-40-before-friday_cover.png")
    render_cover(cover_p)

    mix_wav = os.path.join(OUT_DIR, "short_score.wav")
    l40_audio.synth_score(TOTAL_DUR, mix_wav, is_short=True)

    silent_mp4 = os.path.join(OUT_DIR, "short_silent.mp4")
    final_mp4 = os.path.join(OUT_DIR, "SmallWinFilms_youtube-short_last-40-before-friday.mp4")
    n_frames = int(math.ceil(TOTAL_DUR * FPS))

    ff = subprocess.Popen([
        "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        silent_mp4,
    ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    for fi in range(n_frames):
        render_short_frame(ctx, fi / FPS)
        ff.stdin.write(surf.get_data())
    ff.stdin.close()
    ff.wait()

    subprocess.run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", mix_wav,
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.79:level=false",
        "-shortest", "-movflags", "+faststart", final_mp4,
    ], check=True, stderr=subprocess.DEVNULL)
    print("rendered short:", final_mp4, flush=True)


if __name__ == "__main__":
    main()
