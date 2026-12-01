"""Renderer for Money Map 'The Real Receipt' Ep 1 YouTube Short (1080x1920) + Cover."""
import json
import math
import os
import subprocess
import sys
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rc_common as C
import rc_audio

W, H, FPS = 1080, 1920, 30
OUT_DIR = "/tmp/receipt_out"


def draw_vert_receipt_card(ctx, x, y, w, h, header, rows, highlight_idx=None, lt=0.0):
    """Vertical receipt card with EVERY text >= 50px inside safe band (y 300..1340)."""
    tooth = 18
    nt = max(4, int(w // tooth))
    tw = w / nt
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.45)
    ctx.rectangle(x + 10, y + 12, w, h)
    ctx.fill()

    ctx.move_to(x, y + 8)
    for i in range(nt):
        ctx.line_to(x + (i + 0.5) * tw, y)
        ctx.line_to(x + (i + 1) * tw, y + 8)
    ctx.line_to(x + w, y + h - 8)
    for i in range(nt - 1, -1, -1):
        ctx.line_to(x + (i + 0.5) * tw, y + h)
        ctx.line_to(x + i * tw, y + h - 8)
    ctx.close_path()
    ctx.set_source_rgb(*C.PAPER)
    ctx.fill()

    pad = 34
    C.draw_text(ctx, header, x + w / 2, y + 72, size=56, color=C.INK, font=C.FONT_HEAD, bold=False, align="center", max_w=w - pad * 2)

    ctx.set_source_rgb(*C.INK_MUTED)
    ctx.set_line_width(3)
    ctx.set_dash([10, 8])
    ctx.move_to(x + pad, y + 98)
    ctx.line_to(x + w - pad, y + 98)
    ctx.stroke()
    ctx.set_dash([])

    cy = y + 178
    for idx, (lbl, val, acc) in enumerate(rows):
        if highlight_idx is not None and idx == highlight_idx:
            sweep = C.ease_out(min(1.0, lt / 0.35))
            hl = acc if acc else C.AMBER
            ctx.set_source_rgba(hl[0], hl[1], hl[2], 0.24)
            C.rounded_rect(ctx, x + pad - 10, cy - 54, (w - pad * 2 + 20) * sweep, 72, 10)
            ctx.fill()
        col = acc if acc else C.INK
        C.draw_text(ctx, lbl, x + pad, cy, size=50, color=col, font=C.FONT_HEAD, bold=False, max_w=w * 0.56)
        C.draw_text(ctx, val, x + w - pad, cy, size=54, color=col, font=C.FONT_MONO, bold=True, align="right")
        cy += 116
    ctx.restore()


def render_short_frame(ctx, t, timings, total_dur):
    C.draw_bg(ctx, W, H, t)

    active = timings[-1]
    for item in timings:
        if t < item["end"] + item["gap"]:
            active = item
            break
    sid = active["scene"]
    lt = max(0.0, t - active["start"])

    # Safe band: y 300 to 1340, x 60 to 904 (100% clear of right-side YT Short buttons & bottom overlay)
    SX, SW = 64, 840

    if sid == "s_hook":
        C.draw_text(ctx, "ZERO ACCIDENTS.", SX + SW / 2, 390, size=82, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "+$576 HIGHER?", SX + SW / 2, 505, size=104, color=C.CRIMSON, font=C.FONT_HEAD, bold=False, align="center")
        draw_vert_receipt_card(ctx, SX, 545, SW, 500, "2026 AUTO RENEWAL", [
            ("2023 BILL", "$1,784", None),
            ("2026 BILL", "$2,357", C.CRIMSON),
            ("JUMP", "+32%", C.AMBER),
        ], highlight_idx=1, lt=lt)

    elif sid == "s_split":
        C.draw_text(ctx, "WHERE EVERY $1 GOES", SX + SW / 2, 385, size=74, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        bars = [
            ("CLAIMS PAID", 0.61, "61c", C.AMBER),
            ("OVERHEAD & ADS", 0.31, "31c", C.CYAN),
            ("PURE PROFIT", 0.08, "8c", C.EMERALD),
        ]
        by = 485
        for i, (lbl, frac, txt, col) in enumerate(bars):
            p = C.ease_out(C.clamp((lt - i * 0.25) / 0.6))
            C.draw_text(ctx, lbl, SX, by, size=50, color=C.WHITE, font=C.FONT_HEAD, bold=False)
            C.draw_text(ctx, txt, SX + SW, by, size=54, color=col, font=C.FONT_MONO, align="right")
            C.rounded_rect(ctx, SX, by + 20, SW, 64, 14)
            ctx.set_source_rgba(1, 1, 1, 0.10)
            ctx.fill()
            C.rounded_rect(ctx, SX, by + 20, max(24, SW * frac * p), 64, 14)
            ctx.set_source_rgb(*col)
            ctx.fill()
            by += 185

    elif sid == "s_sensors":
        C.draw_text(ctx, "$50,318 SENSOR CARS", SX + SW / 2, 385, size=74, color=C.CYAN, font=C.FONT_HEAD, bold=False, align="center")
        # Animated car bumper + pulsing radar waves
        cx, cy = SX + SW / 2, 680
        for side in (-1, 1):
            bx = cx + side * 225
            for ring in range(3):
                ph = (lt * 1.6 + ring * 0.33) % 1.0
                rad = 26 + ph * 105
                ctx.set_source_rgba(C.CYAN[0], C.CYAN[1], C.CYAN[2], (1 - ph) * 0.8)
                ctx.set_line_width(6)
                a0, a1 = (-0.7, 0.7) if side == 1 else (math.pi - 0.7, math.pi + 0.7)
                ctx.new_sub_path()
                ctx.arc(bx, cy, rad, a0, a1)
                ctx.stroke()
        C.rounded_rect(ctx, cx - 220, cy - 105, 440, 210, 48)
        ctx.set_source_rgb(0.18, 0.24, 0.34)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.CYAN)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_text(ctx, "RADAR + CAMERAS", cx, cy + 18, size=52, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")

        p = C.ease_out(min(1.0, lt / 0.9))
        C.draw_text(ctx, f"$400 DENT -> ${int(400 + 1600 * p):,}+", SX + SW / 2, 980, size=72, color=C.CRIMSON, font=C.FONT_HEAD, bold=False, align="center")

    elif sid == "s_credit":
        C.draw_text(ctx, "HIDDEN CREDIT PENALTY", SX + SW / 2, 385, size=74, color=C.CRIMSON, font=C.FONT_HEAD, bold=False, align="center")
        draw_vert_receipt_card(ctx, SX, 440, SW, 500, "0 CRASHES • SAME CAR", [
            ("GOOD CREDIT", "$2,357", C.EMERALD),
            ("POOR CREDIT", "$3,944", C.CRIMSON),
            ("EXTRA COST", "+$1,587", C.AMBER),
        ], highlight_idx=2, lt=lt)
        if lt > 0.5:
            C.draw_stamp(ctx, "CLEAN RECORD!", SX + SW / 2, 1020, color=C.CRIMSON, angle=-0.08, scale=1.15)

    elif sid == "s_profit":
        p = C.ease_out(min(1.0, lt / 0.8))
        C.draw_text(ctx, "2025 RECORD PROFIT", SX + SW / 2, 390, size=78, color=C.EMERALD, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_dark_card(ctx, SX, 450, SW, 250, border_col=C.EMERALD, accent_top=C.EMERALD)
        C.draw_text(ctx, f"${45.7 * p:.1f} BILLION", SX + SW / 2, 575, size=104, color=C.EMERALD, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "PERSONAL UNDERWRITING", SX + SW / 2, 655, size=50, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

        C.draw_dark_card(ctx, SX, 745, SW, 250, border_col=C.AMBER, accent_top=C.AMBER)
        C.draw_text(ctx, f"${int(148 * p)} BILLION", SX + SW / 2, 870, size=104, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "TOTAL P&C NET INCOME", SX + SW / 2, 950, size=50, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    else:
        # s_close: $2,000+ spread + series cliffhanger
        C.draw_text(ctx, "SAME CAR. $2,000+ GAP.", SX + SW / 2, 410, size=76, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_dark_card(ctx, SX, 470, SW, 320, border_col=C.AMBER, accent_top=C.CRIMSON)
        C.draw_text(ctx, "NEXT RECEIPT:", SX + SW / 2, 565, size=54, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "$120 HOTEL -> $189", SX + SW / 2, 675, size=84, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "FOLLOW MONEY MAP", SX + SW / 2, 755, size=52, color=C.EMERALD, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "FULL AUDIT LINKED BELOW", SX + SW / 2, 900, size=56, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    # High-contrast caption inside safe band (y=1210, font_size=50 >= 48px)
    C.draw_caption_bar(ctx, active["caption"], W - 80, 1210, max_w=880, font_size=50)


def render_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    C.draw_bg(ctx, W, H, 0.8)
    SX, SW = 64, 952
    C.draw_text(ctx, "ZERO ACCIDENTS.", W / 2, 430, size=104, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "+$576 HIGHER?", W / 2, 565, size=128, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
    draw_vert_receipt_card(ctx, SX, 630, SW, 510, "AUTO POLICY AUDIT", [
        ("SAME CAR", "$1,784", None),
        ("HIDDEN LINE", "????", C.CRIMSON),
        ("2026 BILL", "$2,357", C.CRIMSON),
    ], highlight_idx=1, lt=1.0)
    C.draw_stamp(ctx, "WHERE DOES IT GO?", W / 2, 1245, color=C.CRIMSON, angle=-0.06, scale=1.2)
    surf.write_to_png(out_png)
    print("saved short cover:", out_png, flush=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    meta = json.load(open(os.path.join(HERE, "vo_short", "voice.json")))
    timings = meta["timings"]
    total_dur = meta["total_dur"]

    cover_p = os.path.join(OUT_DIR, "MoneyMap_youtube-short_car-insurance-receipt_cover.png")
    render_cover(cover_p)

    stamp_times = [item["start"] + 0.35 for item in timings if item["scene"] in ("s_hook", "s_credit", "s_profit")]
    mix_wav = os.path.join(OUT_DIR, "short_mix.wav")
    rc_audio.mix_audio(timings, total_dur, mix_wav, style="dark_pulse", stamp_times=stamp_times)

    silent_mp4 = os.path.join(OUT_DIR, "short_silent.mp4")
    final_mp4 = os.path.join(OUT_DIR, "MoneyMap_youtube-short_car-insurance-receipt.mp4")
    n_frames = int(math.ceil(total_dur * FPS))

    ff = subprocess.Popen([
        "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        silent_mp4,
    ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    for fi in range(n_frames):
        render_short_frame(ctx, fi / FPS, timings, total_dur)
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
