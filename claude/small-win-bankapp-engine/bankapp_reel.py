"""Small Win Films Ep 6: Checking Your Bank App With One Eye Closed (22.0s tight vertical)."""
import math
import os
import subprocess
import sys
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "small-win-lastday-engine"))
from ld_common import VW, VH, FPS, WHITE, INK, CREAM, clamp, e, back, lerp, mix, rrect, txt, sprout, txt_width
from ba_audio import DUR, build_audio

BG_TOP = (0.04, 0.06, 0.13)
BG_BOT = (0.09, 0.13, 0.24)
NEON_GRN = (0.14, 0.88, 0.56)
CRIMSON = (0.96, 0.23, 0.31)
AMBER = (0.98, 0.73, 0.20)
SKIN = (0.68, 0.48, 0.36)
DARK_CARD = (0.07, 0.10, 0.18)


def draw_midnight_bg(c, t, glow_col=NEON_GRN, pulse=0.18):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, *BG_TOP)
    g.add_color_stop_rgb(1, *BG_BOT)
    c.set_source(g)
    c.rectangle(0, 0, VW, VH)
    c.fill()

    # Radial phone glow breathing in the dark room
    rad = 560 + 45 * math.sin(t * 5.0)
    rg = cairo.RadialGradient(VW / 2, 860, 40, VW / 2, 860, rad)
    rg.add_color_stop_rgba(0.0, *glow_col, pulse)
    rg.add_color_stop_rgba(1.0, *glow_col, 0.0)
    c.set_source(rg)
    c.rectangle(0, 0, VW, VH)
    c.fill()

    # Subtle animated grid lines (full bleed)
    c.set_source_rgba(1, 1, 1, 0.045)
    c.set_line_width(2)
    drift = (t * 28) % 90
    for y in range(0, VH + 90, 90):
        c.move_to(0, y + drift)
        c.line_to(VW, y + drift)
        c.stroke()


def draw_ecg_bar(c, t, bpm, col=NEON_GRN):
    # Safe band top: y 318 to 414, x 110 to 970
    rrect(c, 110, 318, 860, 96, 48)
    c.set_source_rgba(0.05, 0.07, 0.13, 0.94)
    c.fill()
    rrect(c, 110, 318, 860, 96, 48)
    c.set_source_rgb(*col)
    c.set_line_width(5)
    c.stroke()

    # Animated ECG waveform on left side of pill
    c.set_source_rgb(*col)
    c.set_line_width(4.5)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for idx in range(52):
        px = 148 + idx * 8.5
        ph = ((idx * 0.18 - t * (bpm / 22.0)) % 1.0)
        dy = 0.0
        if 0.42 < ph < 0.48:
            dy = -26.0
        elif 0.48 <= ph < 0.54:
            dy = 20.0
        elif 0.54 <= ph < 0.60:
            dy = -10.0
        py = 366 + dy
        if idx == 0:
            c.move_to(px, py)
        else:
            c.line_to(px, py)
    c.stroke()

    txt(c, f"HR: {bpm} BPM", 930, 384, 52, col, "Anton", "r")


def draw_caption(c, line1, line2="", accent=NEON_GRN, y=1205):
    lines = [line1] + ([line2] if line2 else [])
    w = max(txt_width(c, l, 56, "Inter") for l in lines) + 96
    w = max(500, min(880, w))
    h = 104 if len(lines) == 1 else 172
    x = (VW - w) / 2
    top = y - h / 2
    rrect(c, x, top, w, h, 26)
    c.set_source_rgba(0.04, 0.06, 0.12, 0.94)
    c.fill()
    rrect(c, x, top, w, h, 26)
    c.set_source_rgb(*accent)
    c.set_line_width(5)
    c.stroke()
    if len(lines) == 1:
        txt(c, line1, VW / 2, top + 70, 56, WHITE, "Inter", "c")
    else:
        txt(c, line1, VW / 2, top + 68, 52, WHITE, "Inter", "c")
        txt(c, line2, VW / 2, top + 138, 56, accent, "Inter", "c")


