"""Small Win Films Film 10 (YouTube Long, 16:9, 3:00): 'Nobody Clapped When He Clocked Out'."""
import math
import os
import subprocess
import sys
import cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ns_common as C
import ns_audio as A

W, H = 1920, 1080
FPS = 30
DUR = 180.0
OUT_DIR = "/tmp/ns_out"
MP4_OUT = os.path.join(OUT_DIR, "SmallWinFilms_youtube_nobody-clapped-clocked-out.mp4")
THUMB_OUT = os.path.join(OUT_DIR, "SmallWinFilms_youtube_nobody-clapped-clocked-out_thumb.png")


def draw_locker_row(ctx, x, y, w, h, highlight_idx=2, dawn=0.0):
    n = 5
    lw = w / n
    for i in range(n):
        lx = x + i * lw + 6
        C.rounded_rect(ctx, lx, y, lw - 12, h, 10)
        if i == highlight_idx and dawn > 0.5:
            ctx.set_source_rgb(0.24, 0.34, 0.44)
        else:
            ctx.set_source_rgb(0.16, 0.22, 0.30)
        ctx.fill_preserve()
        ctx.set_source_rgb(*(C.AMBER_DAWN if (i == highlight_idx and dawn > 0.5) else C.STEEL))
        ctx.set_line_width(4)
        ctx.stroke()
        # Vents
        ctx.set_source_rgba(0, 0, 0, 0.45)
        for v in range(3):
            ctx.rectangle(lx + 24, y + 36 + v * 16, lw - 60, 7)
            ctx.fill()
        # Handle
        ctx.set_source_rgb(*C.SAFETY_YEL)
        ctx.rectangle(lx + lw - 34, y + h * 0.48, 10, 44)
        ctx.fill()


