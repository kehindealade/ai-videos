"""Renderer for Small Win Films Film 8: 'He Kept the Receipt for Four Years' (1920x1080, 3:00 Long) + Thumbnail."""
import math
import os
import subprocess
import sys
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r4y_common as C
import r4y_audio

W, H, FPS = 1920, 1080, 30
TOTAL_DUR = 180.0
OUT_DIR = "/tmp/r4y_out"

RECEIPT_LINES = [
    ("BLACK COFFEE", "$3.20"),
    ("PLAIN TOAST", "$4.50"),
    ("SOUP BOWL", "$6.50"),
]


def render_frame(ctx, t):
    if t < 5.0:
        # 0:00 - 0:05 COLD OPEN (1.3s 3-layer catchy hook!)
        C.draw_diner_bg(ctx, W, H, t, warm=False)
        C.draw_text(ctx, "HE KEPT THIS RECEIPT 4 YEARS.", W / 2, 140, size=94, color=C.NEON_WARM, font=C.FONT_HEAD, bold=False, align="center")
        # Mirror frame with taped $14.20 receipt gently swaying
        C.rounded_rect(ctx, 260, 195, 1400, 690, 28)
        ctx.set_source_rgb(*C.MIRROR_GLASS)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.CHROME)
        ctx.set_line_width(12)
        ctx.stroke()

        C.draw_taped_receipt(ctx, 430, 265, 420, 520, RECEIPT_LINES, "$14.20", angle=-0.04 + 0.015 * math.sin(t * 2.5), t=t)
        C.draw_text(ctx, "TAPED TO HIS MIRROR", 1240, 415, size=62, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "1,460 MORNINGS.", 1240, 525, size=82, color=C.NEON_ROSE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "WHY?", 1240, 675, size=124, color=C.NEON_WARM, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_caption(ctx, "Four years ago, he only had $16 left.", W, H - 76)

    elif t < 30.0:
        # 0:05 - 0:30 FOUR YEARS EARLIER: NIGHT DINER COUNTER ($16 LEFT)
        lt = t - 5.0
        C.draw_diner_bg(ctx, W, H, t, warm=False)
        C.draw_year_badge(ctx, W - 420, 46, "YEAR 1 • 11:40 PM", C.NEON_ROSE)
        C.draw_text(ctx, "FOUR YEARS EARLIER", 84, 136, size=78, color=C.WHITE, font=C.FONT_HEAD, bold=False)

        # Diner counter bar
        ctx.set_source_rgb(0.24, 0.16, 0.20)
        ctx.rectangle(0, 660, W, 420)
        ctx.fill()
        ctx.set_source_rgb(*C.CHROME)
        ctx.rectangle(0, 648, W, 16)
        ctx.fill()

        # Left: Phone showing $16.00 left + rejection email
        C.rounded_rect(ctx, 110, 210, 620, 390, 24)
        ctx.set_source_rgb(0.08, 0.09, 0.12)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.NEON_ROSE)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_text(ctx, "CHECKING BALANCE", 420, 285, size=30, color=C.CHROME, font=C.FONT_MONO, align="center")
        C.draw_text(ctx, "$16.00", 420, 425, size=128, color=C.NEON_ROSE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "3RD JOB REJECTION TODAY", 420, 520, size=36, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

        # Right: Steaming coffee mug & $14.20 check on counter
        C.draw_coffee_mug(ctx, 1080, 565, r=76, t=t)
        C.draw_taped_receipt(ctx, 1310, 200, 430, 430, RECEIPT_LINES, "$14.20", angle=0.05, t=t, taped=False)
        C.draw_caption(ctx, "Late-night diner counter. $16.00 left. A $14.20 bill.", W, H - 76)

    elif t < 62.0:
        # 0:30 - 1:02 THE STRANGER SLIDES A $20 BILL UNDER HIS MUG
        lt = t - 30.0
        C.draw_diner_bg(ctx, W, H, t, warm=True)
        C.draw_year_badge(ctx, W - 420, 46, "YEAR 1 • THE COUNTER", C.MINT_BILL)
        C.draw_text(ctx, "THE STRANGER ONE STOOL OVER", 84, 136, size=74, color=C.NEON_WARM, font=C.FONT_HEAD, bold=False)

        ctx.set_source_rgb(0.28, 0.19, 0.16)
        ctx.rectangle(0, 660, W, 420)
        ctx.fill()
        ctx.set_source_rgb(*C.CHROME)
        ctx.rectangle(0, 648, W, 16)
        ctx.fill()

        # Animated $20 bill sliding smoothly from right to under the coffee mug!
        p = C.ease_out(C.clamp((lt - 2.0) / 3.5))
        bx = 1480 - p * 600
        C.draw_twenty_bill(ctx, bx, 610, 290, 135, angle=-0.05 * (1 - p))
        C.draw_coffee_mug(ctx, 960, 550, r=82, t=t)

        # Stranger's note card
        if lt > 7.5:
            C.rounded_rect(ctx, 110, 220, 680, 340, 22)
            ctx.set_source_rgb(*C.CREAM)
            ctx.fill_preserve()
            ctx.set_source_rgb(*C.INK)
            ctx.set_line_width(5)
            ctx.stroke()
            C.draw_text(ctx, "THE STRANGER STOOD UP,", 450, 325, size=48, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")
            C.draw_text(ctx, "TAPPED THE COUNTER,", 450, 405, size=48, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")
            C.draw_text(ctx, "AND WALKED OUT.", 450, 485, size=56, color=C.MINT_BILL, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_caption(ctx, "No lecture. No name. Just a $20 bill under his coffee mug.", W, H - 76)

    elif t < 110.0:
        # 1:02 - 1:50 YEARS 1 TO 4: EVERY HARD MORNING AT THE MIRROR
        lt = t - 62.0
        yr = 1 + min(3, int(lt // 12.0))
        C.draw_diner_bg(ctx, W, H, t, warm=(yr >= 3))
        C.draw_year_badge(ctx, W - 420, 46, f"YEAR {yr} OF 4", C.NEON_WARM)
        C.draw_text(ctx, f"YEAR {yr}: STILL ON THE MIRROR", 84, 136, size=76, color=C.WHITE, font=C.FONT_HEAD, bold=False)

        # Mirror with taped receipt + milestone cards climbing each year
        C.rounded_rect(ctx, 84, 195, 620, 670, 26)
        ctx.set_source_rgb(*C.MIRROR_GLASS)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.CHROME)
        ctx.set_line_width(10)
        ctx.stroke()
        C.draw_taped_receipt(ctx, 185, 250, 420, 540, RECEIPT_LINES, "$14.20", angle=-0.03, t=t)

        milestones = [
            ("YEAR 1", "NIGHT-SHIFT DISHWASHER • KEPT GOING", C.NEON_ROSE),
            ("YEAR 2", "EVENING CLASSES • 2ND REJECTION • STAYED", C.NEON_WARM),
            ("YEAR 3", "FIRST STUDIO APARTMENT • STILL TAPED UP", C.CHROME),
            ("YEAR 4", "FIRST REAL OFFER • FIRST FULL PAYCHECK", C.MINT_BILL),
        ]
        my = 225
        for idx, (y_lbl, txt, col) in enumerate(milestones):
            active = (idx + 1) <= yr
            alpha = 1.0 if active else 0.22
            C.rounded_rect(ctx, 770, my, 1060, 135, 18)
            ctx.set_source_rgba(0.10, 0.08, 0.11, 0.90 * alpha)
            ctx.fill_preserve()
            ctx.set_source_rgba(col[0], col[1], col[2], alpha)
            ctx.set_line_width(4 if (idx + 1) == yr else 2)
            ctx.stroke()
            C.draw_text(ctx, y_lbl, 815, my + 56, size=36, color=(col[0], col[1], col[2], alpha), font=C.FONT_HEAD, bold=False)
            C.draw_text(ctx, txt, 815, my + 106, size=36, color=(C.WHITE[0], C.WHITE[1], C.WHITE[2], alpha), font=C.FONT_HEAD, bold=False)
            my += 162

        caps = [
            "Year 1: Whenever he wanted to quit, he looked at the mirror.",
            "Year 2: Late nights, long shifts, same faded receipt.",
            "Year 3: A new apartment. First thing he taped up.",
            "Year 4: Friday afternoon. His first real paycheck lands.",
        ]
        C.draw_caption(ctx, caps[yr - 1], W, H - 76)

    elif t < 168.0:
        # 1:50 - 2:48 FULL CIRCLE: BACK AT THE SAME DINER COUNTER
        lt = t - 110.0
        C.draw_diner_bg(ctx, W, H, t, warm=True)
        C.draw_year_badge(ctx, W - 420, 46, "YEAR 4 • 11:40 PM", C.MINT_BILL)
        C.draw_text(ctx, "BACK AT THE SAME COUNTER", 84, 136, size=78, color=C.NEON_WARM, font=C.FONT_HEAD, bold=False)

        ctx.set_source_rgb(0.30, 0.20, 0.16)
        ctx.rectangle(0, 660, W, 420)
        ctx.fill()
        ctx.set_source_rgb(*C.CHROME)
        ctx.rectangle(0, 648, W, 16)
        ctx.fill()

        # Left: He gently peels the old $14.20 receipt off and folds it into his pocket
        C.draw_taped_receipt(ctx, 140, 220, 410, 410, RECEIPT_LINES, "$14.20", angle=-0.04, t=t, taped=False)
        C.draw_text(ctx, "PAID FORWARD", 345, 760, size=62, color=C.MINT_BILL, font=C.FONT_HEAD, bold=False, align="center")

        # Right: He slides a fresh $20 bill under someone else's steaming coffee mug!
        p = C.ease_out(C.clamp((lt - 6.0) / 4.0))
        bx = 760 + p * 440
        C.draw_twenty_bill(ctx, bx, 608, 300, 138, angle=0.04 * (1 - p))
        C.draw_coffee_mug(ctx, 1350, 548, r=84, t=t)

        if lt > 16.0:
            C.rounded_rect(ctx, 760, 220, 960, 230, 22)
            ctx.set_source_rgba(0.08, 0.14, 0.11, 0.90)
            ctx.fill_preserve()
            ctx.set_source_rgb(*C.MINT_BILL)
            ctx.set_line_width(5)
            ctx.stroke()
            C.draw_text(ctx, "HE SLID A $20 UNDER A STRANGER'S MUG,", 1240, 315, size=48, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
            C.draw_text(ctx, "TAPPED THE COUNTER, AND SMILED.", 1240, 395, size=50, color=C.NEON_WARM, font=C.FONT_HEAD, bold=False, align="center")

        C.draw_caption(ctx, "Some receipts are not about what you spent. They are about who kept you going.", W, H - 76)

    else:
        # 2:48 - 3:00 SERIES CLIFFHANGER END CARD
        C.draw_diner_bg(ctx, W, H, t, warm=False)
        C.rounded_rect(ctx, 220, 170, W - 440, 680, 28)
        ctx.set_source_rgb(*C.DINER_WALL)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.NEON_WARM)
        ctx.set_line_width(6)
        ctx.stroke()
        C.draw_text(ctx, "NEXT FILM THURSDAY", W / 2, 290, size=46, color=C.NEON_WARM, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "THE APARTMENT WITH", W / 2, 430, size=92, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "ONE CHAIR.", W / 2, 540, size=98, color=C.NEON_ROSE, font=C.FONT_HEAD, bold=False, align="center")
        C.rounded_rect(ctx, W / 2 - 310, 625, 620, 108, 54)
        ctx.set_source_rgb(*C.MINT_BILL)
        ctx.fill()
        C.draw_text(ctx, "SUBSCRIBE  •  SMALL WIN FILMS", W / 2, 696, size=42, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")


def render_thumbnail(out_png):
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, TH)
    ctx = cairo.Context(surf)
    C.draw_diner_bg(ctx, TW, TH, 1.0, warm=False)

    C.draw_text(ctx, "KEPT IT FOR", 64, 175, size=112, color=C.WHITE, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "4 YEARS.", 64, 315, size=136, color=C.NEON_WARM, font=C.FONT_HEAD, bold=False)

    C.rounded_rect(ctx, 64, 375, 450, 96, 16)
    ctx.set_source_rgb(*C.NEON_ROSE)
    ctx.fill()
    C.draw_text(ctx, "WHY THIS RECEIPT?", 289, 442, size=52, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "SMALL WIN FILMS", 64, 650, size=36, color=C.CREAM, font=C.FONT_HEAD, bold=False)

    # Right: tilted taped $14.20 diner receipt + peeking $20 corner
    C.draw_twenty_bill(ctx, 970, 490, 240, 115, angle=0.14)
    C.draw_taped_receipt(ctx, 735, 95, 410, 520, RECEIPT_LINES, "$14.20", angle=-0.06, t=1.0, taped=True)

    surf.write_to_png(out_png)
    print("saved thumbnail:", out_png, flush=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    n_frames = int(math.ceil(TOTAL_DUR * FPS))

    if len(sys.argv) >= 4 and sys.argv[1] == "part":
        f0, f1, out_p = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        ff = subprocess.Popen([
            "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-pix_fmt", "yuv420p",
            out_p,
        ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        for fi in range(f0, min(f1, n_frames)):
            render_frame(ctx, fi / FPS)
            ff.stdin.write(surf.get_data())
        ff.stdin.close()
        ff.wait()
        if ff.returncode != 0:
            raise SystemExit(f"part failed: {out_p}")
        return

    thumb_p = os.path.join(OUT_DIR, "SmallWinFilms_youtube_kept-receipt-four-years_thumb.png")
    render_thumbnail(thumb_p)
    mix_wav = os.path.join(OUT_DIR, "r4y_score.wav")
    r4y_audio.synth_score(TOTAL_DUR, mix_wav, is_short=False)

    mid = n_frames // 2
    p0 = os.path.join(OUT_DIR, "r4y_p0.mp4")
    p1 = os.path.join(OUT_DIR, "r4y_p1.mp4")
    proc0 = subprocess.Popen([sys.executable, __file__, "part", "0", str(mid), p0])
    proc1 = subprocess.Popen([sys.executable, __file__, "part", str(mid), str(n_frames), p1])
    proc0.wait()
    proc1.wait()
    if proc0.returncode != 0 or proc1.returncode != 0:
        raise SystemExit("parallel render failed")

    lst = os.path.join(OUT_DIR, "r4y_parts.txt")
    with open(lst, "w") as f:
        f.write(f"file '{p0}'\nfile '{p1}'\n")
    silent_mp4 = os.path.join(OUT_DIR, "r4y_silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent_mp4], check=True, stderr=subprocess.DEVNULL)

    final_mp4 = os.path.join(OUT_DIR, "SmallWinFilms_youtube_kept-receipt-four-years.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", mix_wav,
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.79:level=false",
        "-shortest", "-movflags", "+faststart", final_mp4,
    ], check=True, stderr=subprocess.DEVNULL)
    print("rendered long:", final_mp4, flush=True)


if __name__ == "__main__":
    main()