def draw_squinting_face(c, t, sweat=False):
    # Giant mobile close-up face (covers y 460 to 1080) with dynamic 0-1.2s push-in
    cx, cy = VW / 2, 770
    shake_x = math.sin(t * 28) * (5 if sweat else 3)
    zoom = lerp(0.84, 1.05, e(t, 0.0, 1.3)) if t < 2.4 else 1.0
    c.save()
    c.translate(cx + shake_x, cy)
    c.scale(zoom, zoom)
    # Head
    rrect(c, -210, -250, 420, 480, 175)
    c.set_source_rgb(*SKIN)
    c.fill()
    # Hair cap
    c.arc(0, -130, 215, math.pi, 2 * math.pi)
    c.set_source_rgb(0.10, 0.11, 0.15)
    c.fill()
    # Left eye tightly shut (> <)
    c.set_source_rgb(*INK)
    c.set_line_width(14)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-135, -35)
    c.line_to(-65, -10)
    c.line_to(-135, 15)
    c.stroke()
    # Right eye peeking slightly open (slit)
    rrect(c, 45, -24, 110, 32 + 6 * math.sin(t * 7), 16)
    c.set_source_rgb(*WHITE)
    c.fill()
    c.arc(100, -8, 12, 0, 2 * math.pi)
    c.set_source_rgb(*INK)
    c.fill()
    # Tense squiggly mouth
    c.set_source_rgb(*INK)
    c.set_line_width(11)
    c.move_to(-65, 110)
    c.curve_to(-25, 92, 25, 128, 65, 106)
    c.stroke()
    # Hands/fingers rising into frame in 0.0-1.0s
    hand_y = lerp(190, 40, back(e(t, 0.0, 1.0))) if t < 2.4 else 40
    for fx in [-200, -135, 130, 195]:
        rrect(c, fx - 26, hand_y, 52, 220, 26)
        c.set_source_rgb(*mix(SKIN, WHITE, 0.08))
        c.fill()
        rrect(c, fx - 26, hand_y, 52, 220, 26)
        c.set_source_rgba(0, 0, 0, 0.25)
        c.set_line_width(4)
        c.stroke()
    if sweat:
        dy = (t * 95) % 90
        c.set_source_rgb(0.45, 0.85, 1.0)
        c.arc(170, -130 + dy, 16, 0, 2 * math.pi)
        c.fill()
    c.restore()


def draw_bank_phone(c, balance_str, bal_col, sub_text="", bricks=None, shake=0.0):
    c.save()
    c.translate(VW / 2 + shake, 775)
    # Giant close-up phone body
    rrect(c, -310, -320, 620, 640, 52)
    c.set_source_rgb(0.05, 0.07, 0.12)
    c.fill()
    rrect(c, -310, -320, 620, 640, 52)
    c.set_source_rgba(1, 1, 1, 0.18)
    c.set_line_width(6)
    c.stroke()
    # Screen
    rrect(c, -285, -295, 570, 590, 38)
    c.set_source_rgb(0.10, 0.13, 0.21)
    c.fill()
    # Header
    txt(c, "CHECKING BALANCE", 0, -210, 48, (0.72, 0.78, 0.88), "Inter", "c")
    # Giant balance
    txt(c, balance_str, 0, -75, 124, bal_col, "Anton", "c")
    if sub_text:
        txt(c, sub_text, 0, 5, 50, AMBER, "Inter", "c")
    # Pending charge bricks
    if bricks:
        for i, (label, amt, prog) in enumerate(bricks):
            by = 45 + i * 78 - (1.0 - prog) * 140
            rrect(c, -250, by, 500, 66, 16)
            c.set_source_rgba(*CRIMSON, 0.92 * prog)
            c.fill()
            txt(c, label, -225, by + 48, 48, WHITE, "Inter", "l", a=prog)
            txt(c, amt, 225, by + 48, 48, WHITE, "Anton", "r", a=prog)
    c.restore()


