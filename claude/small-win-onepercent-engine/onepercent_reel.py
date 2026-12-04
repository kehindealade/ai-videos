"""Small Win Films Ep 8: Phone at 1% For 45 Minutes (22.0s tight vertical, Charcoal Low-Power)."""
import math
import os
import subprocess
import sys
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "small-win-lastday-engine"))
from ld_common import VW, VH, FPS, WHITE, INK, CREAM, clamp, e, back, lerp, mix, rrect, txt, sprout, txt_width
from op_audio import DUR, build_audio

CHARCOAL = (0.07, 0.07, 0.10)
CHARCOAL2 = (0.12, 0.13, 0.17)
RED = (1.0, 0.18, 0.27)
AMBER = (0.99, 0.75, 0.14)
ICE = (0.94, 0.97, 1.0)
SKIN = (0.72, 0.52, 0.39)


def draw_charcoal_bg(c, t, danger=True):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, *CHARCOAL)
    g.add_color_stop_rgb(1, *CHARCOAL2)
    c.set_source(g)
    c.rectangle(0, 0, VW, VH)
    c.fill()

    # Subtle animated diagonal hazard stripes
    c.set_source_rgba(1.0, 0.18, 0.27, 0.055 if danger else 0.025)
    drift = (t * 45) % 120
    for x in range(-VH, VW + VH, 120):
        c.move_to(x + drift, 0)
        c.line_to(x + drift + 52, 0)
        c.line_to(x + drift - 360 + 52, VH)
        c.line_to(x + drift - 360, VH)
        c.close_path()
        c.fill()


def draw_battery_pill(c, pct_str="1%", mins_str="00 MIN", col=RED):
    rrect(c, 115, 318, 850, 96, 48)
    c.set_source_rgba(0.04, 0.05, 0.07, 0.95)
    c.fill()
    rrect(c, 115, 318, 850, 96, 48)
    c.set_source_rgb(*col)
    c.set_line_width(5)
    c.stroke()
    txt(c, f"BATTERY: {pct_str}  ·  {mins_str}", VW / 2, 384, 50, ICE, "DejaVu Sans Mono", "c")


def draw_caption(c, line1, line2="", accent=RED, y=1205):
    lines = [line1] + ([line2] if line2 else [])
    w = max(txt_width(c, l, 54, "Inter") for l in lines) + 96
    w = max(500, min(880, w))
    h = 104 if len(lines) == 1 else 172
    x = (VW - w) / 2
    top = y - h / 2
    rrect(c, x, top, w, h, 26)
    c.set_source_rgba(0.05, 0.05, 0.08, 0.95)
    c.fill()
    rrect(c, x, top, w, h, 26)
    c.set_source_rgb(*accent)
    c.set_line_width(5)
    c.stroke()
    if len(lines) == 1:
        txt(c, line1, VW / 2, top + 68, 54, WHITE, "Inter", "c")
    else:
        txt(c, line1, VW / 2, top + 66, 52, WHITE, "Inter", "c")
        txt(c, line2, VW / 2, top + 136, 54, accent, "Inter", "c")


def draw_giant_battery(c, t, pct=1, golden=False, dead=False):
    c.save()
    c.translate(VW / 2, 760)
    pulse = 1.0 + 0.04 * math.sin(t * 14)
    if not dead:
        c.scale(pulse, pulse)
    if golden:
        rg = cairo.RadialGradient(0, 0, 50, 0, 0, 390)
        rg.add_color_stop_rgba(0.0, *AMBER, 0.36)
        rg.add_color_stop_rgba(1.0, *AMBER, 0.0)
        c.set_source(rg)
        c.arc(0, 0, 390, 0, 2 * math.pi)
        c.fill()
    # Battery outline
    rrect(c, -280, -140, 520, 280, 36)
    c.set_source_rgb(0.04, 0.05, 0.07)
    c.fill()
    rrect(c, -280, -140, 520, 280, 36)
    c.set_source_rgb(*(AMBER if golden else (RED if not dead else (0.38, 0.40, 0.45))))
    c.set_line_width(14)
    c.stroke()
    # Battery nub
    rrect(c, 244, -55, 38, 110, 14)
    c.set_source_rgb(*(AMBER if golden else (RED if not dead else (0.38, 0.40, 0.45))))
    c.fill()
    # Tiny 1% red sliver
    if not dead:
        rrect(c, -258, -118, 44, 236, 12)
        c.set_source_rgb(*RED)
        c.fill()
        txt(c, f"{pct}%", 10, 52, 150, WHITE, "Anton", "c")
    else:
        txt(c, "0%", 0, 52, 150, (0.45, 0.48, 0.54), "Anton", "c")
    c.restore()


