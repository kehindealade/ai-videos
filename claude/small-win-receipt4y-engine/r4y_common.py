"""Shared visual primitives for Small Win Films Film 8: 'He Kept the Receipt for Four Years'
Look: Late-Night Chrome Diner Neon + Warm Mirror Reflection (never used before).
"""
import math
import cairo

# Palette: Deep Espresso/Burgundy Diner Night + Warm Neon Rose + Chrome Silver + Cream Receipt
DINER_DARK = (0.095, 0.065, 0.085)     # #181016 deep espresso-plum night
DINER_WALL = (0.155, 0.105, 0.130)     # #271B21 warm diner booth dark
CHROME = (0.78, 0.82, 0.86)            # brushed chrome trim
CHROME_DARK = (0.42, 0.46, 0.52)
NEON_ROSE = (0.96, 0.34, 0.46)         # #F55775 diner neon rose
NEON_WARM = (0.98, 0.72, 0.28)         # #FAB847 warm tungsten diner glow
CREAM = (0.97, 0.94, 0.87)             # receipt paper / porcelain mug
INK = (0.11, 0.09, 0.12)
WHITE = (0.985, 0.985, 0.985)
MINT_BILL = (0.18, 0.68, 0.46)         # $20 bill green
MIRROR_GLASS = (0.18, 0.22, 0.27)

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


def draw_text(ctx, text, x, y, size=48, color=WHITE, font=FONT_BODY, bold=True, align="left", max_w=None):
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


def draw_diner_bg(ctx, W, H, t, warm=False):
    """Full-bleed late-night chrome diner background with subtle neon glow and moving sheen."""
    pat = cairo.LinearGradient(0, 0, 0, H)
    if warm:
        pat.add_color_stop_rgb(0, 0.16, 0.10, 0.09)
        pat.add_color_stop_rgb(1, 0.24, 0.15, 0.11)
    else:
        pat.add_color_stop_rgb(0, DINER_DARK[0], DINER_DARK[1], DINER_DARK[2])
        pat.add_color_stop_rgb(1, DINER_WALL[0], DINER_WALL[1], DINER_WALL[2])
    ctx.set_source(pat)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    # Soft breathing neon glow from diner window
    gx = W * (0.25 + 0.05 * math.sin(t * 0.6))
    gy = H * 0.28
    rad = cairo.RadialGradient(gx, gy, 30, gx, gy, max(W, H) * 0.65)
    col = NEON_WARM if warm else NEON_ROSE
    rad.add_color_stop_rgba(0, col[0], col[1], col[2], 0.18)
    rad.add_color_stop_rgba(1, 0, 0, 0, 0.0)
    ctx.set_source(rad)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    # Horizontal brushed chrome rail lines moving subtly
    ctx.set_source_rgba(CHROME[0], CHROME[1], CHROME[2], 0.07)
    ctx.set_line_width(2)
    off = (t * 12.0) % 80
    y = off
    while y < H:
        ctx.move_to(0, y)
        ctx.line_to(W, y)
        y += 80
    ctx.stroke()