def render_frame(ctx, t):
    dawn = C.clamp((t - 118.0) / 36.0)
    C.draw_warehouse_bg(ctx, W, H, t, dawn=dawn)

    if t < 4.0:
        # 0.0 - 4.0s: 3-layer catchy hook (Hard Rule 17)
        C.draw_text(ctx, "2:14 AM. NOBODY CLAPPED.", 84, 155, size=108, color=C.WHITE, font=C.FONT_HEAD, bold=False)
        C.draw_text(ctx, "412 NIGHT SHIFTS. ZERO RECOGNITION.", 84, 240, size=56, color=C.SAFETY_YEL, font=C.FONT_HEAD, bold=False)
        C.draw_punch_clock(ctx, 480, 565, "02:14 AM", "SHIFT #412 • CLOCKED OUT", scale=1.45, accent=C.SAFETY_YEL, t=t)

        # Right tension card
        C.rounded_rect(ctx, 1020, 340, 816, 480, 22)
        ctx.set_source_rgb(*C.CARD_DARK)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.SAFETY_YEL)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_text(ctx, "EVERY SINGLE NIGHT", 1428, 435, size=36, color=C.STEEL, font=C.FONT_MONO, align="center")
        C.draw_text(ctx, "HE FIXED THE DOCK.", 1428, 535, size=74, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "HE BREWED THE COFFEE.", 1428, 635, size=74, color=C.SAFETY_YEL, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "WAIT FOR MONDAY NIGHT.", 1428, 745, size=56, color=C.AMBER_DAWN, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_caption(ctx, "He clocked out at 2:14 AM to an empty hallway — 412 nights in a row.", W, H - 74)

    elif t < 38.0:
        # 0:04 - 0:38: ACT 1 - The Invisible Work on Loading Bay 4
        lt = t - 4.0
        C.draw_text(ctx, "BAY 4 • 12 MINUTES AFTER SHIFT", 84, 130, size=80, color=C.SAFETY_YEL, font=C.FONT_HEAD, bold=False)
        C.draw_punch_clock(ctx, 1590, 140, "02:14 AM", "UNPAID 12 MIN", scale=0.68, accent=C.STEEL, t=t)

        # Animated loading dock ramp leveling into place
        prog = C.ease_out(lt / 12.0)
        C.rounded_rect(ctx, 84, 240, 1040, 620, 22)
        ctx.set_source_rgb(*C.CARD_DARK)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.STEEL)
        ctx.set_line_width(5)
        ctx.stroke()

        # Ramp visual
        ctx.save()
        ctx.translate(220, 660)
        ctx.rotate(-0.18 * (1.0 - prog))
        ctx.set_source_rgb(*C.SAFETY_YEL)
        ctx.rectangle(0, -18, 760, 36)
        ctx.fill()
        ctx.restore()
        C.draw_text(ctx, "DOCK RAMP STATUS:", 150, 340, size=34, color=C.STEEL, font=C.FONT_MONO)
        status_txt = "JAMMED • SAFETY HAZARD" if prog < 0.7 else "OILED • LEVEL FOR 6 AM CREW"
        status_col = C.RED_ALERT if prog < 0.7 else C.MINT_OK
        C.draw_text(ctx, status_txt, 150, 420, size=62, color=status_col, font=C.FONT_HEAD, bold=False)

        # Checklist card
        C.rounded_rect(ctx, 1170, 240, 666, 620, 22)
        ctx.set_source_rgb(*C.CARD_DARK)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.SAFETY_YEL)
        ctx.set_line_width(4)
        ctx.stroke()
        C.draw_text(ctx, "THE QUIET ROUTINE", 1503, 330, size=48, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        tasks = [
            "✓ OIL JAMMED DOCK RAMP",
            "✓ SWEEP BROKEN PALLETS",
            "✓ CHARGE HAND SCANNERS",
            "✓ LOCK BAY 4 BEFORE LEAVING",
        ]
        ty = 435
        for idx, line in enumerate(tasks):
            alpha = 1.0 if lt > idx * 6.5 else 0.20
            C.draw_text(ctx, line, 1220, ty, size=38, color=(C.MINT_OK[0], C.MINT_OK[1], C.MINT_OK[2], alpha), font=C.FONT_HEAD, bold=False)
            ty += 96

        caps = [
            "After everyone clocked out, he stayed twelve extra minutes.",
            "He oiled the jammed dock ramp so the 6 AM forklift wouldn't snag.",
            "Swept broken nails off the floor. Plugged in every scanner.",
            "Never sent an email about it. Just locked up and walked home.",
        ]
        C.draw_caption(ctx, caps[min(3, int(lt / 8.5))], W, H - 74)

    elif t < 78.0:
        # 0:38 - 1:18: ACT 2 - The Breakroom Coffee Pot Every Morning
        lt = t - 38.0
        shift_num = 412 + int((lt / 40.0) * 188)
        C.draw_text(ctx, "EVERY MORNING BEFORE LEAVING", 84, 130, size=80, color=C.AMBER_DAWN, font=C.FONT_HEAD, bold=False)
        C.draw_punch_clock(ctx, 1590, 140, "05:45 AM", f"SHIFT #{shift_num}", scale=0.68, accent=C.AMBER_DAWN, t=t)

        C.rounded_rect(ctx, 84, 240, 860, 620, 22)
        ctx.set_source_rgb(*C.CARD_DARK)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.AMBER_DAWN)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_coffee_pot(ctx, 514, 560, scale=2.0, t=t)

        # Right timeline card
        C.rounded_rect(ctx, 990, 240, 846, 620, 22)
        ctx.set_source_rgb(*C.CARD_DARK)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.STEEL)
        ctx.set_line_width(4)
        ctx.stroke()
        C.draw_text(ctx, "BREAKROOM COUNTER", 1413, 330, size=48, color=C.GOLD_LIGHT, font=C.FONT_HEAD, bold=False, align="center")
        notes = [
            ("FRESH POT BREWED", "WAITING FOR THE 6:00 AM CREW"),
            ("CLEAN CUPS STACKED", "WIPE DOWN THE COUNTER"),
            ("ZERO CREDIT ASKED", "HE WAS ALREADY ASLEEP BY 7 AM"),
            ("600 SHIFTS LATER", "STILL JUST DOING IT RIGHT"),
        ]
        ny = 425
        for idx, (head, sub) in enumerate(notes):
            alpha = 1.0 if lt > idx * 8.5 else 0.22
            C.draw_text(ctx, head, 1045, ny, size=42, color=(C.SAFETY_YEL[0], C.SAFETY_YEL[1], C.SAFETY_YEL[2], alpha), font=C.FONT_HEAD, bold=False)
            C.draw_text(ctx, sub, 1045, ny + 42, size=30, color=(C.WHITE[0], C.WHITE[1], C.WHITE[2], alpha), font=C.FONT_BODY, bold=False)
            ny += 104

        caps = [
            "Every single shift, he brewed a fresh pot before walking out.",
            "By the time the 6 AM crew arrived, he was already on the bus home.",
            "Six hundred nights. No applause. No shout-out on the board.",
            "Then Friday midnight, a memo went up in the breakroom.",
        ]
        C.draw_caption(ctx, caps[min(3, int(lt / 10.0))], W, H - 74)

    elif t < 118.0:
        # 1:18 - 1:58: ACT 3 - The Friday Layoff Memo
        lt = t - 78.0
        C.draw_text(ctx, "FRIDAY MIDNIGHT • THE MEMO", 84, 130, size=82, color=C.RED_ALERT, font=C.FONT_HEAD, bold=False)
        draw_locker_row(ctx, 84, 240, 860, 610, highlight_idx=2, dawn=0.0)

        # Pinned memo sheet on right
        C.rounded_rect(ctx, 1000, 230, 836, 620, 18)
        ctx.set_source_rgb(0.95, 0.94, 0.90)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.RED_ALERT)
        ctx.set_line_width(8)
        ctx.stroke()
        C.draw_text(ctx, "STAFF NOTICE", 1418, 330, size=62, color=C.RED_ALERT, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "OVERNIGHT SHIFT RESTRUCTURING", 1418, 425, size=44, color=(0.10, 0.14, 0.20), font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "EFFECTIVE MONDAY MORNING.", 1418, 500, size=38, color=(0.25, 0.28, 0.34), font=C.FONT_BODY, align="center")
        C.draw_text(ctx, "ASSIGNMENTS POSTED AT 2:15 AM.", 1418, 575, size=36, color=(0.25, 0.28, 0.34), font=C.FONT_MONO, align="center")
        C.draw_text(ctx, "\"DOES ANYBODY EVEN KNOW MY NAME?\"", 1418, 740, size=42, color=C.RED_ALERT, font=C.FONT_HEAD, bold=False, align="center")

        caps = [
            "Friday night: 'Overnight Shift Restructuring. Effective Monday.'",
            "He sat by his locker, staring at his punch card.",
            "Quiet people always wonder if their work disappears into thin air.",
            "Still, Sunday night, he oiled the ramp and brewed the coffee one last time.",
        ]
        C.draw_caption(ctx, caps[min(3, int(lt / 10.0))], W, H - 74, accent=C.RED_ALERT)

    elif t < 168.0:
        # 1:58 - 2:48: ACT 4 - Climax: Monday 2:14 AM — Morning Crew Waiting at His Locker!
        lt = t - 118.0
        C.draw_text(ctx, "MONDAY • 2:14 AM • THE HALLWAY WASN'T EMPTY", 84, 130, size=72, color=C.GOLD_LIGHT, font=C.FONT_HEAD, bold=False)
        draw_locker_row(ctx, 84, 240, 820, 600, highlight_idx=2, dawn=1.0)
        C.draw_coffee_pot(ctx, 495, 580, scale=1.45, t=t)

        # Promotion badge + signed card on right
        C.rounded_rect(ctx, 960, 240, 876, 600, 24)
        ctx.set_source_rgb(*C.CARD_DARK)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.GOLD_LIGHT)
        ctx.set_line_width(6)
        ctx.stroke()
        C.draw_text(ctx, "THE 6:00 AM CREW SHOWED UP AT 2:14 AM", 1398, 330, size=38, color=C.AMBER_DAWN, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "NEW BADGE • SIGNED BY ALL 14", 1398, 405, size=30, color=C.STEEL, font=C.FONT_MONO, align="center")

        # Badge plate
        C.rounded_rect(ctx, 1060, 455, 676, 200, 18)
        ctx.set_source_rgb(*C.GOLD_LIGHT)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.AMBER_DAWN)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_text(ctx, "DAY-SHIFT FLOOR LEAD", 1398, 548, size=64, color=(0.08, 0.11, 0.16), font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "FULL RAISE • REGULAR HOURS", 1398, 616, size=34, color=(0.18, 0.24, 0.30), font=C.FONT_MONO, align="center")

        C.draw_text(ctx, "\"WE ALWAYS KNEW WHO LEFT THE COFFEE.\"", 1398, 760, size=44, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

        caps = [
            "Monday at 2:14 AM, he opened the locker room door — and froze.",
            "All fourteen people from the morning crew were waiting with fresh coffee.",
            "The floor manager handed him a new badge: Day-Shift Lead.",
            "People notice the quiet work long before they ever say it out loud.",
        ]
        C.draw_caption(ctx, caps[min(3, int(lt / 12.5))], W, H - 74, accent=C.GOLD_LIGHT)

    else:
        # 2:48 - 3:00: End Card
        C.draw_warehouse_bg(ctx, W, H, t, dawn=1.0)
        C.draw_text(ctx, "SMALL WIN FILMS", W / 2, 185, size=48, color=C.AMBER_DAWN, font=C.FONT_MONO, align="center")
        C.draw_text(ctx, "QUIET WORK ALWAYS SPEAKS.", W / 2, 345, size=108, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "KEEP DOING IT RIGHT — EVEN WHEN THE HALLWAY IS EMPTY.", W / 2, 445, size=50, color=C.GOLD_LIGHT, font=C.FONT_HEAD, bold=False, align="center")

        C.rounded_rect(ctx, 310, 545, 1300, 310, 24)
        ctx.set_source_rgb(*C.CARD_DARK)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.GOLD_LIGHT)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_text(ctx, "NEW FULL STORY FILMS EVERY WEEK", W / 2, 635, size=36, color=C.AMBER_DAWN, font=C.FONT_MONO, align="center")
        C.draw_text(ctx, "SUBSCRIBE TO SMALL WIN FILMS", W / 2, 745, size=82, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "WHO DESERVES A THANK YOU ON YOUR SHIFT?", W / 2, 815, size=34, color=C.SAFETY_YEL, font=C.FONT_MONO, align="center")


