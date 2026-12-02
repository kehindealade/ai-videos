"""Renderer for Small Win Films Film 8 companion Short: 'He Kept a $14 Receipt for 4 Years' (1080x1920, 31s) + Cover."""
import math
import os
import subprocess
import sys
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r4y_common as C
import r4y_audio

W, H, FPS = 1080, 1920, 30
TOTAL_DUR = 31.0
OUT_DIR = "/tmp/r4y_out"


def draw_story_card(ctx, x, y, w, h, top_tag, big_txt, sub_txt, accent, lt):
    p = C.ease_out(min(1.0, lt / 0.30))
    sy = y + (1.0 - p) * 55
    C.rounded_rect(ctx, x + 10, sy + 12, w, h, 24)
    ctx.set_source_rgba(0, 0, 0, 0.45)
    ctx.fill()
    C.rounded_rect(ctx, x, sy, w, h, 24)
    ctx.set_source_rgb(*C.CREAM)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.INK)
    ctx.set_line_width(6)
    ctx.stroke()

    ctx.set_source_rgb(*accent)
    ctx.rectangle(x + 28, sy + 28, w - 56, 14)
    ctx.fill()

    C.draw_text(ctx, top_tag, x + w / 2, sy + 115, size=58, color=C.INK, font=C.FONT_HEAD, bold=False, align="center", max_w=w - 60)
    C.draw_text(ctx, big_txt, x + w / 2, sy + 275, size=136, color=accent, font=C.FONT_HEAD, bold=False, align="center", max_w=w - 60)
    C.draw_text(ctx, sub_txt, x + w / 2, sy + 375, size=52, color=C.INK, font=C.FONT_HEAD, bold=False, align="center", max_w=w - 60)


def render_short_frame(ctx, t):
    SX, SW = 64, 840
    C.draw_diner_bg(ctx, W, H, t, warm=(t >= 19.0))

    if t < 4.5:
        C.draw_text(ctx, "HE KEPT THIS", SX + SW / 2, 420, size=104, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "RECEIPT 4 YEARS.", SX + SW / 2, 545, size=94, color=C.NEON_WARM, font=C.FONT_HEAD, bold=False, align="center")
        draw_story_card(ctx, SX, 600, SW, 450, "TAPED TO HIS MIRROR", "$14.20", "1,460 MORNINGS. WHY?", C.NEON_ROSE, t)
        C.draw_text(ctx, "WAIT FOR YEAR 4.", SX + SW / 2, 1185, size=60, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    elif t < 9.5:
        lt = t - 4.5
        C.draw_text(ctx, "YEAR 1 • 11:40 PM", SX + SW / 2, 410, size=82, color=C.NEON_ROSE, font=C.FONT_HEAD, bold=False, align="center")
        draw_story_card(ctx, SX, 470, SW, 460, "MIDNIGHT DINER", "$16.00", "3RD REJECTION. LAST $16.", C.NEON_ROSE, lt)
        C.draw_text(ctx, "HIS BILL WAS $14.20.", SX + SW / 2, 1085, size=64, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    elif t < 15.0:
        lt = t - 9.5
        C.draw_text(ctx, "ONE STOOL OVER...", SX + SW / 2, 410, size=82, color=C.MINT_BILL, font=C.FONT_HEAD, bold=False, align="center")
        draw_story_card(ctx, SX, 470, SW, 460, "A STRANGER SLID", "$20.00", "UNDER HIS COFFEE MUG.", C.MINT_BILL, lt)
        C.draw_text(ctx, "NO NAME. JUST WALKED OUT.", SX + SW / 2, 1085, size=58, color=C.NEON_WARM, font=C.FONT_HEAD, bold=False, align="center")

    elif t < 20.5:
        lt = t - 15.0
        C.draw_text(ctx, "EVERY HARD MORNING", SX + SW / 2, 410, size=80, color=C.NEON_WARM, font=C.FONT_HEAD, bold=False, align="center")
        draw_story_card(ctx, SX, 470, SW, 460, "NIGHT SHIFTS • 4 YEARS", "KEPT GOING", "TAPED TO HIS MIRROR.", C.NEON_WARM, lt)
        C.draw_text(ctx, "UNTIL HIS FIRST PAYCHECK.", SX + SW / 2, 1085, size=58, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    elif t < 26.5:
        lt = t - 20.5
        C.draw_text(ctx, "YEAR 4 • SAME DINER", SX + SW / 2, 410, size=80, color=C.MINT_BILL, font=C.FONT_HEAD, bold=False, align="center")
        draw_story_card(ctx, SX, 470, SW, 460, "HE SLID A FRESH", "$20.00", "UNDER A STRANGER'S MUG.", C.MINT_BILL, lt)
        C.draw_text(ctx, "PAID FORWARD.", SX + SW / 2, 1085, size=68, color=C.NEON_WARM, font=C.FONT_HEAD, bold=False, align="center")

    else:
        lt = t - 26.5
        C.draw_text(ctx, "WATCH FULL 3-MIN FILM", SX + SW / 2, 420, size=76, color=C.MINT_BILL, font=C.FONT_HEAD, bold=False, align="center")
        draw_story_card(ctx, SX, 480, SW, 450, "NEXT FILM THURSDAY", "ONE CHAIR", "EMPTY APARTMENT. DAY 1.", C.NEON_ROSE, lt)
        C.draw_text(ctx, "LINKED BELOW • SUBSCRIBE", SX + SW / 2, 1085, size=58, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    C.rounded_rect(ctx, SX, 310, SW, 12, 6)
    ctx.set_source_rgba(1, 1, 1, 0.16)
    ctx.fill()
    C.rounded_rect(ctx, SX, 310, SW * C.clamp(t / TOTAL_DUR), 12, 6)
    ctx.set_source_rgb(*C.NEON_WARM)
    ctx.fill()


def render_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    C.draw_diner_bg(ctx, W, H, 0.8, warm=False)
    SX, SW = 64, 952
    C.draw_text(ctx, "KEPT IT FOR", W / 2, 430, size=116, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "FOUR YEARS.", W / 2, 560, size=122, color=C.NEON_WARM, font=C.FONT_HEAD, bold=False, align="center")
    draw_story_card(ctx, SX, 620, SW, 470, "MIDNIGHT DINER RECEIPT", "$14.20", "WHY DID HE NEVER THROW IT OUT?", C.NEON_ROSE, 1.0)
    C.draw_text(ctx, "SMALL WIN FILMS", W / 2, 1220, size=56, color=C.CREAM, font=C.FONT_HEAD, bold=False, align="center")
    surf.write_to_png(out_png)
    print("saved short cover:", out_png, flush=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    cover_p = os.path.join(OUT_DIR, "SmallWinFilms_youtube-short_kept-receipt-four-years_cover.png")
    render_cover(cover_p)

    mix_wav = os.path.join(OUT_DIR, "r4y_short_score.wav")
    r4y_audio.synth_score(TOTAL_DUR, mix_wav, is_short=True)

    silent_mp4 = os.path.join(OUT_DIR, "r4y_short_silent.mp4")
    final_mp4 = os.path.join(OUT_DIR, "SmallWinFilms_youtube-short_kept-receipt-four-years.mp4")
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
