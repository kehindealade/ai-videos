"""Money Map 'The Real Receipt' Ep 2 — YouTube Long (1920x1080, 30fps) + Cliffhanger Thumbnail."""
import json
import math
import os
import subprocess
import sys
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ht_common import (
    EMERALD_DARK, EMERALD_MID, BRASS, BRASS_LIGHT, IVORY, INK, CRIMSON, SKY, MINT, WHITE,
    clamp, e, lerp, rrect, txt, draw_emerald_bg, draw_folio_card, draw_mm_badge,
)
from ht_tts import build_voice_set
from ht_audio import mix_track

W, H, FPS = 1920, 1080, 30


def active_segment(timings, t):
    for idx, seg in enumerate(timings):
        if t < seg["end"]:
            return idx, seg
    return len(timings) - 1, timings[-1]


def draw_right_visual(c, key, lt, t):
    # Right visual stage: x 760 to 1840, y 110 to 900
    cx, cy = 1300, 495
    rrect(c, 770, 110, 1060, 770, 30)
    c.set_source_rgba(0.03, 0.08, 0.07, 0.80)
    c.fill()
    rrect(c, 770, 110, 1060, 770, 30)
    c.set_source_rgba(*BRASS, 0.45)
    c.set_line_width(4)
    c.stroke()

    if key in ("open_shock", "open_ftc", "open_loop"):
        # Animated brass keycard + giant $120 -> $189 checkout shock
        sc = lerp(0.88, 1.04, e(lt, 0.0, 1.2))
        c.save()
        c.translate(cx, cy - 30)
        c.scale(sc, sc)
        # Keycard
        rrect(c, -340, -190, 680, 380, 28)
        g = cairo.LinearGradient(-340, -190, 340, 190)
        g.add_color_stop_rgb(0, 0.78, 0.62, 0.20)
        g.add_color_stop_rgb(0.5, 0.96, 0.85, 0.48)
        g.add_color_stop_rgb(1, 0.72, 0.55, 0.16)
        c.set_source(g)
        c.fill()
        # Magnetic stripe
        c.set_source_rgb(*EMERALD_DARK)
        c.rectangle(-340, -120, 680, 62)
        c.fill()
        txt(c, "ROOM 402 · CHECKOUT", -300, -76, 36, BRASS_LIGHT, "DejaVu Sans Mono", "l")
        if key == "open_shock":
            txt(c, "$120  ->  $189", 0, 58, 96, INK, "Anton", "c")
            txt(c, "+$69 IN FEES & TAXES (+57.5%)", 0, 138, 40, CRIMSON, "Inter", "c")
        elif key == "open_ftc":
            txt(c, "FTC RULE (MAY 2025)", 0, 28, 64, INK, "Anton", "c")
            txt(c, "DISCLOSURE ONLY — NOT A BAN", 0, 115, 42, CRIMSON, "Anton", "c")
        else:
            txt(c, "$42 / NIGHT FEE", 0, 38, 86, CRIMSON, "Anton", "c")
            txt(c, "IT HAS NOTHING TO DO WITH THE POOL", 0, 125, 36, INK, "Inter", "c")
        c.restore()

    elif key in ("folio_base", "folio_resort", "folio_perks", "folio_tax", "folio_tax_twist"):
        # Escalating checkout steps bar chart
        steps = [
            ("BASE ROOM", 120, MINT),
            ("+ RESORT FEE", 42, CRIMSON),
            ("+ CITY TAX", 27, SKY),
        ]
        show_n = 1 if key == "folio_base" else (2 if key in ("folio_resort", "folio_perks") else 3)
        txt(c, "CHECKOUT PRICE ESCALATOR", cx, 190, 52, BRASS_LIGHT, "Anton", "c")
        base_y = 740
        for i in range(show_n):
            lbl, val, col = steps[i]
            bx = 890 + i * 310
            bh = val * 3.1 * e(lt, 0.0, 0.65)
            rrect(c, bx, base_y - bh, 210, max(24, bh), 16)
            c.set_source_rgb(*col)
            c.fill()
            txt(c, f"${val}", bx + 105, base_y - bh - 22, 54, WHITE, "Anton", "c")
            txt(c, lbl, bx + 105, base_y + 54, 34, IVORY, "Inter", "c")
        if key == "folio_perks":
            rrect(c, 850, 240, 900, 110, 20)
            c.set_source_rgba(*CRIMSON, 0.92)
            c.fill()
            txt(c, "$42 CHARGED  vs  ~$2 ACTUAL COST (WI-FI + 2 WATERS)", cx, 310, 34, WHITE, "Anton", "c")
        elif key == "folio_tax_twist":
            rrect(c, 850, 240, 900, 110, 20)
            c.set_source_rgba(*SKY, 0.92)
            c.fill()
            txt(c, "YOU PAY 16.7% TAX ON THE RESORT FEE TOO!", cx, 310, 38, INK, "Anton", "c")

    elif key in ("ota_setup", "ota_cut", "ota_math", "ota_loophole", "ota_scale", "ota_pushback"):
        txt(c, "THE BOOKING-SITE COMMISSION LOOPHOLE", cx, 185, 48, BRASS_LIGHT, "Anton", "c")
        # Side-by-side comparison cards
        rrect(c, 820, 240, 460, 360, 22)
        c.set_source_rgba(0.14, 0.22, 0.20, 0.95)
        c.fill()
        txt(c, "OPTION A: HONEST $162", 1050, 310, 38, IVORY, "Anton", "c")
        txt(c, "20% OTA CUT:", 1050, 400, 34, SKY, "Inter", "c")
        txt(c, "-$32.40", 1050, 495, 86, CRIMSON, "Anton", "c")
        txt(c, "PAID TO BOOKING SITE", 1050, 560, 30, IVORY, "Inter", "c")

        rrect(c, 1320, 240, 460, 360, 22)
        c.set_source_rgba(0.11, 0.30, 0.22, 0.95)
        c.fill()
        rrect(c, 1320, 240, 460, 360, 22)
        c.set_source_rgb(*MINT)
        c.set_line_width(5)
        c.stroke()
        txt(c, "OPTION B: $120 + $42 FEE", 1550, 310, 38, BRASS_LIGHT, "Anton", "c")
        txt(c, "20% ON $120 ONLY:", 1550, 400, 34, MINT, "Inter", "c")
        txt(c, "-$24.00", 1550, 495, 86, MINT, "Anton", "c")
        txt(c, "HOTEL KEEPS +$8.40/NIGHT", 1550, 560, 30, WHITE, "Inter", "c")

        # Bottom banner
        rrect(c, 820, 645, 960, 170, 22)
        c.set_source_rgb(*EMERALD_DARK)
        c.fill()
        rrect(c, 820, 645, 960, 170, 22)
        c.set_source_rgb(*BRASS)
        c.set_line_width(4)
        c.stroke()
        if key == "ota_scale":
            txt(c, "500 ROOMS  x  300 NIGHTS  x  $8.40", cx, 712, 42, IVORY, "DejaVu Sans Mono", "c")
            txt(c, "= $1,260,000 / YEAR KEPT BY ONE HOTEL", cx, 782, 48, BRASS_LIGHT, "Anton", "c")
        elif key == "ota_pushback":
            txt(c, "BOOKING.COM: NOW COMMISSIONS FEES", cx, 712, 40, SKY, "Anton", "c")
            txt(c, "EXPEDIA: EXCLUDES FEE, PENALIZES RANK", cx, 778, 38, CRIMSON, "Anton", "c")
        else:
            txt(c, "OTA COMMISSIONS RUN 15% TO 25% PER BOOKING", cx, 745, 42, BRASS_LIGHT, "Anton", "c")

    elif key in ("ftc_rule", "ftc_truth", "ftc_avg"):
        txt(c, "FTC JUNK FEE RULE (MAY 12, 2025)", cx, 200, 52, BRASS_LIGHT, "Anton", "c")
        rrect(c, 840, 260, 920, 220, 24)
        c.set_source_rgba(*MINT, 0.18)
        c.fill()
        txt(c, "REQUIRED: SHOW MANDATORY FEES UPFRONT", cx, 355, 44, MINT, "Anton", "c")
        txt(c, "NOT BANNED: HOTELS CAN STILL CHARGE THEM", cx, 430, 42, CRIMSON, "Anton", "c")
        # 2026 stats row
        rrect(c, 840, 530, 430, 250, 22)
        c.set_source_rgb(*EMERALD_DARK)
        c.fill()
        txt(c, "$33 / NIGHT", 1055, 650, 74, BRASS_LIGHT, "Anton", "c")
        txt(c, "2026 US AVG (NERDWALLET)", 1055, 725, 30, IVORY, "Inter", "c")
        rrect(c, 1330, 530, 430, 250, 22)
        c.set_source_rgb(*EMERALD_DARK)
        c.fill()
        txt(c, "$50+ / NIGHT", 1545, 650, 74, CRIMSON, "Anton", "c")
        txt(c, "LAS VEGAS · NYC · MIAMI", 1545, 725, 30, IVORY, "Inter", "c")

    elif key in ("tax_cities", "costs_why", "parking_trap"):
        txt(c, "TAXES, HOTEL COSTS & PARKING ADD-ONS", cx, 195, 48, BRASS_LIGHT, "Anton", "c")
        bars = [
            ("HAWAII LODGING TAX (COMBINED)", 0.90, "~19%", SKY),
            ("TEXAS METRO LODGING TAX", 0.72, "15%+", SKY),
            ("HOTEL INSURANCE JUMP (2019-25)", 1.00, "+111%", CRIMSON),
            ("OVERNIGHT CITY PARKING", 0.68, "$35-$65", BRASS_LIGHT),
        ]
        by = 280
        for lbl, frac, val, col in bars:
            txt(c, lbl, 840, by, 34, IVORY, "Inter", "l")
            txt(c, val, 1760, by, 44, col, "Anton", "r")
            rrect(c, 840, by + 18, 920, 40, 12)
            c.set_source_rgba(1, 1, 1, 0.12)
            c.fill()
            bw = 920 * frac * e(lt, 0.0, 0.7)
            rrect(c, 840, by + 18, max(24, bw), 40, 12)
            c.set_source_rgb(*col)
            c.fill()
            by += 135

    elif key in ("split_all", "split_bars", "takeaway"):
        txt(c, "WHERE EVERY DOLLAR OF $189 GOES", cx, 195, 52, BRASS_LIGHT, "Anton", "c")
        # Stacked horizontal dollar bar
        segs = [
            ("$96 OPS", 96 / 189, MINT),
            ("$42 FEE", 42 / 189, CRIMSON),
            ("$27 TAX", 27 / 189, SKY),
            ("$24 OTA", 24 / 189, BRASS),
        ]
        bx = 840
        tot_w = 920
        for lbl, frac, col in segs:
            sw = tot_w * frac
            rrect(c, bx, 270, sw - 6, 130, 16)
            c.set_source_rgb(*col)
            c.fill()
            txt(c, lbl, bx + sw / 2 - 3, 352, 34, INK, "Anton", "c")
            bx += sw
        notes = [
            ("$96 (51%)", "Hotel staff, utilities, mortgage, insurance", MINT),
            ("$42 (22%)", "Mandatory resort fee (near pure margin)", CRIMSON),
            ("$27 (14%)", "State & city lodging taxes (on room + fee)", SKY),
            ("$24 (13%)", "Booking site commission (~20% of $120)", BRASS_LIGHT),
        ]
        ny = 485
        for amt, desc, col in notes:
            txt(c, amt, 850, ny, 40, col, "Anton", "l")
            txt(c, desc, 1080, ny, 34, IVORY, "Inter", "l")
            ny += 85

    else:
        # End card cliffhanger -> Ep 3 Concert Tickets
        draw_mm_badge(c, cx, 270, 1.25)
        txt(c, "NEXT ON THE REAL RECEIPT", cx, 420, 44, BRASS_LIGHT, "Inter", "c")
        txt(c, "$65 CONCERT TICKET", cx, 535, 84, WHITE, "Anton", "c")
        txt(c, "-> $104 AT CHECKOUT", cx, 635, 84, CRIMSON, "Anton", "c")
        rrect(c, 1020, 700, 560, 96, 48)
        c.set_source_rgb(*BRASS)
        c.fill()
        txt(c, "SUBSCRIBE · FOLLOW THE MONEY", cx, 764, 40, INK, "Anton", "c")


