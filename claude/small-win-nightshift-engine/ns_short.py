"""Small Win Films Film 10 Short (YouTube Short, 9:16, 31s): 'Nobody Clapped When He Clocked Out'."""
import os
import subprocess
import sys
import cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_common as C
import ns_audio as A

W, H = 1080, 1920
FPS = 30
DUR = 31.0
OUT_DIR = "/tmp/ns_out"
MP4_OUT = os.path.join(OUT_DIR, "SmallWinFilms_youtube-short_nobody-clapped-clocked-out.mp4")
COVER_OUT = os.path.join(OUT_DIR, "SmallWinFilms_youtube-short_nobody-clapped-clocked-out_cover.png")

SX = 64
SW = 840
CX = SX + SW / 2


def draw_safe_card(ctx, y, h, accent):
    C.rounded_rect(ctx, SX, y, SW, h, 24)
    ctx.set_source_rgb(*C.CARD_DARK)
    ctx.fill_preserve()
    ctx.set_source_rgb(*accent)
    ctx.set_line_width(6)
    ctx.stroke()


def render_frame(ctx, t):
    dawn = C.clamp((t - 17.0) / 8.0)
    C.draw_warehouse_bg(ctx, W, H, t, dawn=dawn)

    if t < 3.2:
        draw_safe_card(ctx, 330, 980, C.SAFETY_YEL)
        C.draw_text(ctx, "2:14 AM.", CX, 465, size=120, color=C.SAFETY_YEL, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "NOBODY CLAPPED.", CX, 585, size=94, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_punch_clock(ctx, CX, 835, "02:14 AM", "SHIFT #412", scale=1.25, accent=C.SAFETY_YEL, t=t)
        C.draw_text(ctx, "WAIT FOR MONDAY NIGHT.", CX, 1185, size=66, color=C.AMBER_DAWN, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)

    elif t < 10.5:
        draw_safe_card(ctx, 330, 980, C.AMBER_DAWN)
        C.draw_text(ctx, "EVERY SINGLE NIGHT", CX, 455, size=68, color=C.SAFETY_YEL, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_coffee_pot(ctx, CX, 770, scale=1.95, t=t)
        C.draw_text(ctx, "FIXED THE DOCK RAMP.", CX, 1085, size=64, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "BREWED COFFEE FOR 6 AM.", CX, 1185, size=60, color=C.GOLD_LIGHT, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)

    elif t < 17.0:
        draw_safe_card(ctx, 330, 980, C.RED_ALERT)
        C.draw_text(ctx, "FRIDAY • LAYOFF MEMO", CX, 470, size=68, color=C.RED_ALERT, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "NIGHT SHIFT", CX, 680, size=96, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "RESTRUCTURING.", CX, 800, size=86, color=C.RED_ALERT, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "HE THOUGHT NOBODY", CX, 1055, size=62, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "EVEN KNEW HIS NAME.", CX, 1155, size=62, color=C.SAFETY_YEL, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)

    elif t < 24.0:
        draw_safe_card(ctx, 330, 980, C.GOLD_LIGHT)
        C.draw_text(ctx, "MONDAY • 2:14 AM", CX, 465, size=74, color=C.GOLD_LIGHT, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "ALL 14 FROM 6 AM", CX, 665, size=78, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "SHOWED UP EARLY.", CX, 780, size=78, color=C.AMBER_DAWN, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "HOLDING FRESH COFFEE", CX, 1030, size=60, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "& A DAY-SHIFT LEAD BADGE.", CX, 1135, size=58, color=C.MINT_OK, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)

    elif t < 27.5:
        draw_safe_card(ctx, 330, 980, C.MINT_OK)
        C.draw_text(ctx, "QUIET WORK", CX, 650, size=104, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "ALWAYS SPEAKS.", CX, 795, size=98, color=C.GOLD_LIGHT, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "\"WE ALWAYS KNEW.\"", CX, 1040, size=70, color=C.MINT_OK, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)

    else:
        draw_safe_card(ctx, 330, 980, C.GOLD_LIGHT)
        C.draw_text(ctx, "WATCH FULL 3-MIN FILM", CX, 500, size=68, color=C.GOLD_LIGHT, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "NEW FILMS EVERY WEEK", CX, 710, size=64, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "SMALL WIN FILMS", CX, 860, size=88, color=C.AMBER_DAWN, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "LINKED BELOW • SUBSCRIBE", CX, 1130, size=56, color=C.SAFETY_YEL, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)


def make_cover():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    C.draw_warehouse_bg(ctx, W, H, 0.5, dawn=0.25)
    C.rounded_rect(ctx, 76, 360, 928, 760, 28)
    ctx.set_source_rgb(*C.CARD_DARK)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.SAFETY_YEL)
    ctx.set_line_width(7)
    ctx.stroke()

    C.draw_text(ctx, "2:14 AM.", W / 2, 515, size=132, color=C.SAFETY_YEL, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "NOBODY CLAPPED.", W / 2, 650, size=98, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "412 NIGHT SHIFTS ALONE.", W / 2, 815, size=66, color=C.GOLD_LIGHT, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "WHAT HAPPENED MONDAY?", W / 2, 960, size=66, color=C.AMBER_DAWN, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "SMALL WIN FILMS", W / 2, 1230, size=48, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
    surf.write_to_png(COVER_OUT)
    print("saved cover:", COVER_OUT)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    make_cover()
    wav_path = os.path.join(OUT_DIR, "ns_short.wav")
    A.synth_score(DUR, wav_path, is_short=True)

    raw_mp4 = os.path.join(OUT_DIR, "ns_short_raw.mp4")
    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-pix_fmt", "yuv420p",
        raw_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    for fi in range(int(DUR * FPS)):
        render_frame(ctx, fi / FPS)
        surf.flush()
        proc.stdin.write(surf.get_data())
    proc.stdin.close()
    proc.wait()

    subprocess.run([
        "ffmpeg", "-y", "-i", raw_mp4, "-i", wav_path,
        "-map", "0:v", "-map", "1:a", "-c:v", "copy",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.80:level=false:attack=5:release=50",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest",
        MP4_OUT,
    ], check=True)
    print("rendered:", MP4_OUT)


if __name__ == "__main__":
    main()
