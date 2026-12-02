"""Small Win Films Film 9 (YouTube Long, 16:9, 3:00): 'The Apartment With One Chair'."""
import math
import os
import subprocess
import sys
import cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_common as C
import oc_audio as A

W, H = 1920, 1080
FPS = 30
DUR = 180.0
OUT_DIR = "/tmp/oc_out"
MP4_OUT = os.path.join(OUT_DIR, "SmallWinFilms_youtube_apartment-with-one-chair.mp4")
THUMB_OUT = os.path.join(OUT_DIR, "SmallWinFilms_youtube_apartment-with-one-chair_thumb.png")


def draw_floor_stage(ctx, x, y, w, h, warm=0.0):
    C.rounded_rect(ctx, x, y, w, h, 24)
    r = C.FLOOR_OAK[0] * (0.88 + 0.12 * warm)
    g = C.FLOOR_OAK[1] * (0.86 + 0.14 * warm)
    b = C.FLOOR_OAK[2] * (0.84 + 0.16 * warm)
    ctx.set_source_rgb(r, g, b)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.WALL_LINE)
    ctx.set_line_width(6)
    ctx.stroke()
    # Floorboards
    ctx.set_source_rgba(0.20, 0.15, 0.10, 0.12)
    ctx.set_line_width(2)
    yy = y + 48
    while yy < y + h - 10:
        ctx.move_to(x + 8, yy)
        ctx.line_to(x + w - 8, yy)
        yy += 48
    ctx.stroke()


def draw_rug(ctx, cx, cy, rw, rh):
    C.rounded_rect(ctx, cx - rw / 2, cy - rh / 2, rw, rh, 16)
    ctx.set_source_rgba(C.TERRACOTTA[0], C.TERRACOTTA[1], C.TERRACOTTA[2], 0.25)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.TERRACOTTA)
    ctx.set_line_width(4)
    ctx.stroke()


def draw_bookshelf(ctx, x, y, w, h):
    C.rounded_rect(ctx, x, y, w, h, 10)
    ctx.set_source_rgb(0.54, 0.36, 0.22)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.WALL_LINE)
    ctx.set_line_width(5)
    ctx.stroke()
    colors = [C.TERRACOTTA, C.SAGE, C.AMBER, C.NAVY_TEXT, C.TERRACOTTA]
    for row in range(3):
        sy = y + 26 + row * ((h - 36) / 3)
        ctx.set_source_rgb(*C.WALL_LINE)
        ctx.set_line_width(4)
        ctx.move_to(x + 10, sy + 42)
        ctx.line_to(x + w - 10, sy + 42)
        ctx.stroke()
        bx = x + 18
        for i in range(5):
            bw = 22 + (i % 2) * 8
            bh = 34 + ((i + row) % 2) * 6
            ctx.set_source_rgb(*colors[(i + row) % len(colors)])
            ctx.rectangle(bx, sy + 40 - bh, bw, bh)
            ctx.fill()
            bx += bw + 6


def draw_table_with_dinner(ctx, cx, cy, t):
    C.rounded_rect(ctx, cx - 125, cy - 35, 250, 70, 14)
    ctx.set_source_rgb(0.62, 0.42, 0.26)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.WALL_LINE)
    ctx.set_line_width(5)
    ctx.stroke()
    # Two plates & steam
    for dx in (-62, 62):
        ctx.new_sub_path()
        ctx.arc(cx + dx, cy, 24, 0, 2 * math.pi)
        ctx.set_source_rgb(*C.WHITE)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.WALL_LINE)
        ctx.set_line_width(3)
        ctx.stroke()
        # Gentle steam curl
        ctx.set_source_rgba(1, 1, 1, 0.65)
        ctx.set_line_width(4)
        sx = cx + dx
        sy = cy - 30 - ((t * 24) % 26)
        ctx.move_to(sx - 6, sy + 14)
        ctx.curve_to(sx - 14, sy, sx + 12, sy - 10, sx + 4, sy - 24)
        ctx.stroke()


