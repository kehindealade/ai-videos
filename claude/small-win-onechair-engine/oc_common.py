"""Shared visual primitives for Small Win Films Film 9: 'The Apartment With One Chair'
Look: Sunlit Architectural Studio Floor-Plan (Alabaster, Terracotta, Sage, Warm Oak).
"""
import math
import cairo

ALABASTER = (0.965, 0.949, 0.914)     # #F6F2E9 sunlit wall
FLOOR_OAK = (0.875, 0.788, 0.665)     # warm studio wood floor
WALL_LINE = (0.20, 0.22, 0.24)        # crisp architectural ink
TERRACOTTA = (0.84, 0.41, 0.25)       # #D66940 accent
SAGE = (0.29, 0.50, 0.36)             # #4A805C plant / peace
SUNBEAM = (1.00, 0.93, 0.70)          # diagonal window sunlight
NAVY_TEXT = (0.12, 0.16, 0.22)
WHITE = (0.99, 0.99, 0.98)
AMBER = (0.94, 0.62, 0.12)
SLATE = (0.44, 0.48, 0.52)

FONT_HEAD = "Anton"
FONT_BODY = "Inter"
FONT_MONO = "DejaVu Sans Mono"


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def ease_out(t):
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def rounded_rect(ctx, x, y, w, h, r=14):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def draw_text(ctx, text, x, y, size=48, color=NAVY_TEXT, font=FONT_BODY, bold=True, align="left", max_w=None):
    weight = cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    ext = ctx.text_extents(text)
    if max_w and ext.width > max_w and ext.width > 0:
        ctx.set_font_size(max(20, size * (max_w / ext.width)))
        ext = ctx.text_extents(text)
    tx = x
    if align == "center":
        tx = x - ext.width / 2 - ext.x_bearing
    elif align == "right":
        tx = x - ext.width - ext.x_bearing
    ctx.set_source_rgba(color[0], color[1], color[2], color[3] if len(color) > 3 else 1.0)
    ctx.move_to(tx, y)
    ctx.show_text(text)
    return ext.width


def draw_studio_bg(ctx, W, H, t, warm_progress=0.0):
    """Full-bleed architectural sunlit studio backdrop that warms up from Day 1 to Day 90."""
    pat = cairo.LinearGradient(0, 0, W, H)
    # Cool empty slate-alabaster on Day 1 -> warm golden alabaster on Day 90
    r0 = 0.89 + 0.08 * warm_progress
    g0 = 0.90 + 0.05 * warm_progress
    b0 = 0.91 - 0.04 * warm_progress
    pat.add_color_stop_rgb(0, r0, g0, b0)
    pat.add_color_stop_rgb(1, r0 - 0.06, g0 - 0.07, b0 - 0.08)
    ctx.set_source(pat)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    # Architectural floor-plan drafting grid
    ctx.set_source_rgba(0.18, 0.22, 0.28, 0.06)
    ctx.set_line_width(1.5)
    step = 80
    ox = (t * 8.0) % step
    x = ox
    while x < W:
        ctx.move_to(x, 0)
        ctx.line_to(x, H)
        x += step
    y = 0
    while y < H:
        ctx.move_to(0, y)
        ctx.line_to(W, y)
        y += step
    ctx.stroke()

    # Animated diagonal sunbeam drifting gently across the room
    shift = 35 * math.sin(t * 0.5)
    ctx.set_source_rgba(SUNBEAM[0], SUNBEAM[1], SUNBEAM[2], 0.14 + 0.16 * warm_progress)
    ctx.move_to(W * 0.12 + shift, 0)
    ctx.line_to(W * 0.44 + shift, 0)
    ctx.line_to(W * 0.72 + shift, H)
    ctx.line_to(W * 0.36 + shift, H)
    ctx.close_path()
    ctx.fill()


def draw_chair(ctx, cx, cy, scale=1.0, col=TERRACOTTA):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    ctx.set_line_width(8)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(*WALL_LINE)
    # Legs
    ctx.move_to(-45, 20)
    ctx.line_to(-52, 95)
    ctx.move_to(45, 20)
    ctx.line_to(52, 95)
    ctx.stroke()
    # Seat & back
    rounded_rect(ctx, -56, 2, 112, 26, 8)
    ctx.set_source_rgb(*col)
    ctx.fill_preserve()
    ctx.set_source_rgb(*WALL_LINE)
    ctx.set_line_width(5)
    ctx.stroke()
    rounded_rect(ctx, -50, -88, 100, 82, 14)
    ctx.set_source_rgb(*col)
    ctx.fill_preserve()
    ctx.set_source_rgb(*WALL_LINE)
    ctx.stroke()
    ctx.restore()


