"""Money Map 'The Real Receipt' Ep 2 — Tight 24s Spoken-Hook Facebook Reel (1080x1920) + Cover."""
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

VW, VH, FPS = 1080, 1920, 30
DUR = 24.0


def draw_top_pill(c, label, col=BRASS):
    rrect(c, 115, 318, 850, 96, 48)
    c.set_source_rgba(0.03, 0.08, 0.07, 0.94)
    c.fill()
    rrect(c, 115, 318, 850, 96, 48)
    c.set_source_rgb(*col)
    c.set_line_width(5)
    c.stroke()
    txt(c, label, VW / 2, 384, 48, BRASS_LIGHT if col == BRASS else WHITE, "Anton", "c")


def draw_caption(c, l1, l2="", col=BRASS):
    rrect(c, 110, 1130, 860, 165, 26)
    c.set_source_rgba(0.03, 0.08, 0.07, 0.95)
    c.fill()
    rrect(c, 110, 1130, 860, 165, 26)
    c.set_source_rgb(*col)
    c.set_line_width(5)
    c.stroke()
    if not l2:
        txt(c, l1, VW / 2, 1232, 54, WHITE, "Anton", "c")
    else:
        txt(c, l1, VW / 2, 1198, 50, WHITE, "Anton", "c")
        txt(c, l2, VW / 2, 1266, 52, col if col != BRASS else BRASS_LIGHT, "Anton", "c")


def draw_frame(c, t):
    draw_emerald_bg(c, VW, VH, t)

    # 0.0 - 4.0s: Spoken hook — $120 -> $189 shock card zooming in
    if t < 4.0:
        draw_top_pill(c, "THE REAL RECEIPT · EP 2", CRIMSON)
        sc = lerp(0.84, 1.05, e(t, 0.0, 1.2))
        c.save()
        c.translate(VW / 2, 760)
        c.scale(sc, sc)
        rrect(c, -390, -240, 780, 480, 34)
        c.set_source_rgb(*IVORY)
        c.fill()
        rrect(c, -390, -240, 780, 480, 34)
        c.set_source_rgb(*BRASS)
        c.set_line_width(8)
        c.stroke()
        txt(c, "$120 ROOM", 0, -90, 96, INK, "Anton", "c")
        txt(c, "-> $189 BILL", 0, 55, 112, CRIMSON, "Anton", "c")
        txt(c, "HERE IS THE LOOPHOLE", 0, 160, 48, EMERALD_MID, "Inter", "c")
        c.restore()
        draw_caption(c, "$120 ROOM -> $189 BILL.", "FOLLOW THE MONEY.", CRIMSON)

    # 4.0 - 6.8s: Line 1 + Line 2 (+$42 Mandatory Resort Fee)
    elif t < 6.8:
        draw_top_pill(c, "LINE 2: MANDATORY FEE", CRIMSON)
        draw_folio_card(
            c, 140, 455, 800, 645,
            [("BASE ROOM", "$120", INK), ("RESORT FEE", "+$42", CRIMSON), ("WI-FI + WATER", "~$2 COST", MINT)],
            total_str="$162", highlight_idx=1, stamp="MANDATORY",
        )
        draw_caption(c, "+$42 RESORT FEE.", "COSTS HOTEL ~$2.", CRIMSON)

    # 6.8 - 9.4s: Line 3 (+$27 City & State Tax)
    elif t < 9.4:
        draw_top_pill(c, "LINE 3: TAX ON THE FEE", SKY)
        draw_folio_card(
            c, 140, 455, 800, 645,
            [("BASE ROOM", "$120", INK), ("RESORT FEE", "+$42", CRIMSON), ("TAXES 16.7%", "+$27", SKY)],
            total_str="$189", highlight_idx=2, stamp="TAXED TWICE",
        )
        draw_caption(c, "16.7% LODGING TAX.", "EVEN ON THE FEE.", SKY)

    # 9.4 - 12.6s: Why split $162 into $120 + $42? OTA commission!
    elif t < 12.6:
        draw_top_pill(c, "THE 20% BOOKING CUT", BRASS)
        rrect(c, 120, 470, 840, 260, 26)
        c.set_source_rgba(0.14, 0.22, 0.20, 0.95)
        c.fill()
        txt(c, "HONEST $162 ROOM:", VW / 2, 555, 50, IVORY, "Inter", "c")
        txt(c, "BOOKING SITE TAKES $32.40", VW / 2, 655, 54, CRIMSON, "Anton", "c")
        rrect(c, 120, 780, 840, 260, 26)
        c.set_source_rgba(0.10, 0.30, 0.22, 0.95)
        c.fill()
        rrect(c, 120, 780, 840, 260, 26)
        c.set_source_rgb(*MINT)
        c.set_line_width(6)
        c.stroke()
        txt(c, "SPLIT $120 + $42 FEE:", VW / 2, 865, 50, BRASS_LIGHT, "Inter", "c")
        txt(c, "COMMISSION DROPS TO $24", VW / 2, 965, 54, MINT, "Anton", "c")
        draw_caption(c, "HOTEL SKIPS $8.40", "COMMISSION PER NIGHT.", MINT)

    # 12.6 - 15.8s: $1.26M / year per hotel!
    elif t < 15.8:
        draw_top_pill(c, "THE $1.26M PAYOFF", BRASS)
        sc = lerp(0.88, 1.04, e(t, 12.6, 13.4))
        c.save()
        c.translate(VW / 2, 760)
        c.scale(sc, sc)
        txt(c, "500 ROOMS x 300 NIGHTS", 0, -140, 52, IVORY, "DejaVu Sans Mono", "c")
        txt(c, "$1.26 MILLION", 0, 20, 124, BRASS_LIGHT, "Anton", "c")
        txt(c, "KEPT EVERY YEAR", 0, 130, 66, MINT, "Anton", "c")
        c.restore()
        draw_caption(c, "ONE 500-ROOM HOTEL", "KEEPS $1.26M A YEAR.", BRASS)

    # 15.8 - 18.8s: FTC May 2025 Rule didn't ban them!
    elif t < 18.8:
        draw_top_pill(c, "FTC RULE (MAY 2025)", CRIMSON)
        rrect(c, 120, 500, 840, 480, 30)
        c.set_source_rgba(0.03, 0.08, 0.07, 0.94)
        c.fill()
        rrect(c, 120, 500, 840, 480, 30)
        c.set_source_rgb(*CRIMSON)
        c.set_line_width(6)
        c.stroke()
        txt(c, "UPFRONT DISCLOSURE?", VW / 2, 625, 62, MINT, "Anton", "c")
        txt(c, "YES.", VW / 2, 720, 74, MINT, "Anton", "c")
        txt(c, "FEES BANNED?", VW / 2, 835, 62, WHITE, "Anton", "c")
        txt(c, "NO — AVG $33 TO $50+.", VW / 2, 925, 62, CRIMSON, "Anton", "c")
        draw_caption(c, "STILL LEGAL IN 2026.", "CHECK TOTAL + PARKING.", CRIMSON)

    # 18.8 - 21.4s: Final $189 split
    elif t < 21.4:
        draw_top_pill(c, "WHERE YOUR $189 GOES", MINT)
        rows = [
            ("$96", "HOTEL OPS", MINT),
            ("$42", "RESORT FEE", CRIMSON),
            ("$27", "CITY TAX", SKY),
            ("$24", "BOOKING SITE", BRASS_LIGHT),
        ]
        y = 520
        for amt, lbl, col in rows:
            rrect(c, 135, y, 810, 118, 22)
            c.set_source_rgba(0.03, 0.08, 0.07, 0.92)
            c.fill()
            rrect(c, 135, y, 810, 118, 22)
            c.set_source_rgb(*col)
            c.set_line_width(4)
            c.stroke()
            txt(c, amt, 185, y + 80, 62, col, "Anton", "l")
            txt(c, lbl, 900, y + 78, 52, WHITE, "Inter", "r")
            y += 140
        draw_caption(c, "ALWAYS CHECK DIRECT", "BEFORE BOOKING.", MINT)

    # 21.4 - 24.0s: End card cliffhanger -> Ep 3 Concert Tickets
    else:
        draw_top_pill(c, "MONEY MAP · FOLLOW THE MONEY", BRASS)
        draw_mm_badge(c, VW / 2, 560, 1.35)
        txt(c, "EPISODE 3 NEXT:", VW / 2, 730, 52, BRASS_LIGHT, "Inter", "c")
        txt(c, "$65 TICKET -> $104", VW / 2, 840, 82, CRIMSON, "Anton", "c")
        rrect(c, 190, 910, 700, 115, 56)
        c.set_source_rgb(*BRASS)
        c.fill()
        txt(c, "FOLLOW FOR EPISODE 3", VW / 2, 986, 54, INK, "Anton", "c")