def render_frame(ctx, t):
    warm = C.clamp(t / 160.0)
    C.draw_studio_bg(ctx, W, H, t, warm_progress=warm)

    if t < 4.0:
        # 0.0 - 4.0s: 3-layer catchy hook (Hard Rule 17)
        p = C.ease_out(t / 0.5)
        C.draw_day_bar(ctx, 84, 46, 620, 1, "EMPTY STUDIO")
        C.draw_text(ctx, "DAY 1. ONE CHAIR. $62 LEFT.", 84, 240, size=104, color=C.NAVY_TEXT, font=C.FONT_HEAD, bold=False)
        draw_floor_stage(ctx, 84, 285, 1140, 610, warm=0.05)
        C.draw_chair(ctx, 654, 590, scale=1.45 * (0.9 + 0.1 * p), col=C.TERRACOTTA)

        # Right balance card
        C.rounded_rect(ctx, 1270, 285, 566, 610, 22)
        ctx.set_source_rgb(*C.NAVY_TEXT)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.TERRACOTTA)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_text(ctx, "CHECKING BALANCE", 1553, 385, size=32, color=C.SUNBEAM, font=C.FONT_MONO, align="center")
        C.draw_text(ctx, "$62.00", 1553, 525, size=132, color=C.TERRACOTTA, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "AFTER DEPOSIT & KEYS", 1553, 610, size=34, color=C.WHITE, font=C.FONT_BODY, align="center")
        C.draw_text(ctx, "NO BED. NO TABLE.", 1553, 735, size=48, color=C.SUNBEAM, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "WAIT FOR DAY 90.", 1553, 815, size=50, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_caption(ctx, "He signed the lease with $62 left and one chair from the curb.", W, H - 74)

    elif t < 36.0:
        # 0:04 - 0:36: ACT 1 - Day 1 to Day 14 (Echoing floor, one rule)
        lt = t - 4.0
        day = 1 + int((lt / 32.0) * 13)
        C.draw_day_bar(ctx, 84, 46, 660, day, "THE EMPTY FLOOR")
        C.draw_text(ctx, "ONE HONEST PIECE AT A TIME", 790, 118, size=76, color=C.NAVY_TEXT, font=C.FONT_HEAD, bold=False)
        draw_floor_stage(ctx, 84, 185, 1752, 700, warm=0.12)

        # Cardboard box + chair
        C.rounded_rect(ctx, 420, 460, 220, 170, 10)
        ctx.set_source_rgb(0.76, 0.58, 0.38)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.WALL_LINE)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_text(ctx, "MOVING BOX", 530, 555, size=28, color=C.NAVY_TEXT, font=C.FONT_MONO, align="center")
        C.draw_chair(ctx, 960, 540, scale=1.55, col=C.TERRACOTTA)

        # Right note pad
        C.rounded_rect(ctx, 1260, 260, 510, 520, 18)
        ctx.set_source_rgb(*C.WHITE)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.WALL_LINE)
        ctx.set_line_width(4)
        ctx.stroke()
        C.draw_text(ctx, "APARTMENT RULES", 1515, 340, size=44, color=C.TERRACOTTA, font=C.FONT_HEAD, bold=False, align="center")
        rules = [
            "1. NO CREDIT CARD DEBT",
            "2. PAY RENT FIRST",
            "3. ONE ITEM PER PAYDAY",
            "4. NEVER RUSH A HOME",
        ]
        ry = 430
        for idx, line in enumerate(rules):
            alpha = 1.0 if lt > idx * 5.0 else 0.18
            C.draw_text(ctx, line, 1310, ry, size=34, color=(C.NAVY_TEXT[0], C.NAVY_TEXT[1], C.NAVY_TEXT[2], alpha), font=C.FONT_HEAD, bold=False)
            ry += 84

        caps = [
            "Empty rooms echo louder on the first night.",
            "Dinner was instant noodles off a cardboard box.",
            "He wrote four rules on the back of his lease.",
            "No debt. Just one honest piece every payday.",
        ]
        C.draw_caption(ctx, caps[min(3, int(lt / 8.0))], W, H - 74)

    elif t < 78.0:
        # 0:36 - 1:18: ACT 2 - Day 21 to Day 42 (Warm Floor Lamp + Cast-Iron Skillet)
        lt = t - 36.0
        day = 21 + int((lt / 42.0) * 21)
        C.draw_day_bar(ctx, 84, 46, 660, day, "FIRST WARM LIGHT")
        C.draw_text(ctx, "$14 THRIFT LAMP. WHOLE ROOM CHANGED.", 790, 118, size=66, color=C.NAVY_TEXT, font=C.FONT_HEAD, bold=False)
        draw_floor_stage(ctx, 84, 185, 1752, 700, warm=0.45)

        C.draw_lamp(ctx, 480, 540, scale=1.7, t=t)
        C.draw_chair(ctx, 860, 560, scale=1.45, col=C.TERRACOTTA)

        # Price tags card
        C.rounded_rect(ctx, 1220, 260, 550, 520, 18)
        ctx.set_source_rgb(*C.NAVY_TEXT)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.AMBER)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_text(ctx, "MONTH ONE WINS", 1495, 345, size=46, color=C.SUNBEAM, font=C.FONT_HEAD, bold=False, align="center")
        items = [
            ("DAY 21", "THRIFT FLOOR LAMP", "$14"),
            ("DAY 28", "CAST-IRON SKILLET", "$12"),
            ("DAY 35", "SECOND-HAND MATTRESS", "$65"),
            ("BALANCE", "RENT PAID IN FULL", "ZERO DEBT"),
        ]
        iy = 425
        for idx, (d_lbl, name, cost) in enumerate(items):
            alpha = 1.0 if lt > idx * 8.0 else 0.22
            C.draw_text(ctx, d_lbl, 1265, iy, size=26, color=(C.SUNBEAM[0], C.SUNBEAM[1], C.SUNBEAM[2], alpha), font=C.FONT_MONO)
            C.draw_text(ctx, name, 1265, iy + 38, size=34, color=(C.WHITE[0], C.WHITE[1], C.WHITE[2], alpha), font=C.FONT_HEAD, bold=False)
            C.draw_text(ctx, cost, 1730, iy + 32, size=38, color=(C.AMBER[0], C.AMBER[1], C.AMBER[2], alpha), font=C.FONT_HEAD, bold=False, align="right")
            iy += 86

        caps = [
            "Day 21: He carried a $14 floor lamp home on the bus.",
            "When he clicked it on, the room stopped feeling temporary.",
            "Day 28: A $12 cast-iron skillet. First real cooked meal.",
            "Slow progress still counts when you own every inch of it.",
        ]
        C.draw_caption(ctx, caps[min(3, int(lt / 10.5))], W, H - 74)

    elif t < 120.0:
        # 1:18 - 2:00: ACT 3 - Day 45 to Day 78 (Plant, Bookshelf, Woven Rug)
        lt = t - 78.0
        day = 45 + int((lt / 42.0) * 33)
        C.draw_day_bar(ctx, 84, 46, 660, day, "A REAL HOME")
        C.draw_text(ctx, "DAY 60 • QUIET PRIDE", 790, 118, size=76, color=C.SAGE, font=C.FONT_HEAD, bold=False)
        draw_floor_stage(ctx, 84, 185, 1752, 700, warm=0.72)

        draw_rug(ctx, 960, 560, 920, 420)
        draw_bookshelf(ctx, 210, 290, 260, 460)
        C.draw_lamp(ctx, 590, 530, scale=1.55, t=t)
        C.draw_chair(ctx, 940, 565, scale=1.45, col=C.TERRACOTTA)
        C.draw_plant(ctx, 1340, 595, scale=1.65, t=t)

        # Progress badge top right of stage
        C.rounded_rect(ctx, 1480, 240, 310, 220, 16)
        ctx.set_source_rgb(*C.WHITE)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.SAGE)
        ctx.set_line_width(4)
        ctx.stroke()
        C.draw_text(ctx, "PAID IN CASH", 1635, 310, size=34, color=C.SAGE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "RUG • SHELF", 1635, 368, size=30, color=C.NAVY_TEXT, font=C.FONT_MONO, align="center")
        C.draw_text(ctx, "SUNLIT PLANT", 1635, 415, size=30, color=C.NAVY_TEXT, font=C.FONT_MONO, align="center")

        caps = [
            "Day 52: A $9 plant for the windowsill.",
            "Day 64: A wooden shelf filled with books he had kept in boxes.",
            "Day 75: A woven rug. The floor stopped echoing altogether.",
            "Everything was finally ready — except one thing.",
        ]
        C.draw_caption(ctx, caps[min(3, int(lt / 10.5))], W, H - 74)

    elif t < 168.0:
        # 2:00 - 2:48: ACT 4 - Day 90 Climax: The Second Chair & Dinner With a Friend
        lt = t - 120.0
        slide = C.ease_out(lt / 4.0)
        C.draw_day_bar(ctx, 84, 46, 660, 90, "THE SECOND CHAIR")
        C.draw_text(ctx, "DAY 90 • DINNER AT 7:00 PM", 790, 118, size=76, color=C.TERRACOTTA, font=C.FONT_HEAD, bold=False)
        draw_floor_stage(ctx, 84, 185, 1752, 700, warm=1.0)

        draw_rug(ctx, 960, 550, 1100, 440)
        draw_bookshelf(ctx, 170, 290, 230, 450)
        C.draw_lamp(ctx, 490, 520, scale=1.45, t=t)
        C.draw_chair(ctx, 740, 560, scale=1.38, col=C.TERRACOTTA)
        draw_table_with_dinner(ctx, 975, 550, t)
        # Second chair slides smoothly into place!
        chair2_x = 1520 - 310 * slide
        C.draw_chair(ctx, chair2_x, 560, scale=1.38, col=C.SAGE)
        C.draw_plant(ctx, 1590, 590, scale=1.6, t=t)

        # Text message bubble at top right
        if lt > 8.0:
            C.rounded_rect(ctx, 1290, 225, 500, 145, 22)
            ctx.set_source_rgb(*C.NAVY_TEXT)
            ctx.fill_preserve()
            ctx.set_source_rgb(*C.SUNBEAM)
            ctx.set_line_width(4)
            ctx.stroke()
            C.draw_text(ctx, "MESSAGE SENT • 6:42 PM", 1325, 275, size=24, color=C.SUNBEAM, font=C.FONT_MONO)
            C.draw_text(ctx, "\"COME OVER. I GOT A SECOND CHAIR.\"", 1325, 332, size=34, color=C.WHITE, font=C.FONT_HEAD, bold=False)

        caps = [
            "Day 90: He walked in carrying a second chair.",
            "He set two plates on a small wooden table.",
            "Texted his best friend: \"Come over. Dinner's at 7.\"",
            "You don't buy a second chair for yourself. You buy it so you're not alone.",
        ]
        C.draw_caption(ctx, caps[min(3, int(lt / 12.0))], W, H - 74)

    else:
        # 2:48 - 3:00: End Card + Tease Film 10 ("Nobody Clapped When He Clocked Out")
        C.draw_studio_bg(ctx, W, H, t, warm_progress=1.0)
        C.draw_text(ctx, "SMALL WIN FILMS", W / 2, 175, size=48, color=C.TERRACOTTA, font=C.FONT_MONO, align="center")
        C.draw_text(ctx, "START WITH ONE CHAIR.", W / 2, 330, size=112, color=C.NAVY_TEXT, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "BUILD THE ROOM ONE HONEST DAY AT A TIME.", W / 2, 430, size=56, color=C.SAGE, font=C.FONT_HEAD, bold=False, align="center")

        C.rounded_rect(ctx, 310, 535, 1300, 320, 24)
        ctx.set_source_rgb(*C.NAVY_TEXT)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.TERRACOTTA)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_text(ctx, "NEXT FULL FILM • SUNDAY", W / 2, 615, size=34, color=C.SUNBEAM, font=C.FONT_MONO, align="center")
        C.draw_text(ctx, "2:14 AM. NOBODY CLAPPED.", W / 2, 725, size=86, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "SUBSCRIBE SO YOU DON'T MISS IT", W / 2, 805, size=36, color=C.TERRACOTTA, font=C.FONT_MONO, align="center")


