import cairo, math

VW, VH, FPS = 1080, 1920, 30
H = "Inter"
SEG = "DejaVu Sans Mono"

RUST = (0.76, 0.31, 0.19)
AMBER = (0.96, 0.72, 0.28)
GLASS = (0.74, 0.87, 0.94)
SLATE = (0.11, 0.14, 0.20)
CREAM = (0.98, 0.95, 0.89)
INK = (0.09, 0.11, 0.16)
GREEN_LED = (0.20, 0.90, 0.45)
RED_LED = (0.94, 0.24, 0.24)
WHITE = (1.0, 1.0, 1.0)
SKIN = (0.34, 0.20, 0.14)
SILVER = (0.86, 0.88, 0.91)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def e(t, a, b):
    x = clamp((t - a) / max(1e-6, b - a))
    return x * x * (3 - 2 * x)


def back(x):
    x = clamp(x)
    s = 1.70158
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def lerp(a, b, k):
    return a + (b - a) * k


def mix(c1, c2, k):
    return tuple(lerp(a, b, k) for a, b in zip(c1, c2))


def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


def font(c, name, bold=True):
    c.select_font_face(
        name,
        cairo.FONT_SLANT_NORMAL,
        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL,
    )


def txt(c, s, x, y, size, col, f=H, align="c", a=1.0, bold=True, stroke=None, sw=10):
    font(c, f, bold)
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


def sprout(c, x, y, s, a=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.set_source_rgba(0.95, 0.65, 0.20, a)
    c.arc(0, 0, 70, math.pi, 2 * math.pi)
    c.fill()
    c.set_line_width(10)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(-3, 4):
        ang = math.pi * 1.5 + k * 0.38
        c.move_to(math.cos(ang) * 88, math.sin(ang) * 88)
        c.line_to(math.cos(ang) * 112, math.sin(ang) * 112)
        c.stroke()
    c.set_source_rgba(0.11, 0.45, 0.49, a)
    c.set_line_width(12)
    c.move_to(-130, 0)
    c.line_to(130, 0)
    c.stroke()
    c.set_source_rgba(0.18, 0.62, 0.38, a)
    c.set_line_width(12)
    c.move_to(0, 0)
    c.curve_to(0, -30, 2, -50, 0, -70)
    c.stroke()
    for sx in (-1, 1):
        c.move_to(0, -52)
        c.curve_to(sx * 20, -90, sx * 55, -90, sx * 62, -70)
        c.curve_to(sx * 40, -45, sx * 15, -46, 0, -52)
        c.fill()
    c.restore()


def draw_woman(c, x, y, scale=1.0, age=1.0, smile=0.0, holding_box=False, mug_col=None, profile=False):
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)

    hair_col = mix((0.18, 0.14, 0.12), SILVER, age)
    # Torso / rust blazer over cream blouse
    rrect(c, -82, 40, 164, 240, 38)
    c.set_source_rgb(*RUST)
    c.fill()
    c.move_to(-26, 40)
    c.line_to(26, 40)
    c.line_to(0, 155)
    c.close_path()
    c.set_source_rgb(*CREAM)
    c.fill()

    # Neck & head
    rrect(c, -22, 8, 44, 46, 14)
    c.set_source_rgb(*SKIN)
    c.fill()

    # Hair back
    c.arc(0, -52, 74, 0, 2 * math.pi)
    c.set_source_rgb(*hair_col)
    c.fill()
    c.arc(-36, -34, 40, 0, 2 * math.pi)
    c.fill()
    c.arc(36, -34, 40, 0, 2 * math.pi)
    c.fill()

    # Face
    c.arc(6 if profile else 0, -44, 58, 0, 2 * math.pi)
    c.set_source_rgb(*SKIN)
    c.fill()

    # Gold hoop earrings
    c.set_source_rgb(0.95, 0.78, 0.28)
    c.set_line_width(5)
    if profile:
        c.arc(-44, -24, 15, 0, 2 * math.pi)
        c.stroke()
    else:
        c.arc(-56, -24, 14, 0, 2 * math.pi)
        c.stroke()
        c.arc(56, -24, 14, 0, 2 * math.pi)
        c.stroke()

    # Tortoiseshell round glasses
    c.set_source_rgb(0.32, 0.18, 0.08)
    c.set_line_width(6)
    if profile:
        c.arc(28, -50, 18, 0, 2 * math.pi)
        c.stroke()
        c.move_to(10, -50)
        c.line_to(-42, -52)
        c.stroke()
        c.arc(31, -50, 5, 0, 2 * math.pi)
        c.set_source_rgb(*INK)
        c.fill()
    else:
        c.arc(-22, -50, 18, 0, 2 * math.pi)
        c.stroke()
        c.arc(22, -50, 18, 0, 2 * math.pi)
        c.stroke()
        c.move_to(-4, -50)
        c.line_to(4, -50)
        c.stroke()
        for ex in (-22, 22):
            c.arc(ex, -50, 5, 0, 2 * math.pi)
            c.set_source_rgb(*INK)
            c.fill()

    # Mouth
    c.set_source_rgb(0.18, 0.08, 0.06)
    c.set_line_width(5)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if smile > 0.2:
        c.arc(18 if profile else 0, -24, 16, 0.15 * math.pi, 0.85 * math.pi)
    elif smile < -0.2:
        c.arc(18 if profile else 0, -10, 14, 1.15 * math.pi, 1.85 * math.pi)
    else:
        mx = 18 if profile else 0
        c.move_to(mx - 12, -20)
        c.line_to(mx + 12, -20)
    c.stroke()

    if holding_box:
        # Cardboard box held firmly in arms
        c.set_source_rgb(0.78, 0.62, 0.42)
        rrect(c, -96, 118, 192, 130, 10)
        c.fill()
        c.set_source_rgb(0.62, 0.47, 0.30)
        c.set_line_width(4)
        c.stroke()
        # Cream label
        rrect(c, -74, 144, 148, 72, 6)
        c.set_source_rgb(*CREAM)
        c.fill()
        # Hands gripping sides
        c.set_source_rgb(*SKIN)
        rrect(c, -112, 155, 26, 46, 12)
        c.fill()
        rrect(c, 86, 155, 26, 46, 12)
        c.fill()

    if mug_col is not None:
        c.set_source_rgb(*mug_col)
        rrect(c, 58, 120, 38, 46, 6)
        c.fill()
        c.set_source_rgb(*SKIN)
        c.arc(62, 145, 16, 0, 2 * math.pi)
        c.fill()

    c.restore()


def caption_card(c, line1, line2="", y=1185, a=1.0):
    if a <= 0.01:
        return
    c.save()
    lines = [line1] + ([line2] if line2 else [])
    w = max(txt_width(c, l, 56) for l in lines) + 96
    w = max(420, min(900, w))
    h = 96 if len(lines) == 1 else 164
    x = (VW - w) / 2
    top = y - h / 2
    rrect(c, x, top, w, h, 24)
    c.set_source_rgba(0.08, 0.10, 0.15, 0.90 * a)
    c.fill()
    rrect(c, x, top, w, h, 24)
    c.set_source_rgba(*AMBER, 0.85 * a)
    c.set_line_width(4)
    c.stroke()
    if len(lines) == 1:
        txt(c, line1, VW / 2, top + 66, 56, CREAM, H, "c", a)
    else:
        txt(c, line1, VW / 2, top + 66, 54, CREAM, H, "c", a)
        txt(c, line2, VW / 2, top + 132, 54, AMBER, H, "c", a)
    c.restore()


def txt_width(c, s, size, f=H):
    font(c, f, True)
    c.set_font_size(size)
    return c.text_extents(s).width