def render_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH)
    c = cairo.Context(surf)
    draw_emerald_bg(c, VW, VH, 0.8)
    rrect(c, 110, 400, 860, 240, 32)
    c.set_source_rgba(0.03, 0.08, 0.07, 0.96)
    c.fill()
    rrect(c, 110, 400, 860, 240, 32)
    c.set_source_rgb(*BRASS)
    c.set_line_width(6)
    c.stroke()
    txt(c, "$120 ROOM -> $189?", VW / 2, 495, 80, WHITE, "Anton", "c")
    txt(c, "THE $1.2M LOOPHOLE", VW / 2, 590, 72, CRIMSON, "Anton", "c")
    draw_folio_card(
        c, 175, 695, 730, 560,
        [("BASE ROOM", "$120", INK), ("RESORT FEE", "+$42", CRIMSON), ("TAXES", "+$27", SKY)],
        total_str="$189", highlight_idx=1, stamp="WHY??",
    )
    surf.write_to_png(out_png)


def render():
    meta, vo_wav = build_voice_set("reel")
    sfx_events = [("thud", 4.05), ("thud", 6.85), ("ding", 12.65), ("beep", 15.85)]
    raw_wav = "/tmp/hotel_reel_raw.wav"
    raw_mp4 = "/tmp/hotel_reel_raw.mp4"
    out_mp4 = "/tmp/MoneyMap_facebook-reel_hotel-resort-fees.mp4"
    out_png = "/tmp/MoneyMap_facebook-reel-cover_hotel-resort-fees.png"

    mix_track(vo_wav, DUR, raw_wav, bpm=108.0, sfx_events=sfx_events, voice_duck=0.22, reel_mode=True)
    render_cover(out_png)

    proc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{VW}x{VH}", "-pix_fmt", "bgra", "-r", str(FPS),
            "-i", "-",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast",
            raw_mp4,
        ],
        stdin=subprocess.PIPE,
    )
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH)
    c = cairo.Context(surf)
    for fi in range(int(round(DUR * FPS))):
        draw_frame(c, fi / FPS)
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
    print(f"[ht_reel] Done: {out_mp4} ({DUR:.1f}s)", flush=True)


if __name__ == "__main__":
    render()
