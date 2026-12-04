"""Small Win Films Ep 7: Let Me Check My Schedule (22.0s tight vertical, Cream Desk Planner)."""
import math
import os
import subprocess
import sys
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "small-win-lastday-engine"))
from ld_common import VW, VH, FPS, WHITE, INK, CREAM, clamp, e, back, lerp, mix, rrect, txt, sprout, txt_width
from sc_audio import DUR, build_audio

PAPER = (0.96, 0.93, 0.87)
PAPER_DARK = (0.90, 0.86, 0.78)
FOREST = (0.11, 0.22, 0.18)
ORANGE = (0.89, 0.35, 0.16)
MUSTARD = (0.92, 0.70, 0.17)
BLUE_CHAT = (0.16, 0.49, 0.91)
SKIN = (0.78, 0.58, 0.45)


def draw_planner_bg(c, t):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, *PAPER)
    g.add_color_stop_rgb(1, *PAPER_DARK)
    c.set_source(g)
    c.rectangle(0, 0, VW, VH)
    c.fill()

    # Subtle moving ruled planner grid
    c.set_source_rgba(0.11, 0.22, 0.18, 0.08)
    c.set_line_width(2)
    off = (t * 18) % 72
    for y in range(-72, VH + 72, 72):
        c.move_to(0, y + off)
        c.line_to(VW, y + off)
        c.stroke()
    for x in range(120, VW, 180):
        c.move_to(x, 0)
        c.line_to(x, VH)
        c.stroke()


def draw_plans_pill(c, label="PLANS THIS WEEK: 0", col=ORANGE):
    rrect(c, 130, 318, 820, 96, 48)
    c.set_source_rgb(*FOREST)
    c.fill()
    rrect(c, 130, 318, 820, 96, 48)
    c.set_source_rgb(*col)
    c.set_line_width(5)
    c.stroke()
    txt(c, label, VW / 2, 384, 50, PAPER, "Poppins", "c")


def draw_caption(c, line1, line2="", accent=ORANGE, y=1205):
    lines = [line1] + ([line2] if line2 else [])
    w = max(txt_width(c, l, 54, "Inter") for l in lines) + 96
    w = max(500, min(880, w))
    h = 104 if len(lines) == 1 else 172
    x = (VW - w) / 2
    top = y - h / 2
    rrect(c, x, top, w, h, 26)
    c.set_source_rgb(*FOREST)
    c.fill()
    rrect(c, x, top, w, h, 26)
    c.set_source_rgb(*accent)
    c.set_line_width(5)
    c.stroke()
    if len(lines) == 1:
        txt(c, line1, VW / 2, top + 68, 54, WHITE, "Inter", "c")
    else:
        txt(c, line1, VW / 2, top + 66, 52, WHITE, "Inter", "c")
        txt(c, line2, VW / 2, top + 136, 54, MUSTARD, "Inter", "c")


def draw_chat_phone(c, msgs, buzz=0.0):
    c.save()
    c.translate(VW / 2 + buzz, 775)
    rrect(c, -315, -310, 630, 620, 48)
    c.set_source_rgb(*FOREST)
    c.fill()
    rrect(c, -290, -285, 580, 570, 36)
    c.set_source_rgb(*WHITE)
    c.fill()
    txt(c, "MESSAGES", 0, -210, 48, (0.42, 0.48, 0.54), "Inter", "c")
    y = -135
    for who, line1, line2 in msgs:
        bh = 100 if not line2 else 160
        if who == "them":
            rrect(c, -255, y, 470, bh, 28)
            c.set_source_rgb(0.90, 0.92, 0.94)
            c.fill()
            txt(c, line1, -225, y + 65, 48, INK, "Inter", "l")
            if line2:
                txt(c, line2, -225, y + 125, 48, INK, "Inter", "l")
        else:
            rrect(c, -255, y, 515, bh, 28)
            c.set_source_rgb(*BLUE_CHAT)
            c.fill()
            txt(c, line1, -230, y + 65, 48, WHITE, "Inter", "l")
            if line2:
                txt(c, line2, -230, y + 125, 48, WHITE, "Inter", "l")
        y += bh + 28
    c.restore()