def make_thumbnail():
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, TH)
    ctx = cairo.Context(surf)
    C.draw_warehouse_bg(ctx, TW, TH, 0.5, dawn=0.2)

    # Big glowing punch clock on right
    C.draw_punch_clock(ctx, 900, 375, "02:14 AM", "SHIFT #412", scale=1.45, accent=C.SAFETY_YEL, t=0.0)

    # Left cliffhanger text
    C.draw_text(ctx, "2:14 AM.", 72, 235, size=142, color=C.SAFETY_YEL, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "NOBODY", 72, 385, size=134, color=C.WHITE, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "CLAPPED.", 72, 520, size=134, color=C.WHITE, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "UNTIL MONDAY NIGHT.", 72, 615, size=56, color=C.AMBER_DAWN, font=C.FONT_HEAD, bold=False)
    surf.write_to_png(THUMB_OUT)
    print("saved thumbnail:", THUMB_OUT)


def render_range(start_f, end_f, part_mp4):
    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-pix_fmt", "yuv420p",
        part_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    for fi in range(start_f, end_f):
        render_frame(ctx, fi / FPS)
        surf.flush()
        proc.stdin.write(surf.get_data())
    proc.stdin.close()
    proc.wait()


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    if len(sys.argv) == 5 and sys.argv[1] == "part":
        render_range(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
        return

    make_thumbnail()
    wav_path = os.path.join(OUT_DIR, "ns_long.wav")
    A.synth_score(DUR, wav_path, is_short=False)

    total_frames = int(DUR * FPS)
    mid = total_frames // 2
    p1 = os.path.join(OUT_DIR, "ns_p1.mp4")
    p2 = os.path.join(OUT_DIR, "ns_p2.mp4")
    c1 = subprocess.Popen([sys.executable, __file__, "part", "0", str(mid), p1])
    c2 = subprocess.Popen([sys.executable, __file__, "part", str(mid), str(total_frames), p2])
    c1.wait()
    c2.wait()

    lst = os.path.join(OUT_DIR, "concat.txt")
    with open(lst, "w") as f:
        f.write(f"file '{p1}'\nfile '{p2}'\n")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav_path,
        "-map", "0:v", "-map", "1:a", "-c:v", "copy",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.80:level=false:attack=5:release=50",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest",
        MP4_OUT,
    ], check=True)
    print("rendered:", MP4_OUT)


if __name__ == "__main__":
    main()