def draw_frame(c, t, yt_mode=False):
    # 0.0 - 2.4s: Hook — squinting through fingers + giant text
    if t < 2.4:
        draw_midnight_bg(c, t, NEON_GRN, 0.22)
        draw_ecg_bar(c, t, 88, NEON_GRN)
        draw_squinting_face(c, t, sweat=False)
        draw_caption(c, "ONE EYE CLOSED.", "LOWER THE BALANCE?", NEON_GRN)

    # 2.4 - 4.2s: Giant thumb taps BANK icon
    elif t < 4.2:
        k = e(t, 2.4, 3.1)
        draw_midnight_bg(c, t, NEON_GRN, 0.26)
        draw_ecg_bar(c, t, int(lerp(92, 122, k)), AMBER)
        # Giant app icon centered
        sc = 1.0 - 0.12 * math.sin(clamp((t - 2.9) * 8) * math.pi)
        c.save()
        c.translate(VW / 2, 760)
        c.scale(sc, sc)
        rrect(c, -170, -170, 340, 340, 72)
        c.set_source_rgb(*NEON_GRN)
        c.fill()
        txt(c, "$", 0, 58, 190, DARK_CARD, "Anton", "c")
        c.restore()
        # Tap ripple
        if t > 2.9:
            rp = (t - 2.9) * 320
            c.arc(VW / 2, 760, 170 + rp, 0, 2 * math.pi)
            c.set_source_rgba(*NEON_GRN, max(0.0, 0.7 - (t - 2.9) * 0.7))
            c.set_line_width(10)
            c.stroke()
        # Giant thumb coming in from bottom right
        tx = lerp(820, 610, back(k))
        ty = lerp(1150, 880, back(k))
        c.save()
        c.translate(tx, ty)
        c.rotate(-0.5)
        rrect(c, -55, -75, 110, 280, 55)
        c.set_source_rgb(*SKIN)
        c.fill()
        c.restore()
        draw_caption(c, "TAPPING THE BANK APP...", "", AMBER)

    # 4.2 - 6.2s: Spinning loader + sweating close-up
    elif t < 6.2:
        draw_midnight_bg(c, t, AMBER, 0.25)
        draw_ecg_bar(c, t, 146, CRIMSON)
        draw_squinting_face(c, t, sweat=True)
        # Giant spinning loader overlaid right in front
        c.save()
        c.translate(VW / 2, 770)
        ang = t * 7.5
        c.set_source_rgba(*AMBER, 0.95)
        c.set_line_width(24)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(0, 0, 120, ang, ang + 4.1)
        c.stroke()
        c.restore()
        draw_caption(c, "LONGEST 3 SECONDS", "OF MY ENTIRE LIFE", AMBER)

    # 6.2 - 8.2s: $41.80 relief!
    elif t < 8.2:
        draw_midnight_bg(c, t, NEON_GRN, 0.30)
        draw_ecg_bar(c, t, 76, NEON_GRN)
        draw_bank_phone(c, "$41.80", NEON_GRN, "AVAILABLE NOW")
        draw_caption(c, "WAIT... $41.80?!", "OH. NOT BAD.", NEON_GRN)

    # 8.2 - 10.2s: 3 PENDING CHARGES warning!
    elif t < 10.2:
        flash = 0.25 + 0.14 * math.sin(t * 16)
        draw_midnight_bg(c, t, CRIMSON, flash)
        draw_ecg_bar(c, t, 168, CRIMSON)
        shake = math.sin(t * 45) * 10
        draw_bank_phone(c, "$41.80", AMBER, "3 PENDING CHARGES", shake=shake)
        # Red alert badge slamming in
        k = back(e(t, 8.2, 8.7))
        rrect(c, 150, lerp(450, 820, k), 780, 110, 24)
        c.set_source_rgb(*CRIMSON)
        c.fill()
        txt(c, "3 PENDING CHARGES!", VW / 2, lerp(450, 820, k) + 74, 56, WHITE, "Anton", "c")
        draw_caption(c, "THEN YOU SCROLL DOWN.", "", CRIMSON)

    # 10.2 - 15.6s: 3 bricks slam down one by one
    elif t < 15.6:
        draw_midnight_bg(c, t, CRIMSON, 0.28)
        draw_ecg_bar(c, t, 182, CRIMSON)
        bricks = []
        bal = "$28.81"
        bcol = AMBER
        cap1, cap2 = "STREAMING: -$12.99", ""
        p1 = back(e(t, 10.2, 10.55))
        bricks.append(("STREAMING", "-$12.99", p1))
        shake = math.sin(t * 60) * 14 * (1 - e(t, 10.2, 10.55))
        if t >= 12.0:
            p2 = back(e(t, 12.0, 12.35))
            bricks.append(("DELIVERY", "-$18.50", p2))
            bal = "$10.31"
            cap1, cap2 = "DELIVERY: -$18.50", ""
            shake = math.sin(t * 60) * 14 * (1 - e(t, 12.0, 12.35))
        if t >= 13.8:
            p3 = back(e(t, 13.8, 14.15))
            bricks.append(("COFFEE", "-$9.00", p3))
            bal = "$1.31"
            bcol = CRIMSON
            cap1, cap2 = "NEW BALANCE: $1.31", "THREE DAYS TO PAYDAY."
            shake = math.sin(t * 60) * 18 * (1 - e(t, 13.8, 14.15))
        draw_bank_phone(c, bal, bcol, "AFTER PENDING", bricks=bricks, shake=shake)
        draw_caption(c, cap1, cap2, CRIMSON)

    # 15.6 - 17.8s: Phone flips face down on pillow
    elif t < 17.8:
        k = e(t, 15.6, 16.2)
        draw_midnight_bg(c, t, (0.25, 0.35, 0.65), 0.16)
        draw_ecg_bar(c, t, 64, (0.55, 0.68, 0.90))
        # Pillow
        rrect(c, 120, 740, 840, 310, 95)
        c.set_source_rgb(0.16, 0.22, 0.36)
        c.fill()
        # Phone flipping face-down onto pillow
        c.save()
        c.translate(VW / 2, lerp(640, 830, back(k)))
        c.rotate(lerp(-0.25, 0.08, k))
        rrect(c, -210, -110, 420, 220, 34)
        c.set_source_rgb(0.06, 0.08, 0.12)
        c.fill()
        # Camera bump on back of phone
        rrect(c, -175, -80, 95, 95, 22)
        c.set_source_rgb(0.14, 0.17, 0.24)
        c.fill()
        c.arc(-145, -50, 16, 0, 2 * math.pi)
        c.arc(-110, -15, 16, 0, 2 * math.pi)
        c.set_source_rgb(0.04, 0.05, 0.08)
        c.fill()
        c.restore()
        draw_caption(c, "PHONE LOCKED.", "PROBLEM SOLVED.", (0.60, 0.78, 1.0))

    # 17.8 - 20.0s: Payoff punchline
    elif t < 20.0:
        draw_midnight_bg(c, t, NEON_GRN, 0.24)
        draw_ecg_bar(c, t, 72, NEON_GRN)
        txt(c, "IF I DON'T", VW / 2, 690, 96, WHITE, "Anton", "c")
        txt(c, "OPEN IT,", VW / 2, 800, 96, WHITE, "Anton", "c")
        txt(c, "I'M STILL RICH.", VW / 2, 935, 104, NEON_GRN, "Anton", "c")

    # 20.0 - 22.0s: End card (full bleed)
    else:
        draw_midnight_bg(c, t, NEON_GRN, 0.22)
        sprout(c, VW / 2, 520, 1.15)
        txt(c, "IT'S NOT JUST ME", VW / 2, 700, 74, WHITE, "Anton", "c")
        txt(c, "EPISODE 6 · BANK APP", VW / 2, 780, 50, (0.76, 0.84, 0.94), "Inter", "c")
        rrect(c, 190, 860, 700, 110, 55)
        c.set_source_rgb(*NEON_GRN)
        c.fill()
        txt(c, "SUBSCRIBE FOR EPISODE 7" if yt_mode else "FOLLOW FOR EPISODE 7", VW / 2, 933, 50 if yt_mode else 52, DARK_CARD, "Anton", "c")