def draw_day_card(c, day_name, status="EMPTY", stamp_col=ORANGE, tumbleweed_x=None, highlight_circle=False):
    c.save()
    c.translate(VW / 2, 775)
    # Giant calendar page
    rrect(c, -340, -300, 680, 600, 34)
    c.set_source_rgb(*WHITE)
    c.fill()
    rrect(c, -340, -300, 680, 600, 34)
    c.set_source_rgb(*FOREST)
    c.set_line_width(7)
    c.stroke()
    # Top banner
    rrect(c, -340, -300, 680, 140, 34)
    c.set_source_rgb(*FOREST)
    c.fill()
    txt(c, day_name, 0, -205, 76, MUSTARD, "Poppins", "c")
    # Blank lines
    c.set_source_rgba(0.11, 0.22, 0.18, 0.15)
    c.set_line_width(4)
    for ly in [-80, 10, 100, 190]:
        c.move_to(-270, ly)
        c.line_to(270, ly)
        c.stroke()
    # Stamp
    c.save()
    c.rotate(-0.12)
    rrect(c, -265, -30, 530, 128, 22)
    c.set_source_rgba(*stamp_col, 0.14)
    c.fill()
    rrect(c, -265, -30, 530, 128, 22)
    c.set_source_rgb(*stamp_col)
    c.set_line_width(8)
    c.stroke()
    txt(c, status, 0, 58, 68, stamp_col, "Poppins", "c")
    c.restore()
    if highlight_circle:
        c.set_source_rgb(*ORANGE)
        c.set_line_width(12)
        c.arc(0, 30, 215, 0, 2 * math.pi)
        c.stroke()
    if tumbleweed_x is not None:
        c.save()
        c.translate(tumbleweed_x, 165 - abs(math.sin(tumbleweed_x * 0.03)) * 55)
        c.rotate(tumbleweed_x * 0.04)
        c.set_source_rgb(0.58, 0.42, 0.24)
        c.set_line_width(7)
        for r in [46, 30, 16]:
            c.arc(0, 0, r, 0, 2 * math.pi)
            c.stroke()
        for a in range(6):
            ang = a * math.pi / 3
            c.move_to(math.cos(ang) * 46, math.sin(ang) * 46)
            c.line_to(-math.cos(ang) * 46, -math.sin(ang) * 46)
            c.stroke()
        c.restore()
    c.restore()


def draw_couch_stare(c, t):
    # Giant close-up on couch staring straight up at ceiling
    c.save()
    c.translate(VW / 2, 790)
    # Couch cushion
    rrect(c, -390, 50, 780, 220, 60)
    c.set_source_rgb(0.24, 0.34, 0.31)
    c.fill()
    # Oversized grey hoodie torso
    rrect(c, -300, -40, 600, 190, 70)
    c.set_source_rgb(0.54, 0.58, 0.62)
    c.fill()
    # Head on pillow
    c.arc(0, -145, 130, 0, 2 * math.pi)
    c.set_source_rgb(*SKIN)
    c.fill()
    # Hair
    c.arc(0, -175, 132, math.pi, 2 * math.pi)
    c.set_source_rgb(*FOREST)
    c.fill()
    # Blinking wide eyes staring up
    blink = 1.0 if (t % 1.4) > 0.12 else 0.15
    for ex in [-48, 48]:
        c.save()
        c.translate(ex, -145)
        c.scale(1.0, blink)
        c.arc(0, 0, 24, 0, 2 * math.pi)
        c.set_source_rgb(*WHITE)
        c.fill()
        c.arc(0, -6, 11, 0, 2 * math.pi)
        c.set_source_rgb(*INK)
        c.fill()
        c.restore()
    # Flat neutral mouth
    c.set_source_rgb(*INK)
    c.set_line_width(9)
    c.move_to(-32, -78)
    c.line_to(32, -78)
    c.stroke()
    c.restore()