def draw_frame(c, t, timings):
    draw_emerald_bg(c, W, H, t)
    idx, seg = active_segment(timings, t)
    key = seg["key"]
    lt = max(0.0, t - seg["start"])

    # Left persistent Hotel Folio Ledger (x 70..710, y 110..880)
    rows = [
        ("BASE ROOM (1 NIGHT)", "$120.00", INK),
        ("DESTINATION FEE", "+$42.00", CRIMSON),
        ("OCCUPANCY TAX 16.7%", "+$27.00", SKY),
        ("WIFI + 2 WATERS", "INCLUDED*", MINT),
    ]
    hi = -1
    stamp = None
    if key in ("folio_base", "ota_math"):
        hi = 0
    elif key in ("folio_resort", "folio_perks", "ota_loophole", "ota_scale"):
        hi = 1
        stamp = "MANDATORY"
    elif key in ("folio_tax", "folio_tax_twist", "tax_cities"):
        hi = 2
        stamp = "TAXED ON FEE"
    elif key in ("open_shock", "split_all", "split_bars"):
        stamp = "+57.5% JUMP"
    draw_folio_card(c, 70, 110, 640, 770, rows, total_str="$189.00", highlight_idx=hi, stamp=stamp)

    # Right dynamic visual
    draw_right_visual(c, key, lt, t)

    # Bottom bold kinetic caption banner (y 930..1030)
    rrect(c, 180, 922, 1560, 102, 22)
    c.set_source_rgba(0.03, 0.08, 0.07, 0.94)
    c.fill()
    rrect(c, 180, 922, 1560, 102, 22)
    c.set_source_rgb(*BRASS)
    c.set_line_width(4)
    c.stroke()
    txt(c, seg["caption"], W / 2, 992, 54, WHITE, "Anton", "c")


