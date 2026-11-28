import cairo, math, os, subprocess, sys

W, H, FPS = 1080, 1920, 30
DUR = 33.0

F_HEAD = "M PLUS Rounded 1c"
F_MONO = "DejaVu Sans Mono"

NIGHT_TOP = (0.05, 0.07, 0.15)
NIGHT_BOT = (0.10, 0.13, 0.24)
DAWN_TOP = (0.28, 0.36, 0.56)
DAWN_BOT = (0.92, 0.64, 0.42)
AMBER = (0.98, 0.74, 0.28)
CREAM = (0.98, 0.95, 0.88)
INK = (0.08, 0.11, 0.18)
WOOD = (0.52, 0.34, 0.20)
WOOD_NEW = (0.76, 0.54, 0.30)
STEEL = (0.36, 0.41, 0.48)
COAT = (0.94, 0.72, 0.18)
SCRUBS = (0.18, 0.56, 0.58)
SKIN_OLD = (0.68, 0.52, 0.42)
SKIN_NURSE = (0.50, 0.34, 0.24)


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


def sprout(c, cx, cy, r):
    c.set_source_rgb(0.95, 0.72, 0.25)
    c.arc(cx, cy, r * 0.62, math.pi, 2 * math.pi)
    c.fill()
    c.set_source_rgb(0.24, 0.66, 0.36)
    c.set_line_width(r * 0.11)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(cx, cy + r * 0.25)
    c.line_to(cx, cy - r * 0.45)
    c.stroke()
    for side in (-1, 1):
        c.save()
        c.translate(cx + side * r * 0.26, cy - r * 0.35)
        c.rotate(side * 0.5)
        c.scale(1.0, 0.48)
        c.arc(0, 0, r * 0.34, 0, 2 * math.pi)
        c.fill()
        c.restore()
    c.set_source_rgb(*CREAM)
    c.set_line_width(r * 0.08)
    c.move_to(cx - r * 0.9, cy + r * 0.25)
    c.line_to(cx + r * 0.9, cy + r * 0.25)
    c.stroke()


def bg_street(c, t, dawn=False, rain=True):
    pat = cairo.LinearGradient(0, 0, 0, H)
    top, bot = (DAWN_TOP, DAWN_BOT) if dawn else (NIGHT_TOP, NIGHT_BOT)
    pat.add_color_stop_rgb(0, *top)
    pat.add_color_stop_rgb(1, *bot)
    c.set_source(pat)
    c.rectangle(0, 0, W, H)
    c.fill()

    # Streetlamp post + warm cone
    c.set_source_rgb(0.14, 0.17, 0.22)
    c.rectangle(160, 120, 22, 1300)
    c.fill()
    c.rectangle(160, 120, 220, 22)
    c.fill()
    if not dawn:
        rg = cairo.RadialGradient(360, 180, 20, 440, 720, 900)
        rg.add_color_stop_rgba(0, 0.98, 0.78, 0.34, 0.30)
        rg.add_color_stop_rgba(1, 0.98, 0.78, 0.34, 0.0)
        c.set_source(rg)
        c.rectangle(0, 0, W, H)
        c.fill()

    # Wet sidewalk & road
    c.set_source_rgb(0.18, 0.20, 0.26) if not dawn else c.set_source_rgb(0.32, 0.30, 0.32)
    c.rectangle(0, 1340, W, H - 1340)
    c.fill()

    if rain:
        c.set_source_rgba(0.75, 0.86, 0.98, 0.32)
        c.set_line_width(3)
        f = int(t * FPS)
        for i in range(42):
            rx = (i * 97 + f * 9) % W
            ry = (i * 173 + f * 38) % 1340
            c.move_to(rx, ry)
            c.line_to(rx - 8, ry + 34)
            c.stroke()