def make_thumbnail():
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, TH)
    ctx = cairo.Context(surf)
    C.draw_studio_bg(ctx, TW, TH, 1.0, warm_progress=0.25)

    # Big floor stage right side with lone chair
    draw_floor_stage(ctx, 560, 80, 660, 560, warm=0.2)
    C.draw_chair(ctx, 890, 380, scale=1.75, col=C.TERRACOTTA)

    # Left cliffhanger typography
    C.rounded_rect(ctx, 54, 72, 470, 576, 22)
    ctx.set_source_rgb(*C.NAVY_TEXT)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.TERRACOTTA)
    ctx.set_line_width(6)
    ctx.stroke()

    C.draw_text(ctx, "DAY 1.", 96, 215, size=118, color=C.WHITE, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "ONE CHAIR.", 96, 340, size=104, color=C.SUNBEAM, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "$62 LEFT.", 96, 460, size=98, color=C.TERRACOTTA, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "WAIT FOR DAY 90.", 96, 565, size=48, color=C.WHITE, font=C.FONT_HEAD, bold=False)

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
    wav_path = os.path.join(OUT_DIR, "oc_long.wav")
    A.synth_score(DUR, wav_path, is_short=False)

    total_frames = int(DUR * FPS)
    mid = total_frames // 2
    p1 = os.path.join(OUT_DIR, "oc_p1.mp4")
    p2 = os.path.join(OUT_DIR, "oc_p2.mp4")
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