def render_thumb(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    draw_emerald_bg(c, W, H, 1.0)
    # Left giant cliffhanger typography
    txt(c, "$120 ROOM.", 110, 320, 148, WHITE, "Anton", "l", stroke=INK, sw=16)
    txt(c, "$189 BILL.", 110, 505, 162, CRIMSON, "Anton", "l", stroke=INK, sw=16)
    rrect(c, 110, 585, 760, 130, 24)
    c.set_source_rgb(*BRASS)
    c.fill()
    txt(c, "THE HOTEL FEE LOOPHOLE", 490, 672, 62, INK, "Anton", "c")
    # Right tilted hotel folio card
    c.save()
    c.translate(1420, 540)
    c.rotate(0.06)
    draw_folio_card(
        c, -320, -380, 640, 760,
        [
            ("ROOM RATE", "$120.00", INK),
            ("RESORT FEE", "+$42.00", CRIMSON),
            ("CITY TAXES", "+$27.00", SKY),
            ("PARKING", "+$45.00?", CRIMSON),
        ],
        total_str="$189.00",
        highlight_idx=1,
        stamp="WHY??",
    )
    c.restore()
    surf.write_to_png(out_png)


def render():
    meta, vo_wav = build_voice_set("long")
    timings = meta["timings"]
    dur = meta["duration"] + 0.6

    sfx_events = []
    for seg in timings:
        if seg["key"] in ("folio_resort", "ota_loophole", "parking_trap"):
            sfx_events.append(("thud", seg["start"]))
        elif seg["key"] in ("ota_scale", "split_all"):
            sfx_events.append(("ding", seg["start"]))
        elif seg["key"] in ("ftc_rule", "end_tease"):
            sfx_events.append(("beep", seg["start"]))

    raw_wav = "/tmp/hotel_long_raw.wav"
    raw_mp4 = "/tmp/hotel_long_raw.mp4"
    out_mp4 = "/tmp/MoneyMap_youtube-long_hotel-resort-fees.mp4"
    out_png = "/tmp/MoneyMap_youtube-long-thumb_hotel-resort-fees.png"

    print(f"[ht_long] Mixing audio ({dur:.1f}s)...", flush=True)
    mix_track(vo_wav, dur, raw_wav, bpm=104.0, sfx_events=sfx_events, voice_duck=0.20, reel_mode=False)
    render_thumb(out_png)

    print(f"[ht_long] Rendering {int(round(dur * FPS))} frames...", flush=True)
    proc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{W}x{H}", "-pix_fmt", "bgra", "-r", str(FPS),
            "-i", "-",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "ultrafast",
            raw_mp4,
        ],
        stdin=subprocess.PIPE,
    )
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    for fi in range(int(round(dur * FPS))):
        draw_frame(c, fi / FPS, timings)
        surf.flush()
        proc.stdin.write(surf.get_data())
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("ffmpeg encode failed")

    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", raw_mp4, "-i", raw_wav,
            "-c:v", "copy",
            "-af", "acompressor=threshold=-22dB:ratio=4:attack=5:release=80:makeup=5dB,loudnorm=I=-16:TP=-1.5:LRA=7",
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
            "-shortest", "-movflags", "+faststart",
            out_mp4,
        ],
        check=True,
    )
    print(f"[ht_long] Done: {out_mp4} ({dur:.1f}s)", flush=True)


if __name__ == "__main__":
    render()
