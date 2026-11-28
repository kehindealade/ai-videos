import cairo, math, os, subprocess, sys

W, H, FPS = 1080, 1920, 30
DUR = 35.0

F_HEAD = "Poppins"
F_MONO = "DejaVu Sans Mono"

KRAFT = (0.87, 0.78, 0.64)
KRAFT_DARK = (0.76, 0.65, 0.50)
NAVY = (0.09, 0.14, 0.26)
CREAM = (0.98, 0.96, 0.91)
RED = (0.82, 0.19, 0.18)
GREEN = (0.11, 0.52, 0.31)
GOLD = (0.95, 0.75, 0.20)
CYAN = (0.05, 0.62, 0.85)
MAGENTA = (0.84, 0.14, 0.50)
YELLOW = (0.95, 0.76, 0.10)
BLACK_INK = (0.14, 0.15, 0.18)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t, a, b):
    x = clamp((t - a) / max(1e-6, b - a))
    return x * x * (3 - 2 * x)


def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


def txt(c, s, x, y, size, col, f=F_HEAD, align="c", a=1.0, bold=True, stroke=None, sw=10):
    c.select_font_face(f, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    ex = c.text_extents(s)
    if align == "c":
        x -= ex.width / 2 + ex.x_bearing
    elif align == "r":
        x -= ex.width + ex.x_bearing
    c.move_to(x, y)
    if stroke:
        c.text_path(s)
        c.set_source_rgba(*stroke, a)
        c.set_line_width(sw)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke_preserve()
        c.set_source_rgba(*col, a)
        c.fill()
    else:
        c.set_source_rgba(*col, a)
        c.show_text(s)
    c.new_path()
    return ex.width


def mm_logo(c, x, y, s=1.2):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rrect(c, -8, -8, 76, 76, 16)
    c.set_source_rgb(*NAVY)
    c.fill()
    pts = [(6, 54), (6, 8), (30, 36), (54, 8), (54, 54)]
    c.set_line_width(10)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(*GOLD)
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.stroke()
    c.arc(54, 54, 10, 0, 2 * math.pi)
    c.set_source_rgb(*GREEN)
    c.fill()
    c.restore()


def bg_studio(c, t, conveyor=True):
    pat = cairo.LinearGradient(0, 0, 0, H)
    pat.add_color_stop_rgb(0, *KRAFT)
    pat.add_color_stop_rgb(1, *KRAFT_DARK)
    c.set_source(pat)
    c.rectangle(0, 0, W, H)
    c.fill()

    if conveyor:
        c.set_source_rgb(0.22, 0.24, 0.28)
        c.rectangle(0, 950, W, 130)
        c.fill()
        c.set_source_rgb(0.32, 0.35, 0.40)
        off = int((t * 140) % 90)
        for rx in range(-90 + off, W + 90, 90):
            c.arc(rx, 1015, 22, 0, 2 * math.pi)
            c.fill()


def top_pill(c, label, col=NAVY, fg=CREAM):
    rrect(c, 120, 318, 840, 96, 48)
    c.set_source_rgb(*col)
    c.fill()
    txt(c, label, 540, 382, 48, fg, F_MONO, "c")


def caption(c, line1, line2=None):
    h = 158 if line2 else 104
    y = 1140 if line2 else 1175
    rrect(c, 90, y, 900, h, 24)
    c.set_source_rgb(*NAVY)
    c.fill()
    if line2:
        txt(c, line1, 540, y + 66, 52, CREAM, F_HEAD, "c")
        txt(c, line2, 540, y + 128, 52, GOLD, F_HEAD, "c")
    else:
        txt(c, line1, 540, y + 68, 54, CREAM, F_HEAD, "c")


def draw_printer(c, x, y):
    rrect(c, x, y, 380, 210, 24)
    c.set_source_rgb(*CREAM)
    c.fill()
    c.set_source_rgb(0.84, 0.85, 0.88)
    rrect(c, x + 55, y - 55, 270, 70, 12)
    c.fill()
    rrect(c, x + 45, y + 115, 290, 70, 12)
    c.set_source_rgb(*NAVY)
    c.fill()


def draw_cartridge(c, x, y, col=CYAN, label="INK"):
    rrect(c, x, y, 120, 180, 18)
    c.set_source_rgb(*BLACK_INK)
    c.fill()
    rrect(c, x + 16, y + 20, 88, 70, 10)
    c.set_source_rgb(*col)
    c.fill()
    txt(c, label, x + 60, y + 148, 48, CREAM, F_MONO, "c")


def draw(c, t):
    if t < 3.0:
        # Hook: -$50 loss on every printer
        bg_studio(c, t)
        top_pill(c, "SOLD: $70  |  COST: ~$120", RED, CREAM)
        drop = ease(t, 0.0, 0.35)
        draw_printer(c, 350, 560 + drop * 180)
        if t > 0.7:
            c.save()
            c.translate(540, 620)
            c.rotate(-0.10)
            rrect(c, -180, -55, 360, 110, 18)
            c.set_source_rgb(*RED)
            c.fill()
            txt(c, "-$50 LOSS", 0, 18, 56, CREAM, F_HEAD, "c")
            c.restore()
        caption(c, "Why lose $50", "on every printer?")

    elif t < 9.0:
        # CMYK bars + per-ounce comparison
        bg_studio(c, t, conveyor=False)
        top_pill(c, "PRICE PER OUNCE", NAVY, CREAM)
        bars = [
            ("STEAK", "$3.41", 120, BLACK_INK),
            ("SCOTCH", "$13.01", 320, GOLD),
            ("INK", "$40.22", 610, CYAN),
        ]
        p = ease(t, 3.2, 5.8)
        for i, (name, price, bw, col) in enumerate(bars):
            y = 520 + i * 190
            txt(c, name, 110, y, 48, NAVY, F_HEAD, "l")
            rrect(c, 110, y + 22, max(60, bw * p), 76, 16)
            c.set_source_rgb(*col)
            c.fill()
            txt(c, price, 950, y + 76, 52, NAVY, F_MONO, "r")
        caption(c, "Ink costs 3x more", "than aged Scotch.")

    elif t < 16.0:
        # Conveyor: 1 printer -> 6 cartridges (+$240)
        bg_studio(c, t)
        n_cart = min(6, int((t - 9.0) / 1.0) + 1)
        rev = n_cart * 40
        top_pill(c, f"PRINTER -$50  |  INK +${rev}", GREEN if rev > 50 else RED, CREAM)
        draw_printer(c, 110, 740)
        cols = [CYAN, MAGENTA, YELLOW, BLACK_INK, CYAN, MAGENTA]
        for i in range(n_cart):
            cx = 530 + (i % 3) * 145
            cy = 560 if i < 3 else 760
            draw_cartridge(c, cx, cy, cols[i], "C" if i % 3 == 0 else ("M" if i % 3 == 1 else "Y"))
        caption(c, "The printer is bait.", "Ink is the catch.")

    elif t < 23.0:
        # Microchip lock-in
        bg_studio(c, t, conveyor=False)
        top_pill(c, "THIRD-PARTY INK: BLOCKED", RED, CREAM)
        # Printer slot
        rrect(c, 240, 500, 600, 140, 22)
        c.set_source_rgb(*NAVY)
        c.fill()
        txt(c, "CHIP READER", 540, 588, 52, CREAM, F_MONO, "c")
        # Cartridge bouncing
        bounce = abs(math.sin((t - 16.0) * 3.2)) * 90
        draw_cartridge(c, 480, 680 + bounce, MAGENTA, "NO")
        rrect(c, 220, 950, 640, 100, 20)
        c.set_source_rgb(*RED)
        c.fill()
        txt(c, "CHIP LOCKED", 540, 1018, 52, CREAM, F_HEAD, "c")
        caption(c, "Microchips block", "cheaper refills.")

    elif t < 29.0:
        # Refills stack past printer price
        bg_studio(c, t, conveyor=False)
        p = ease(t, 23.0, 27.0)
        total = int(70 + p * 140)
        top_pill(c, f"2 YEARS OF INK: ${total}+", RED, CREAM)
        # Printer bar ($70) vs Ink bar ($210)
        txt(c, "PRINTER", 290, 990, 48, NAVY, F_HEAD, "c")
        rrect(c, 170, 770, 240, 160, 18)
        c.set_source_rgb(*NAVY)
        c.fill()
        txt(c, "$70", 290, 868, 54, CREAM, F_MONO, "c")

        txt(c, "INK", 760, 990, 48, NAVY, F_HEAD, "c")
        ih = 160 + p * 320
        rrect(c, 640, 930 - ih, 240, ih, 18)
        c.set_source_rgb(*RED)
        c.fill()
        txt(c, f"${total}", 760, 930 - ih + 75, 54, CREAM, F_MONO, "c")
        caption(c, "You pay 3x the printer", "just in ink.")

    else:
        # End card (loops cleanly)
        bg_studio(c, t, conveyor=False)
        mm_logo(c, 495, 430, 1.5)
        txt(c, "WHY IS IT SO EXPENSIVE?", 540, 620, 54, NAVY, F_HEAD, "c")
        txt(c, "PRINTER INK · THE TRAP", 540, 710, 48, RED, F_HEAD, "c")
        rrect(c, 240, 820, 600, 110, 55)
        c.set_source_rgb(*NAVY)
        c.fill()
        txt(c, "FOLLOW FOR MORE", 540, 894, 50, GOLD, F_HEAD, "c")


def render_video(out_mp4):
    here = os.path.dirname(os.path.abspath(__file__))
    wav = os.path.join(here, "ink_mix.wav")
    silent = os.path.join(here, "ink_silent.mp4")
    subprocess.run([sys.executable, os.path.join(here, "ink_audio.py"), wav], check=True)

    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    p = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "19", "-pix_fmt", "yuv420p", silent],
        stdin=subprocess.PIPE,
    )
    for f in range(int(DUR * FPS)):
        c.save()
        draw(c, f / FPS)
        c.restore()
        p.stdin.write(surf.get_data())
    p.stdin.close()
    p.wait()

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav,
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.79:level=false",
        "-shortest", "-movflags", "+faststart", out_mp4
    ], check=True)
    os.remove(silent)


def render_cover(out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    bg_studio(c, 0.5)
    top_pill(c, "SOLD: $70  |  COST: ~$120", RED, CREAM)
    draw_printer(c, 350, 740)
    rrect(c, 360, 560, 360, 110, 18)
    c.set_source_rgb(*RED)
    c.fill()
    txt(c, "-$50 LOSS", 540, 634, 56, CREAM, F_HEAD, "c")
    txt(c, "THEY LOSE $50", 540, 1130, 72, NAVY, F_HEAD, "c", stroke=CREAM, sw=14)
    txt(c, "ON THE PRINTER. WHY?", 540, 1220, 62, RED, F_HEAD, "c", stroke=CREAM, sw=14)
    surf.write_to_png(out_png)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "render":
        render_video(sys.argv[2])
    elif cmd == "cover":
        render_cover(sys.argv[2])