def draw_bench(c, broken=True, fixed_board=False):
    # Steel legs
    c.set_source_rgb(*STEEL)
    c.rectangle(210, 980, 32, 370)
    c.rectangle(838, 980, 32, 370)
    c.fill()
    # Backrest slats
    for y in (810, 880):
        rrect(c, 160, y, 760, 52, 10)
        c.set_source_rgb(*WOOD)
        c.fill()
    # Seat slat (broken vs fixed)
    if broken:
        c.save()
        c.translate(160, 985)
        c.rotate(0.18)
        rrect(c, 0, 0, 370, 52, 10)
        c.set_source_rgb(*WOOD)
        c.fill()
        c.restore()
        c.save()
        c.translate(550, 1050)
        c.rotate(-0.16)
        rrect(c, 0, 0, 370, 52, 10)
        c.set_source_rgb(*WOOD)
        c.fill()
        c.restore()
    else:
        rrect(c, 160, 980, 760, 54, 10)
        c.set_source_rgb(*(WOOD_NEW if fixed_board else WOOD))
        c.fill()


def draw_toolbox(c, x, y, open_lid=False):
    rrect(c, x, y, 220, 115, 16)
    c.set_source_rgb(0.76, 0.22, 0.20)
    c.fill()
    if open_lid:
        c.set_source_rgb(0.58, 0.16, 0.15)
        rrect(c, x, y - 50, 220, 55, 12)
        c.fill()
    c.set_source_rgb(0.84, 0.86, 0.90)
    c.set_line_width(10)
    rrect(c, x + 70, y - 24, 80, 26, 8)
    c.stroke()


def draw_time_pill(c, label, dawn=False):
    rrect(c, 220, 318, 640, 96, 48)
    c.set_source_rgb(*(CREAM if not dawn else INK))
    c.fill()
    txt(c, label, 540, 382, 48, INK if not dawn else AMBER, F_MONO, "c")


def caption(c, line1, line2=None):
    h = 158 if line2 else 104
    y = 1140 if line2 else 1175
    rrect(c, 90, y, 900, h, 24)
    c.set_source_rgba(0.05, 0.07, 0.12, 0.90)
    c.fill()
    if line2:
        txt(c, line1, 540, y + 66, 52, CREAM, F_HEAD, "c")
        txt(c, line2, 540, y + 128, 52, AMBER, F_HEAD, "c")
    else:
        txt(c, line1, 540, y + 68, 54, CREAM, F_HEAD, "c")


def draw_older_man(c, x, y, smile=False):
    # Coat
    rrect(c, x - 95, y, 190, 260, 55)
    c.set_source_rgb(*COAT)
    c.fill()
    # Head
    c.arc(x, y - 65, 80, 0, 2 * math.pi)
    c.set_source_rgb(*SKIN_OLD)
    c.fill()
    # Rain hat / hood
    c.arc(x, y - 78, 86, math.pi, 2 * math.pi)
    c.set_source_rgb(*COAT)
    c.fill()
    # Grey beard
    c.arc(x, y - 42, 62, 0.1 * math.pi, 0.9 * math.pi)
    c.set_source_rgb(0.84, 0.85, 0.88)
    c.fill()
    # Eyes
    c.set_source_rgb(0.1, 0.1, 0.12)
    c.arc(x - 26, y - 74, 8, 0, 2 * math.pi)
    c.arc(x + 26, y - 74, 8, 0, 2 * math.pi)
    c.fill()
    if smile:
        c.set_line_width(6)
        c.arc(x, y - 52, 24, 0.15 * math.pi, 0.85 * math.pi)
        c.stroke()


