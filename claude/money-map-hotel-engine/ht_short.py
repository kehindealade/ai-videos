"""Money Map 'The Real Receipt' Ep 2 — Tight Vertical YouTube Short (1080x1920, ~24s) + Cover."""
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

VW, VH, FPS = 1080, 1920, 30


def active_seg(timings, t):
    for seg in timings:
        if t < seg["end"]:
            return seg
    return timings[-1]


def draw_top_pill(c, label, col=BRASS):
    rrect(c, 115, 318, 850, 96, 48)
    c.set_source_rgba(0.03, 0.08, 0.07, 0.94)
    c.fill()
    rrect(c, 115, 318, 850, 96, 48)
    c.set_source_rgb(*col)
    c.set_line_width(5)
    c.stroke()
    txt(c, label, VW / 2, 384, 48, BRASS_LIGHT if col == BRASS else WHITE, "Anton", "c")


def draw_caption(c, text, col=BRASS):
    rrect(c, 110, 1140, 860, 150, 26)
    c.set_source_rgba(0.03, 0.08, 0.07, 0.95)
    c.fill()
    rrect(c, 110, 1140, 860, 150, 26)
    c.set_source_rgb(*col)
    c.set_line_width(5)
    c.stroke()
    txt(c, text, VW / 2, 1236, 52, WHITE, "Anton", "c")


def draw_frame(c, t, timings):
    draw_emerald_bg(c, VW, VH, t)
    seg = active_seg(timings, t)
    key = seg["key"]
    lt = max(0.0, t - seg["start"])

    if key == "s_hook":
        draw_top_pill(c, "THE REAL RECEIPT · EP 2", CRIMSON)
        sc = lerp(0.84, 1.05, e(lt, 0.0, 1.1))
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
        txt(c, "+$69 IN FEES & TAXES", 0, 160, 50, EMERALD_MID, "Inter", "c")
        c.restore()
        draw_caption(c, seg["caption"], CRIMSON)

    elif key == "s_fees":
        draw_top_pill(c, "CHECKOUT BREAKDOWN", BRASS)
        draw_folio_card(
            c, 140, 455, 800, 645,
            [
                ("BASE ROOM", "$120", INK),
                ("RESORT FEE", "+$42", CRIMSON),
                ("CITY TAXES", "+$27", SKY),
            ],
            total_str="$189",
            highlight_idx=1,
            stamp="+57.5%",
        )
        draw_caption(c, seg["caption"], BRASS)

    elif key == "s_loophole":
        draw_top_pill(c, "THE 25% OTA LOOPHOLE", MINT)
        # Two bold comparison cards
        rrect(c, 120, 470, 840, 270, 26)
        c.set_source_rgba(0.14, 0.22, 0.20, 0.95)
        c.fill()
        txt(c, "LISTED AT $162 FLAT:", VW / 2, 560, 50, IVORY, "Inter", "c")
        txt(c, "BOOKING SITE TAKES $32.40", VW / 2, 665, 56, CRIMSON, "Anton", "c")

        rrect(c, 120, 785, 840, 270, 26)
        c.set_source_rgba(0.10, 0.30, 0.22, 0.95)
        c.fill()
        rrect(c, 120, 785, 840, 270, 26)
        c.set_source_rgb(*MINT)
        c.set_line_width(6)
        c.stroke()
        txt(c, "SPLIT: $120 + $42 FEE:", VW / 2, 875, 50, BRASS_LIGHT, "Inter", "c")
        txt(c, "COMMISSION DROPS TO $24", VW / 2, 980, 56, MINT, "Anton", "c")
        draw_caption(c, seg["caption"], MINT)

    elif key == "s_scale":
        draw_top_pill(c, "ONE 500-ROOM HOTEL", BRASS)
        sc = lerp(0.88, 1.04, e(lt, 0.0, 0.8))
        c.save()
        c.translate(VW / 2, 760)
        c.scale(sc, sc)
        txt(c, "500 ROOMS x 300 NIGHTS", 0, -140, 52, IVORY, "DejaVu Sans Mono", "c")
        txt(c, "$1.26 MILLION", 0, 20, 124, BRASS_LIGHT, "Anton", "c")
        txt(c, "KEPT EVERY YEAR", 0, 130, 66, MINT, "Anton", "c")
        c.restore()
        draw_caption(c, seg["caption"], BRASS)

    else:
        draw_top_pill(c, "MONEY MAP · FOLLOW THE MONEY", BRASS)
        draw_mm_badge(c, VW / 2, 575, 1.45)
        txt(c, "FULL RECEIPT AUDIT", VW / 2, 760, 72, WHITE, "Anton", "c")
        txt(c, "LINKED BELOW", VW / 2, 845, 72, BRASS_LIGHT, "Anton", "c")
        rrect(c, 190, 920, 700, 115, 56)
        c.set_source_rgb(*BRASS)
        c.fill()
        txt(c, "SUBSCRIBE FOR EP 3", VW / 2, 996, 54, INK, "Anton", "c")
        draw_caption(c, seg["caption"], BRASS)


def render_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH)
    c = cairo.Context(surf)
    draw_emerald_bg(c, VW, VH, 0.8)
    # Question block strictly inside y 384 to 900
    rrect(c, 110, 400, 860, 240, 32)
    c.set_source_rgba(0.03, 0.08, 0.07, 0.96)
    c.fill()
    rrect(c, 110, 400, 860, 240, 32)
    c.set_source_rgb(*BRASS)
    c.set_line_width(6)
    c.stroke()
    txt(c, "$120 ROOM -> $189?", VW / 2, 495, 80, WHITE, "Anton", "c")
    txt(c, "THE HIDDEN LOOPHOLE", VW / 2, 590, 72, CRIMSON, "Anton", "c")
    draw_folio_card(
        c, 175, 695, 730, 560,
        [("BASE ROOM", "$120", INK), ("RESORT FEE", "+$42", CRIMSON), ("TAXES", "+$27", SKY)],
        total_str="$189", highlight_idx=1, stamp="WHY??",
    )
    surf.write_to_png(out_png)


def render():
    meta, vo_wav = build_voice_set("short")
    timings = meta["timings"]
    dur = min(26.0, meta["duration"] + 0.5)

    sfx_events = [("thud", timings[1]["start"]), ("ding", timings[3]["start"])]
    raw_wav = "/tmp/hotel_short_raw.wav"
    raw_mp4 = "/tmp/hotel_short_raw.mp4"
    out_mp4 = "/tmp/MoneyMap_youtube-short_hotel-resort-fees.mp4"
    out_png = "/tmp/MoneyMap_youtube-short-cover_hotel-resort-fees.png"

    mix_track(vo_wav, dur, raw_wav, bpm=108.0, sfx_events=sfx_events, voice_duck=0.20, reel_mode=False)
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
    print(f"[ht_short] Done: {out_mp4} ({dur:.1f}s)", flush=True)


if __name__ == "__main__":
    render()