def draw_frame(c, t, yt_mode=False):
    # 0.0 - 2.2s: Giant flashing red 1% battery
    if t < 2.2:
        draw_charcoal_bg(c, t, danger=True)
        draw_battery_pill(c, "1%", "00 MIN", RED)
        draw_giant_battery(c, t, pct=1)
        draw_caption(c, "1% BATTERY.", "45 MINUTES.", RED)

    # 2.2 - 4.2s: Charger 3 feet away (TOO FAR)
    elif t < 4.2:
        draw_charcoal_bg(c, t, danger=True)
        draw_battery_pill(c, "1%", "02 MIN", RED)
        # Floor line
        c.set_source_rgb(0.18, 0.20, 0.26)
        c.rectangle(0, 880, VW, 260)
        c.fill()
        # Glowing white cable coiled on floor right
        c.set_source_rgb(*ICE)
        c.set_line_width(18)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(960, 1020)
        c.curve_to(820, 960, 740, 1020, 680, 910)
        c.stroke()
        rrect(c, 656, 855, 48, 66, 12)
        c.set_source_rgb(*ICE)
        c.fill()
        # Distance arrow
        c.set_source_rgb(*AMBER)
        c.set_line_width(10)
        c.move_to(180, 730)
        c.line_to(680, 730)
        c.stroke()
        txt(c, "3 FEET AWAY", 430, 695, 62, AMBER, "Anton", "c")
        txt(c, "(WAY TOO FAR)", 430, 815, 52, RED, "Inter", "c")
        draw_caption(c, "CHARGER IS 3 FEET AWAY.", "TOO FAR.", AMBER)

    # 4.2 - 6.2s: 10 MIN — still 1%
    elif t < 6.2:
        draw_charcoal_bg(c, t, danger=True)
        draw_battery_pill(c, "1%", "10 MIN", RED)
        draw_giant_battery(c, t, pct=1)
        txt(c, "STILL SCROLLING...", VW / 2, 1015, 54, AMBER, "Inter", "c")
        draw_caption(c, "10 MINUTES LATER.", "STILL AT 1%.", RED)

    # 6.2 - 8.2s: Brightness slider dragged to 0%
    elif t < 8.2:
        k = e(t, 6.2, 7.2)
        draw_charcoal_bg(c, t, danger=True)
        draw_battery_pill(c, "1%", "20 MIN", AMBER)
        # Giant brightness slider
        rrect(c, 180, 710, 720, 96, 48)
        c.set_source_rgb(0.20, 0.22, 0.28)
        c.fill()
        fill_w = lerp(620, 96, k)
        rrect(c, 180, 710, fill_w, 96, 48)
        c.set_source_rgb(*AMBER)
        c.fill()
        txt(c, f"BRIGHTNESS: {int(lerp(90, 0, k))}%", VW / 2, 650, 62, ICE, "Anton", "c")
        draw_caption(c, "BRIGHTNESS AT 0%.", "STILL HOLDING.", AMBER)

    # 8.2 - 10.2s: 35 MIN — heroic golden aura around 1%!
    elif t < 10.2:
        draw_charcoal_bg(c, t, danger=False)
        draw_battery_pill(c, "1%", "35 MIN", AMBER)
        draw_giant_battery(c, t, pct=1, golden=True)
        draw_caption(c, "35 MINUTES ON 1%.", "PURE MAGIC.", AMBER)

    # 10.2 - 12.2s: 45 MIN — smug confidence
    elif t < 12.2:
        draw_charcoal_bg(c, t, danger=False)
        draw_battery_pill(c, "1%", "45 MIN", AMBER)
        # Giant grinning face
        c.save()
        c.translate(VW / 2, 770)
        c.arc(0, 0, 195, 0, 2 * math.pi)
        c.set_source_rgb(*SKIN)
        c.fill()
        # Cool shades / smug eyes
        rrect(c, -135, -55, 115, 58, 16)
        rrect(c, 20, -55, 115, 58, 16)
        c.set_source_rgb(*CHARCOAL)
        c.fill()
        # Big confident grin
        c.set_source_rgb(*WHITE)
        c.arc(0, 45, 78, 0.1 * math.pi, 0.9 * math.pi)
        c.close_path()
        c.fill()
        c.restore()
        draw_caption(c, "45 MINUTES!", '"THIS PHONE IS INVINCIBLE."', AMBER)

    # 12.2 - 15.6s: Extreme close-up USB-C cable sliding into phone port
    elif t < 15.6:
        k = e(t, 12.4, 15.5)
        draw_charcoal_bg(c, t, danger=True)
        draw_battery_pill(c, "1%", "45 MIN", ICE)
        # Bottom edge of phone (top)
        rrect(c, 210, 490, 660, 200, 44)
        c.set_source_rgb(0.16, 0.18, 0.24)
        c.fill()
        rrect(c, 485, 650, 110, 36, 16)
        c.set_source_rgb(0.03, 0.04, 0.06)
        c.fill()
        # White USB-C plug rising slowly to meet port at y=675
        py = lerp(960, 682, k)
        rrect(c, 498, py - 42, 84, 52, 8)
        c.set_source_rgb(0.76, 0.80, 0.86)
        c.fill()
        rrect(c, 472, py, 136, 150, 26)
        c.set_source_rgb(*ICE)
        c.fill()
        rrect(c, 520, py + 150, 40, 260, 12)
        c.set_source_rgb(*ICE)
        c.fill()
        draw_caption(c, "FINALLY PLUGS IT IN...", "", ICE)

    # 15.6 - 18.0s: INSTANT DEATH at the millisecond it connects!
    elif t < 18.0:
        flash = 1.0 - e(t, 15.6, 15.85)
        draw_charcoal_bg(c, t, danger=False)
        draw_battery_pill(c, "0%", "DEAD", (0.45, 0.48, 0.54))
        draw_giant_battery(c, t, pct=0, dead=True)
        if flash > 0.05:
            c.set_source_rgba(1, 1, 1, flash * 0.85)
            c.rectangle(0, 0, VW, VH)
            c.fill()
        draw_caption(c, "INSTANTLY DIES.", "AT THE EXACT SECOND.", RED)

    # 18.0 - 20.0s: Payoff punchline
    elif t < 20.0:
        draw_charcoal_bg(c, t, danger=True)
        draw_battery_pill(c, "0%", "45:00", RED)
        txt(c, "HELD ON 45 MIN.", VW / 2, 710, 92, WHITE, "Anton", "c")
        txt(c, "DIED ON THE", VW / 2, 825, 92, AMBER, "Anton", "c")
        txt(c, "CHARGER.", VW / 2, 945, 106, RED, "Anton", "c")

    # 20.0 - 22.0s: End card (full bleed)
    else:
        draw_charcoal_bg(c, t, danger=False)
        sprout(c, VW / 2, 520, 1.15)
        txt(c, "IT'S NOT JUST ME", VW / 2, 700, 74, WHITE, "Anton", "c")
        txt(c, "EPISODE 8 · 1% BATTERY", VW / 2, 780, 50, (0.72, 0.76, 0.84), "Inter", "c")
        rrect(c, 190, 860, 700, 110, 55)
        c.set_source_rgb(*RED)
        c.fill()
        txt(c, "SUBSCRIBE FOR EPISODE 9" if yt_mode else "FOLLOW FOR EPISODE 9", VW / 2, 933, 50 if yt_mode else 52, WHITE, "Anton", "c")