def draw_frame(c, t, yt_mode=False):
    # 0.0 - 2.6s: Buzzing phone "Drinks Friday??"
    if t < 2.6:
        draw_planner_bg(c, t)
        draw_plans_pill(c, "PLANS THIS WEEK: 0", ORANGE)
        buzz = math.sin(t * 50) * (10 if t < 1.2 else 2)
        draw_chat_phone(c, [("them", "Drinks Friday??", "")], buzz=buzz)
        draw_caption(c, "CHECKING MY SCHEDULE...", "", ORANGE)

    # 2.6 - 4.4s: Typing "Let me check my schedule!"
    elif t < 4.4:
        draw_planner_bg(c, t)
        draw_plans_pill(c, "PLANS THIS WEEK: 0", ORANGE)
        msgs = [("them", "Drinks Friday??", "")]
        if t > 3.0:
            msgs.append(("me", "Let me check", "my schedule!"))
        draw_chat_phone(c, msgs)
        draw_caption(c, "POLITE LIE #1:", '"LET ME CHECK!"', BLUE_CHAT)

    # 4.4 - 6.2s: MON EMPTY
    elif t < 6.2:
        draw_planner_bg(c, t)
        draw_plans_pill(c, "MONDAY: WIDE OPEN", FOREST)
        draw_day_card(c, "MONDAY", "EMPTY", (0.14, 0.58, 0.38))
        draw_caption(c, "MONDAY: NOTHING.", "", ORANGE)

    # 6.2 - 7.8s: TUE & WED EMPTY
    elif t < 7.8:
        draw_planner_bg(c, t)
        day = "TUESDAY" if t < 7.0 else "WEDNESDAY"
        draw_plans_pill(c, f"{day}: WIDE OPEN", FOREST)
        draw_day_card(c, day, "EMPTY", (0.14, 0.58, 0.38))
        draw_caption(c, "TUE & WED: ZERO PLANS.", "", ORANGE)

    # 7.8 - 9.6s: FRI EMPTY + tumbleweed rolling across!
    elif t < 9.6:
        draw_planner_bg(c, t)
        draw_plans_pill(c, "FRIDAY: COMPLETELY FREE", ORANGE)
        tw_x = lerp(-320, 320, e(t, 7.8, 9.5))
        draw_day_card(c, "FRIDAY", "EMPTY", ORANGE, tumbleweed_x=tw_x)
        draw_caption(c, "FRIDAY: LITERAL", "TUMBLEWEED.", ORANGE)

    # 9.6 - 11.6s: Staring at ceiling on couch
    elif t < 11.6:
        draw_planner_bg(c, t)
        draw_plans_pill(c, "CURRENT STATUS: HORIZONTAL", MUSTARD)
        draw_couch_stare(c, t)
        draw_caption(c, "STARING AT THE CEILING", "IN SWEATPANTS.", MUSTARD)

    # 11.6 - 13.6s: Circles Friday -> DO NOTHING
    elif t < 13.6:
        draw_planner_bg(c, t)
        draw_plans_pill(c, "PLANS MADE: 1", ORANGE)
        draw_day_card(c, "FRIDAY", "DO NOTHING", ORANGE, highlight_circle=True)
        draw_caption(c, "HE CIRCLES FRIDAY:", '"DO NOTHING."', ORANGE)

    # 13.6 - 15.8s: Sends "Ugh, super packed this week."
    elif t < 15.8:
        draw_planner_bg(c, t)
        draw_plans_pill(c, "PLANS THIS WEEK: 0", BLUE_CHAT)
        msgs = [
            ("them", "Drinks Friday??", ""),
            ("me", "Ugh, super packed", "this week!"),
        ]
        draw_chat_phone(c, msgs)
        draw_caption(c, '"UGH, SUPER PACKED', 'THIS WEEK!"', BLUE_CHAT)

    # 15.8 - 18.0s: "Next week?" -> Blanket up!
    elif t < 18.0:
        draw_planner_bg(c, t)
        draw_plans_pill(c, "DO NOT DISTURB: ON", FOREST)
        msgs = [
            ("me", "Ugh, super packed", "this week!"),
            ("them", "Next week then?", ""),
        ]
        draw_chat_phone(c, msgs, buzz=math.sin(t * 45) * 6)
        draw_caption(c, "PHONE ON SILENT.", "BLANKET UP.", ORANGE)

    # 18.0 - 20.0s: Payoff punchline
    elif t < 20.0:
        draw_planner_bg(c, t)
        draw_plans_pill(c, "FRIDAY STATUS", ORANGE)
        txt(c, "BOOKED SOLID.", VW / 2, 720, 98, FOREST, "Poppins", "c")
        txt(c, "WITH MY COUCH.", VW / 2, 855, 96, ORANGE, "Poppins", "c")

    # 20.0 - 22.0s: End card (full bleed)
    else:
        draw_planner_bg(c, t)
        sprout(c, VW / 2, 520, 1.15)
        txt(c, "IT'S NOT JUST ME", VW / 2, 700, 74, FOREST, "Poppins", "c")
        txt(c, "EPISODE 7 · MY SCHEDULE", VW / 2, 780, 50, (0.30, 0.38, 0.34), "Inter", "c")
        rrect(c, 190, 860, 700, 110, 55)
        c.set_source_rgb(*ORANGE)
        c.fill()
        txt(c, "SUBSCRIBE FOR EPISODE 8" if yt_mode else "FOLLOW FOR EPISODE 8", VW / 2, 933, 50 if yt_mode else 52, WHITE, "Poppins", "c")