def render_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH)
    c = cairo.Context(surf)
    draw_midnight_bg(c, 1.0, CRIMSON, 0.26)
    draw_squinting_face(c, 1.0, sweat=True)
    # Question block strictly inside y 384 to 900
    rrect(c, 115, 405, 850, 220, 32)
    c.set_source_rgba(0.04, 0.06, 0.12, 0.94)
    c.fill()
    rrect(c, 115, 405, 850, 220, 32)
    c.set_source_rgb(*NEON_GRN)
    c.set_line_width(6)
    c.stroke()
    txt(c, "ONE EYE CLOSED.", VW / 2, 495, 76, WHITE, "Anton", "c")
    txt(c, "HOW BAD IS IT?", VW / 2, 585, 76, CRIMSON, "Anton", "c")
    # Blurred "$??.??" phone hint at bottom safe band
    rrect(c, 280, 1080, 520, 160, 30)
    c.set_source_rgba(0.06, 0.09, 0.16, 0.95)
    c.fill()
    txt(c, "BALANCE: $??.??", VW / 2, 1182, 60, AMBER, "Anton", "c")
    surf.write_to_png(out_png)


def render(yt_mode=False):
    tag = "yt" if yt_mode else "fb"
    raw_wav = f"/tmp/bankapp_{tag}_raw.wav"
    raw_mp4 = f"/tmp/bankapp_{tag}_raw.mp4"
    out_mp4 = "/tmp/SmallWinFilms_youtube-short_checking-bank-app.mp4" if yt_mode else "/tmp/SmallWinFilms_vertical_checking-bank-app.mp4"
    out_png = "/tmp/SmallWinFilms_youtube-short-cover_checking-bank-app.png" if yt_mode else "/tmp/SmallWinFilms_vertical-cover_checking-bank-app.png"

    print(f"[bankapp:{tag}] Building audio + Chatterbox Turbo hook...", flush=True)
    build_audio(raw_wav, yt_mode=yt_mode)

    print(f"[bankapp:{tag}] Rendering cover...", flush=True)
    render_cover(out_png)

    print(f"[bankapp:{tag}] Rendering frames...", flush=True)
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
            "-af", "acompressor=threshold=-24dB:ratio=5:attack=5:release=60:makeup=9dB,loudnorm=I=-15.5:TP=-1.5:LRA=7,alimiter=limit=0.84:level=false",
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
            "-shortest", "-movflags", "+faststart",
            out_mp4,
        ],
        check=True,
    )
    print(f"[bankapp:{tag}] Done: {out_mp4} and {out_png}", flush=True)


if __name__ == "__main__":
    render(yt_mode=("--yt" in sys.argv))
