"""Renderer for Money Map 'The Real Receipt' Spoken-Hook Facebook Reel (1080x1920, 33s) + Cover."""
import json
import math
import os
import subprocess
import sys
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rc_common as C
import rc_content
import rc_audio

W, H, FPS = 1080, 1920, 30
TOTAL_DUR = 33.0
OUT_DIR = "/tmp/receipt_out"


def draw_receipt_strip(ctx, x, y, w, h, title, val_big, sub_line, accent, lt):
    """High-impact full-width thermal receipt card with >=50px text inside safe band."""
    tooth = 18
    nt = max(4, int(w // tooth))
    tw = w / nt
    p = C.ease_out(min(1.0, lt / 0.35))
    slide_y = y + (1.0 - p) * 65

    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.45)
    ctx.rectangle(x + 10, slide_y + 12, w, h)
    ctx.fill()

    ctx.move_to(x, slide_y + 8)
    for i in range(nt):
        ctx.line_to(x + (i + 0.5) * tw, slide_y)
        ctx.line_to(x + (i + 1) * tw, slide_y + 8)
    ctx.line_to(x + w, slide_y + h - 8)
    for i in range(nt - 1, -1, -1):
        ctx.line_to(x + (i + 0.5) * tw, slide_y + h)
        ctx.line_to(x + i * tw, slide_y + h - 8)
    ctx.close_path()
    ctx.set_source_rgb(*C.PAPER)
    ctx.fill()

    # Colored auditor accent strip inside receipt
    ctx.set_source_rgb(*accent)
    ctx.rectangle(x + 28, slide_y + 34, w - 56, 12)
    ctx.fill()

    C.draw_text(ctx, title, x + w / 2, slide_y + 124, size=62, color=C.INK, font=C.FONT_HEAD, bold=False, align="center", max_w=w - 64)
    C.draw_text(ctx, val_big, x + w / 2, slide_y + 275, size=138, color=accent, font=C.FONT_HEAD, bold=False, align="center", max_w=w - 64)
    C.draw_wrapped(ctx, sub_line, x + w / 2, slide_y + 365, w - 76, size=50, line_h=60, color=C.INK, font=C.FONT_BODY, bold=True, align="center")
    ctx.restore()


def render_reel_frame(ctx, t):
    C.draw_bg(ctx, W, H, t)

    # Active beat
    beat = rc_content.REEL_BEATS[-1]
    for b in rc_content.REEL_BEATS:
        if t < b[1]:
            beat = b
            break
    t0, t1, bid, head, sub = beat
    lt = max(0.0, t - t0)
    SX, SW = 64, 840  # safe x band 100% clear of FB right icons

    # Top progress strip inside safe band (y=310)
    C.rounded_rect(ctx, SX, 310, SW, 14, 7)
    ctx.set_source_rgba(1, 1, 1, 0.14)
    ctx.fill()
    C.rounded_rect(ctx, SX, 310, SW * C.clamp(t / TOTAL_DUR), 14, 7)
    ctx.set_source_rgb(*C.AMBER)
    ctx.fill()

    if bid == "r_hook":
        # Spoken hook + slamming bill shock on frame 1 (no $0 flash!)
        C.draw_text(ctx, "WHERE DOES YOUR", SX + SW / 2, 425, size=80, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "$2,357 GO?", SX + SW / 2, 560, size=132, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        draw_receipt_strip(ctx, SX, 610, SW, 500, "US AUTO INSURANCE 2026", "+$576 / YR", "ZERO ACCIDENTS. SAME CAR.", C.CRIMSON, lt)
        if lt > 0.35:
            C.draw_stamp(ctx, "BILL AUDIT", SX + SW / 2, 1220, color=C.AMBER, angle=-0.06, scale=1.2)

    elif bid == "r_claims":
        C.draw_text(ctx, "LINE 1 OF YOUR BILL", SX + SW / 2, 410, size=68, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        draw_receipt_strip(ctx, SX, 460, SW, 520, "PAYING ACTUAL CLAIMS", "61 CENTS", "$1,438 PER POLICY COVERS CRASHES & INJURIES", C.AMBER, lt)
        # Animated fill bar below
        p = C.ease_out(min(1.0, lt / 0.9))
        C.rounded_rect(ctx, SX, 1050, SW, 72, 16)
        ctx.set_source_rgba(1, 1, 1, 0.12)
        ctx.fill()
        C.rounded_rect(ctx, SX, 1050, max(30, SW * 0.61 * p), 72, 16)
        ctx.set_source_rgb(*C.AMBER)
        ctx.fill()
        C.draw_text(ctx, "61% OF EVERY $1", SX + SW / 2, 1210, size=60, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    elif bid == "r_sensors":
        C.draw_text(ctx, "WHY CLAIMS JUMPED 50%+", SX + SW / 2, 410, size=68, color=C.CYAN, font=C.FONT_HEAD, bold=False, align="center")
        draw_receipt_strip(ctx, SX, 460, SW, 520, "AVG NEW CAR PRICE", "$50,318", "BUMPER RADAR TURNS $400 DENTS INTO $2,000+", C.CYAN, lt)
        # Pulsing sensor dots bar
        for k in range(5):
            px = SX + 110 + k * 165
            pulse = 0.5 + 0.5 * math.sin(lt * 7.0 + k * 0.9)
            ctx.set_source_rgba(C.CYAN[0], C.CYAN[1], C.CYAN[2], 0.35 + 0.65 * pulse)
            ctx.arc(px, 1085, 28 + 10 * pulse, 0, 2 * math.pi)
            ctx.fill()
        C.draw_text(ctx, "ADAS SENSOR RECALIBRATION", SX + SW / 2, 1210, size=56, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    elif bid == "r_overhead":
        C.draw_text(ctx, "THE OTHER 39 CENTS", SX + SW / 2, 410, size=72, color=C.EMERALD, font=C.FONT_HEAD, bold=False, align="center")
        draw_receipt_strip(ctx, SX, 460, SW, 520, "31c OVERHEAD  |  8c PROFIT", "$45.7B", "2025 RECORD PERSONAL LINES PROFIT", C.EMERALD, lt)
        C.draw_text(ctx, "+$148B TOTAL NET INCOME", SX + SW / 2, 1110, size=62, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "FROM INVESTING YOUR FLOAT", SX + SW / 2, 1195, size=52, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    elif bid == "r_credit":
        C.draw_text(ctx, "THE HIDDEN PENALTY", SX + SW / 2, 410, size=76, color=C.CRIMSON, font=C.FONT_HEAD, bold=False, align="center")
        draw_receipt_strip(ctx, SX, 460, SW, 520, "CLEAN RECORD + POOR CREDIT", "+$1,587", "$3,944 VS $2,357 WITH ZERO CRASHES", C.CRIMSON, lt)
        if lt > 0.4:
            C.draw_stamp(ctx, "BIGGER THAN A CRASH", SX + SW / 2, 1130, color=C.AMBER, angle=-0.06, scale=1.08)

    elif bid == "r_spread":
        C.draw_text(ctx, "WHY YOUR BILL STAYS HIGH", SX + SW / 2, 410, size=70, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        draw_receipt_strip(ctx, SX, 460, SW, 520, "SAME DRIVER • SAME CAR", "$2,000+", "QUOTE GAP ACROSS MAJOR US CARRIERS", C.AMBER, lt)
        C.draw_text(ctx, "RENEWALS RARELY DROP ALONE", SX + SW / 2, 1140, size=56, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    else:
        C.draw_text(ctx, "NEXT RECEIPT THURSDAY", SX + SW / 2, 430, size=72, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        draw_receipt_strip(ctx, SX, 490, SW, 520, "HIDDEN HOTEL FEES", "$120 -> $189", "FOLLOW MONEY MAP FOR MORE BILL AUDITS", C.CRIMSON, lt)
        C.draw_text(ctx, "WHAT DO YOU PAY A YEAR?", SX + SW / 2, 1155, size=60, color=C.EMERALD, font=C.FONT_HEAD, bold=False, align="center")


def render_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    C.draw_bg(ctx, W, H, 0.5)
    SX, SW = 64, 952
    C.draw_text(ctx, "YOUR $2,357 BILL:", W / 2, 420, size=104, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "WHERE DOES IT GO?", W / 2, 550, size=110, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
    draw_receipt_strip(ctx, SX, 610, SW, 510, "CAR INSURANCE AUDIT", "+32% HIKE", "ZERO ACCIDENTS. SAME CAR.", C.CRIMSON, 1.0)
    C.draw_stamp(ctx, "THE REAL RECEIPT", W / 2, 1235, color=C.AMBER, angle=-0.05, scale=1.18)
    surf.write_to_png(out_png)
    print("saved reel cover:", out_png, flush=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    meta = json.load(open(os.path.join(HERE, "vo_reel", "voice.json")))
    timings = meta["timings"]

    cover_p = os.path.join(OUT_DIR, "MoneyMap_facebook-reel_car-insurance-receipt_cover.png")
    render_cover(cover_p)

    stamp_times = [0.25, 4.5, 9.5, 14.5, 19.5, 24.5, 29.0]
    mix_wav = os.path.join(OUT_DIR, "reel_mix.wav")
    rc_audio.mix_audio(timings, TOTAL_DUR, mix_wav, style="reel_groove", stamp_times=stamp_times)

    silent_mp4 = os.path.join(OUT_DIR, "reel_silent.mp4")
    final_mp4 = os.path.join(OUT_DIR, "MoneyMap_facebook-reel_car-insurance-receipt.mp4")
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
        render_reel_frame(ctx, fi / FPS)
        ff.stdin.write(surf.get_data())
    ff.stdin.close()
    ff.wait()

    subprocess.run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", mix_wav,
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.79:level=false",
        "-shortest", "-movflags", "+faststart", final_mp4,
    ], check=True, stderr=subprocess.DEVNULL)
    print("rendered reel:", final_mp4, flush=True)


if __name__ == "__main__":
    main()