def render_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH)
    c = cairo.Context(surf)
    draw_planner_bg(c, 0.5)
    draw_day_card(c, "FRIDAY", "???", ORANGE)
    # Question block strictly inside y 384 to 900
    rrect(c, 115, 400, 850, 220, 32)
    c.set_source_rgb(*FOREST)
    c.fill()
    rrect(c, 115, 400, 850, 220, 32)
    c.set_source_rgb(*ORANGE)
    c.set_line_width(6)
    c.stroke()
    txt(c, "LET ME CHECK", VW / 2, 490, 74, WHITE, "Poppins", "c")
    txt(c, "MY SCHEDULE...", VW / 2, 580, 74, MUSTARD, "Poppins", "c")
    rrect(c, 210, 1100, 660, 130, 28)
    c.set_source_rgb(*BLUE_CHAT)
    c.fill()
    txt(c, '"DRINKS FRIDAY??"', VW / 2, 1185, 56, WHITE, "Poppins", "c")
    surf.write_to_png(out_png)


def render(yt_mode=False):
    tag = "yt" if yt_mode else "fb"
    raw_wav = f"/tmp/schedule_{tag}_raw.wav"
    raw_mp4 = f"/tmp/schedule_{tag}_raw.mp4"
    out_mp4 = "/tmp/SmallWinFilms_youtube-short_check-my-schedule.mp4" if yt_mode else "/tmp/SmallWinFilms_vertical_check-my-schedule.mp4"
    out_png = "/tmp/SmallWinFilms_youtube-short-cover_check-my-schedule.png" if yt_mode else "/tmp/SmallWinFilms_vertical-cover_check-my-schedule.png"

    print(f"[schedule:{tag}] Building audio + Chatterbox Turbo hook...", flush=True)
    build_audio(raw_wav, yt_mode=yt_mode)

    print(f"[schedule:{tag}] Rendering cover...", flush=True)
    render_cover(out_png)

    print(f"[schedule:{tag}] Rendering frames...", flush=True)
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
            "-af", "acompressor=threshold=-24dB:ratio=5:attack=5:release=60:makeup=11dB,loudnorm=I=-15:TP=-1.5:LRA=7,alimiter=limit=0.84:level=false",
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
            "-shortest", "-movflags", "+faststart",
            out_mp4,
        ],
        check=True,
    )
    print(f"[schedule:{tag}] Done: {out_mp4} and {out_png}", flush=True)


if __name__ == "__main__":
    render(yt_mode=("--yt" in sys.argv))