def draw_taped_receipt(ctx, x, y, w, h, lines, total_txt, angle=0.0, t=0.0, taped=True):
    """Cream diner receipt with semi-transparent scotch tape at the top."""
    ctx.save()
    ctx.translate(x + w / 2, y + h / 2)
    ctx.rotate(angle)
    rx, ry = -w / 2, -h / 2

    # Shadow
    ctx.set_source_rgba(0, 0, 0, 0.45)
    ctx.rectangle(rx + 10, ry + 12, w, h)
    ctx.fill()

    # Paper
    ctx.set_source_rgb(*CREAM)
    ctx.rectangle(rx, ry, w, h)
    ctx.fill()

    # Scotch tape strip at top
    if taped:
        ctx.save()
        ctx.translate(0, ry + 8)
        ctx.rotate(-0.04)
        ctx.set_source_rgba(0.95, 0.96, 0.90, 0.55)
        ctx.rectangle(-70, -18, 140, 36)
        ctx.fill()
        ctx.restore()

    draw_text(ctx, "MIDNIGHT DINER", 0, ry + 66, size=38, color=INK, font=FONT_HEAD, bold=False, align="center", max_w=w - 36)
    ctx.set_source_rgba(0.2, 0.2, 0.2, 0.45)
    ctx.set_line_width(2)
    ctx.set_dash([6, 5])
    ctx.move_to(rx + 24, ry + 84)
    ctx.line_to(rx + w - 24, ry + 84)
    ctx.stroke()
    ctx.set_dash([])

    cy = ry + 132
    for lbl, val in lines:
        draw_text(ctx, lbl, rx + 26, cy, size=28, color=INK, font=FONT_MONO, bold=True)
        draw_text(ctx, val, rx + w - 26, cy, size=28, color=INK, font=FONT_MONO, bold=True, align="right")
        cy += 48

    ctx.set_source_rgb(*INK)
    ctx.set_line_width(3)
    ctx.move_to(rx + 24, ry + h - 92)
    ctx.line_to(rx + w - 24, ry + h - 92)
    ctx.stroke()
    draw_text(ctx, "TOTAL", rx + 26, ry + h - 38, size=36, color=INK, font=FONT_HEAD, bold=False)
    draw_text(ctx, total_txt, rx + w - 26, ry + h - 38, size=44, color=NEON_ROSE, font=FONT_HEAD, bold=False, align="right")
    ctx.restore()


def draw_twenty_bill(ctx, x, y, w, h, angle=0.0, alpha=1.0):
    """Clean stylized $20 bill sliding under a diner coffee mug."""
    ctx.save()
    ctx.translate(x + w / 2, y + h / 2)
    ctx.rotate(angle)
    rounded_rect(ctx, -w / 2, -h / 2, w, h, 10)
    ctx.set_source_rgba(MINT_BILL[0], MINT_BILL[1], MINT_BILL[2], alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.92, 0.98, 0.94, 0.85 * alpha)
    ctx.set_line_width(4)
    ctx.stroke()
    draw_text(ctx, "$20", 0, 22, size=62, color=(WHITE[0], WHITE[1], WHITE[2], alpha), font=FONT_HEAD, bold=False, align="center")
    ctx.restore()


def draw_coffee_mug(ctx, cx, cy, r=68, t=0.0):
    """Porcelain diner mug with animated rising steam."""
    # Handle
    ctx.new_sub_path()
    ctx.arc(cx + r - 4, cy, r * 0.42, -math.pi / 2, math.pi / 2)
    ctx.set_source_rgb(*CREAM)
    ctx.set_line_width(14)
    ctx.stroke()
    # Body
    rounded_rect(ctx, cx - r, cy - r * 0.85, r * 2, r * 1.7, 18)
    ctx.set_source_rgb(*CREAM)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(5)
    ctx.stroke()
    # Steam wisps
    for i in range(3):
        sx = cx - 32 + i * 32
        sy = cy - r - 18 - ((t * 38 + i * 24) % 68)
        ctx.set_source_rgba(1, 1, 1, 0.5)
        ctx.set_line_width(5)
        ctx.move_to(sx, sy + 24)
        ctx.line_to(sx + 8 * math.sin(t * 4 + i), sy)
        ctx.stroke()


def draw_year_badge(ctx, x, y, text, accent=NEON_WARM):
    rounded_rect(ctx, x, y, 360, 88, 16)
    ctx.set_source_rgba(0.06, 0.04, 0.07, 0.90)
    ctx.fill_preserve()
    ctx.set_source_rgb(*accent)
    ctx.set_line_width(4)
    ctx.stroke()
    draw_text(ctx, text, x + 180, y + 60, size=44, color=accent, font=FONT_HEAD, bold=False, align="center")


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
    ctx.set_source_rgba(0.06, 0.04, 0.07, 0.92)
    ctx.fill_preserve()
    ctx.set_source_rgb(*NEON_WARM)
    ctx.set_line_width(3)
    ctx.stroke()
    draw_text(ctx, text, W / 2, by + ph * 0.68, size=font_size, color=WHITE, font=FONT_BODY, bold=True, align="center", max_w=pw - 40)