def draw_plant(ctx, cx, cy, scale=1.0, t=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    sway = 5 * math.sin(t * 2.2)
    # Leaves
    for ang, dx, dy in [(-0.5, -36, -65), (0.0, 0, -85), (0.5, 36, -65)]:
        ctx.save()
        ctx.translate(dx + sway * 0.5, dy)
        ctx.rotate(ang + sway * 0.01)
        ctx.new_sub_path()
        ctx.arc(0, 0, 28, 0, 2 * math.pi)
        ctx.set_source_rgb(*SAGE)
        ctx.fill_preserve()
        ctx.set_source_rgb(*WALL_LINE)
        ctx.set_line_width(4)
        ctx.stroke()
        ctx.restore()
    # Terracotta pot
    rounded_rect(ctx, -38, -20, 76, 66, 10)
    ctx.set_source_rgb(*TERRACOTTA)
    ctx.fill_preserve()
    ctx.set_source_rgb(*WALL_LINE)
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.restore()


def draw_lamp(ctx, cx, cy, scale=1.0, t=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    pulse = 0.85 + 0.15 * math.sin(t * 3.0)
    rad = cairo.RadialGradient(0, -60, 10, 0, -60, 140)
    rad.add_color_stop_rgba(0, SUNBEAM[0], SUNBEAM[1], SUNBEAM[2], 0.55 * pulse)
    rad.add_color_stop_rgba(1, 1, 0.9, 0.6, 0.0)
    ctx.set_source(rad)
    ctx.new_sub_path()
    ctx.arc(0, -60, 140, 0, 2 * math.pi)
    ctx.fill()
    # Stand
    ctx.set_source_rgb(*WALL_LINE)
    ctx.set_line_width(8)
    ctx.move_to(0, -45)
    ctx.line_to(0, 95)
    ctx.move_to(-35, 95)
    ctx.line_to(35, 95)
    ctx.stroke()
    # Shade
    ctx.move_to(-42, -95)
    ctx.line_to(42, -95)
    ctx.line_to(58, -42)
    ctx.line_to(-58, -42)
    ctx.close_path()
    ctx.set_source_rgb(*AMBER)
    ctx.fill_preserve()
    ctx.set_source_rgb(*WALL_LINE)
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.restore()


def draw_day_bar(ctx, x, y, w, day_num, label):
    rounded_rect(ctx, x, y, w, 92, 16)
    ctx.set_source_rgb(*NAVY_TEXT)
    ctx.fill_preserve()
    ctx.set_source_rgb(*TERRACOTTA)
    ctx.set_line_width(4)
    ctx.stroke()
    draw_text(ctx, f"DAY {day_num} OF 90", x + 28, y + 40, size=28, color=SUNBEAM, font=FONT_MONO)
    draw_text(ctx, label, x + w - 28, y + 40, size=28, color=WHITE, font=FONT_HEAD, bold=False, align="right")
    rounded_rect(ctx, x + 28, y + 58, w - 56, 18, 9)
    ctx.set_source_rgba(1, 1, 1, 0.16)
    ctx.fill()
    rounded_rect(ctx, x + 28, y + 58, max(20, (w - 56) * (day_num / 90.0)), 18, 9)
    ctx.set_source_rgb(*(SAGE if day_num >= 90 else TERRACOTTA))
    ctx.fill()


def draw_caption(ctx, text, W, y, max_w=1450, font_size=46):
    if not text:
        return
    ctx.select_font_face(FONT_BODY, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(font_size)
    ext = ctx.text_extents(text)
    pw = min(max_w, ext.width + 72)
    ph = int(font_size * 1.65)
    bx = (W - pw) / 2
    by = y - ph / 2
    rounded_rect(ctx, bx, by, pw, ph, 14)
    ctx.set_source_rgba(0.11, 0.14, 0.19, 0.93)
    ctx.fill_preserve()
    ctx.set_source_rgb(*TERRACOTTA)
    ctx.set_line_width(3)
    ctx.stroke()
    draw_text(ctx, text, W / 2, by + ph * 0.68, size=font_size, color=WHITE, font=FONT_BODY, bold=True, align="center", max_w=pw - 40)