def draw(c, t):
    if t < 2.5:
        # Frame 1 hook: broken bench, toolbox drops
        bg_street(c, t, dawn=False, rain=True)
        draw_bench(c, broken=True)
        drop = ease(t, 0.0, 0.35)
        draw_toolbox(c, 430, 1080 + drop * 150)
        draw_time_pill(c, "11:40 PM · RAIN")
        caption(c, "Broken for weeks.", "Fixed at midnight.")

    elif t < 8.0:
        # Older man arrives with pine board & tools
        bg_street(c, t, dawn=False, rain=True)
        draw_bench(c, broken=True)
        draw_older_man(c, 360, 860)
        draw_toolbox(c, 600, 1220, open_lid=True)
        draw_time_pill(c, "11:45 PM · RAIN")
        caption(c, "Nobody asked him to.")

    elif t < 15.0:
        # Tightening the new board & bolts
        bg_street(c, t, dawn=False, rain=True)
        draw_bench(c, broken=False, fixed_board=True)
        draw_older_man(c, 540, 820)
        # Wrench turning motion
        ang = math.sin(t * 7.0) * 0.35
        c.save()
        c.translate(650, 995)
        c.rotate(ang)
        c.set_source_rgb(0.82, 0.86, 0.90)
        rrect(c, -12, -80, 24, 95, 8)
        c.fill()
        c.restore()
        draw_time_pill(c, "11:55 PM · RAIN")
        caption(c, "One board. Four bolts.")

    elif t < 20.0:
        # Packs up and leaves into the mist
        bg_street(c, t, dawn=False, rain=True)
        draw_bench(c, broken=False, fixed_board=True)
        walk = ease(t, 15.0, 19.5)
        draw_older_man(c, 540 - walk * 480, 850)
        draw_toolbox(c, 480 - walk * 480, 1110)
        draw_time_pill(c, "11:59 PM · DONE")
        caption(c, "Home before midnight.")

    elif t < 26.5:
        # Morning sunrise: nurse sits on dry fixed bench
        bg_street(c, t, dawn=True, rain=False)
        draw_bench(c, broken=False, fixed_board=True)
        # Nurse seated
        nx = 540
        rrect(c, nx - 85, 760, 170, 235, 50)
        c.set_source_rgb(*SCRUBS)
        c.fill()
        c.arc(nx, 690, 74, 0, 2 * math.pi)
        c.set_source_rgb(*SKIN_NURSE)
        c.fill()
        c.set_source_rgb(0.12, 0.10, 0.12)
        c.arc(nx, 675, 76, math.pi, 2 * math.pi)
        c.fill()
        c.set_source_rgb(0.1, 0.1, 0.12)
        c.arc(nx - 24, 686, 8, 0, 2 * math.pi)
        c.arc(nx + 24, 686, 8, 0, 2 * math.pi)
        c.fill()
        c.set_line_width(6)
        c.arc(nx, 706, 22, 0.15 * math.pi, 0.85 * math.pi)
        c.stroke()
        draw_time_pill(c, "06:45 AM · DRY", dawn=True)
        caption(c, "She didn't know", "who fixed it.")

    else:
        # End card (loops cleanly)
        bg_street(c, t, dawn=True, rain=False)
        sprout(c, 540, 480, 120)
        txt(c, "Small Win Films", 540, 680, 64, CREAM, F_HEAD, "c", stroke=INK, sw=10)
        txt(c, "Fixed without", 540, 840, 56, CREAM, F_HEAD, "c", stroke=INK, sw=10)
        txt(c, "anyone watching.", 540, 915, 56, AMBER, F_HEAD, "c", stroke=INK, sw=10)
        rrect(c, 290, 1020, 500, 110, 55)
        c.set_source_rgb(*INK)
        c.fill()
        txt(c, "SUBSCRIBE", 540, 1094, 52, AMBER, F_HEAD, "c")


def render_video(out_mp4):
    here = os.path.dirname(os.path.abspath(__file__))
    wav = os.path.join(here, "bench_mix.wav")
    silent = os.path.join(here, "bench_silent.mp4")
    subprocess.run([sys.executable, os.path.join(here, "bench_audio.py"), wav], check=True)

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
    bg_street(c, 0.5, dawn=False, rain=True)
    draw_bench(c, broken=True)
    draw_toolbox(c, 430, 1180)
    draw_time_pill(c, "11:40 PM · RAIN")
    txt(c, "MIDNIGHT.", 540, 620, 76, CREAM, F_HEAD, "c", stroke=INK, sw=14)
    txt(c, "NOBODY WAS WATCHING.", 540, 710, 62, AMBER, F_HEAD, "c", stroke=INK, sw=14)
    surf.write_to_png(out_png)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "render":
        render_video(sys.argv[2])
    elif cmd == "cover":
        render_cover(sys.argv[2])