def render_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH)
    c = cairo.Context(surf)
    draw_charcoal_bg(c, 0.8, danger=True)
    draw_giant_battery(c, 0.8, pct=1, golden=True)
    # Question block strictly inside y 384 to 900
    rrect(c, 110, 398, 860, 220, 32)
    c.set_source_rgba(0.04, 0.05, 0.08, 0.95)
    c.fill()
    rrect(c, 110, 398, 860, 220, 32)
    c.set_source_rgb(*RED)
    c.set_line_width(6)
    c.stroke()
    txt(c, "1% FOR 45 MINUTES.", VW / 2, 488, 74, WHITE, "Anton", "c")
    txt(c, "GUESS WHEN IT DIED.", VW / 2, 578, 72, AMBER, "Anton", "c")
    rrect(c, 260, 1080, 560, 130, 28)
    c.set_source_rgb(*RED)
    c.fill()
    txt(c, "TIMER: 45:00", VW / 2, 1166, 62, WHITE, "DejaVu Sans Mono", "c")
    surf.write_to_png(out_png)


def render(yt_mode=False):
    tag = "yt" if yt_mode else "fb"
    raw_wav = f"/tmp/onepercent_{tag}_raw.wav"
    raw_mp4 = f"/tmp/onepercent_{tag}_raw.mp4"
    out_mp4 = "/tmp/SmallWinFilms_youtube-short_phone-at-1-percent.mp4" if yt_mode else "/tmp/SmallWinFilms_vertical_phone-at-1-percent.mp4"
    out_png = "/tmp/SmallWinFilms_youtube-short-cover_phone-at-1-percent.png" if yt_mode else "/tmp/SmallWinFilms_vertical-cover_phone-at-1-percent.png"

    print(f"[onepercent:{tag}] Building music + SFX audio (control)...", flush=True)
    build_audio(raw_wav)

    print(f"[onepercent:{tag}] Rendering cover...", flush=True)
    render_cover(out_png)

    print(f"[onepercent:{tag}] Rendering frames...", flush=True)
    n_frames = int(round(DUR * FPS))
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
    for fi in range(n_frames):
        draw_frame(c, fi / FPS, yt_mode=yt_mode)
        surf.flush()
        proc.stdin.write(surf.get_data())
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("ffmpeg video encode failed")

    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", raw_mp4, "-i", raw_wav,
            "-c:v", "copy",
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:linear=true",
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
            "-shortest", "-movflags", "+faststart",
            out_mp4,
        ],
        check=True,
    )
    print(f"[onepercent:{tag}] Done: {out_mp4} and {out_png}", flush=True)


if __name__ == "__main__":
    render(yt_mode=("--yt" in sys.argv))
