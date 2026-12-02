"""Small Win Films Film 9 Short (YouTube Short, 9:16, 31s): 'The Apartment With One Chair'."""
import math
import os
import subprocess
import sys
import cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_common as C
import oc_audio as A

W, H = 1080, 1920
FPS = 30
DUR = 31.0
OUT_DIR = "/tmp/oc_out"
MP4_OUT = os.path.join(OUT_DIR, "SmallWinFilms_youtube-short_apartment-with-one-chair.mp4")
COVER_OUT = os.path.join(OUT_DIR, "SmallWinFilms_youtube-short_apartment-with-one-chair_cover.png")

# Safe band strictly clear of red overlays on 3_safe_zone.png
SX = 64
SW = 840
CX = SX + SW / 2


def draw_safe_card(ctx, y, h, accent, bg=C.NAVY_TEXT):
    C.rounded_rect(ctx, SX, y, SW, h, 24)
    ctx.set_source_rgb(*bg)
    ctx.fill_preserve()
    ctx.set_source_rgb(*accent)
    ctx.set_line_width(6)
    ctx.stroke()


def render_frame(ctx, t):
    warm = C.clamp(t / 28.0)
    C.draw_studio_bg(ctx, W, H, t, warm_progress=warm)

    if t < 3.2:
        # 0.0 - 3.2s: 3-layer catchy hook (Hard Rule 17)
        draw_safe_card(ctx, 330, 980, C.TERRACOTTA)
        C.draw_text(ctx, "DAY 1. ONE CHAIR.", CX, 460, size=94, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "$62 LEFT AFTER RENT.", CX, 560, size=66, color=C.SUNBEAM, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_chair(ctx, CX, 830, scale=1.75, col=C.TERRACOTTA)
        C.draw_text(ctx, "NO BED. NO TABLE.", CX, 1110, size=62, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "WAIT FOR DAY 90.", CX, 1210, size=68, color=C.TERRACOTTA, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)

    elif t < 10.0:
        draw_safe_card(ctx, 330, 980, C.TERRACOTTA, bg=C.WHITE)
        C.draw_text(ctx, "DAY 1 • EMPTY FLOOR", CX, 445, size=64, color=C.TERRACOTTA, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_chair(ctx, CX, 770, scale=1.8, col=C.TERRACOTTA)
        C.draw_text(ctx, "NO CREDIT CARD DEBT.", CX, 1085, size=62, color=C.NAVY_TEXT, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "ONE PIECE PER PAYDAY.", CX, 1185, size=60, color=C.SAGE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)

    elif t < 17.0:
        draw_safe_card(ctx, 330, 980, C.AMBER, bg=C.NAVY_TEXT)
        C.draw_text(ctx, "DAY 21 • $14 LAMP", CX, 445, size=72, color=C.SUNBEAM, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_lamp(ctx, CX, 790, scale=1.9, t=t)
        C.draw_text(ctx, "CARRIED IT HOME ON THE BUS.", CX, 1095, size=56, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "WHOLE ROOM FELT WARM.", CX, 1190, size=58, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)

    elif t < 23.5:
        draw_safe_card(ctx, 330, 980, C.SAGE, bg=C.WHITE)
        C.draw_text(ctx, "DAY 60 • QUIET PRIDE", CX, 445, size=72, color=C.SAGE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_plant(ctx, CX, 800, scale=2.1, t=t)
        C.draw_text(ctx, "A PLANT. A SHELF. A RUG.", CX, 1095, size=60, color=C.NAVY_TEXT, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "OWNED EVERY INCH IN CASH.", CX, 1190, size=56, color=C.SAGE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)

    elif t < 27.5:
        draw_safe_card(ctx, 330, 980, C.TERRACOTTA, bg=C.NAVY_TEXT)
        C.draw_text(ctx, "DAY 90 • SECOND CHAIR", CX, 445, size=70, color=C.SUNBEAM, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_chair(ctx, CX - 175, 790, scale=1.45, col=C.TERRACOTTA)
        C.draw_chair(ctx, CX + 175, 790, scale=1.45, col=C.SAGE)
        C.draw_text(ctx, "TEXTED HIS BEST FRIEND:", CX, 1085, size=56, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "\"DINNER'S AT 7.\"", CX, 1190, size=72, color=C.SUNBEAM, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)

    else:
        draw_safe_card(ctx, 330, 980, C.SAGE, bg=C.NAVY_TEXT)
        C.draw_text(ctx, "WATCH FULL 3-MIN FILM", CX, 480, size=68, color=C.SUNBEAM, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "NEXT FILM SUNDAY", CX, 660, size=58, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "2:14 AM.", CX, 825, size=112, color=C.TERRACOTTA, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "NOBODY CLAPPED.", CX, 955, size=76, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)
        C.draw_text(ctx, "LINKED BELOW • SUBSCRIBE", CX, 1170, size=54, color=C.SUNBEAM, font=C.FONT_HEAD, bold=False, align="center", max_w=SW - 56)


def make_cover():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    C.draw_studio_bg(ctx, W, H, 1.0, warm_progress=0.35)
    C.rounded_rect(ctx, 76, 360, 928, 760, 28)
    ctx.set_source_rgb(*C.NAVY_TEXT)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.TERRACOTTA)
    ctx.set_line_width(7)
    ctx.stroke()

    C.draw_text(ctx, "DAY 1. ONE CHAIR.", W / 2, 500, size=104, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "$62 LEFT AFTER RENT.", W / 2, 620, size=74, color=C.SUNBEAM, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_chair(ctx, W / 2, 835, scale=1.35, col=C.TERRACOTTA)
    C.draw_text(ctx, "WHAT DID HE BUY ON DAY 90?", W / 2, 1045, size=62, color=C.TERRACOTTA, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "SMALL WIN FILMS", W / 2, 1230, size=48, color=C.NAVY_TEXT, font=C.FONT_HEAD, bold=False, align="center")
    surf.write_to_png(COVER_OUT)
    print("saved cover:", COVER_OUT)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    make_cover()
    wav_path = os.path.join(OUT_DIR, "oc_short.wav")
    A.synth_score(DUR, wav_path, is_short=True)

    raw_mp4 = os.path.join(OUT_DIR, "oc_short_raw.mp4")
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
