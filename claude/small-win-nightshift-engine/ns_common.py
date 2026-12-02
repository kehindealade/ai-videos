"""Shared visual primitives for Small Win Films Film 10: 'Nobody Clapped When He Clocked Out'
Look: Night-Shift Warehouse Blueprint (Cool Slate-Blue + Safety Yellow -> Warm Sunrise Amber).
"""
import math
import cairo

SLATE_BG = (0.071, 0.102, 0.149)      # #121A26 deep night warehouse
STEEL = (0.294, 0.396, 0.518)         # #4B6584 structural steel
SAFETY_YEL = (0.965, 0.765, 0.141)    # #F6C324 safety yellow
AMBER_DAWN = (0.949, 0.600, 0.290)    # #F2994A sunrise amber
GOLD_LIGHT = (1.000, 0.878, 0.510)    # #FFE082 morning gold
MINT_OK = (0.310, 0.808, 0.616)       # #4FCE9D confirmation green
RED_ALERT = (0.920, 0.340, 0.340)     # layoff notice accent
WHITE = (0.975, 0.980, 0.990)
CARD_DARK = (0.105, 0.145, 0.208)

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


def draw_warehouse_bg(ctx, W, H, t, dawn=0.0):
    """Full-bleed night warehouse shifting to warm sunrise amber at the climax."""
    pat = cairo.LinearGradient(0, 0, 0, H)
    r0 = SLATE_BG[0] + 0.12 * dawn
    g0 = SLATE_BG[1] + 0.08 * dawn
    b0 = SLATE_BG[2] - 0.02 * dawn
    r1 = 0.045 + 0.14 * dawn
    g1 = 0.068 + 0.09 * dawn
    b1 = 0.105 - 0.02 * dawn
    pat.add_color_stop_rgb(0, r0, g0, b0)
    pat.add_color_stop_rgb(1, r1, g1, b1)
    ctx.set_source(pat)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    # Overhead warehouse steel beams + drifting fluorescent light cones
    ctx.set_source_rgba(STEEL[0], STEEL[1], STEEL[2], 0.16)
    ctx.set_line_width(3)
    step = 180
    for bx in range(90, W, step):
        ctx.move_to(bx, 0)
        ctx.line_to(bx, H)
    ctx.stroke()

    # Fast crisp overhead warehouse light cones (polygon beams instead of heavy full-screen radial gradients)
    col = AMBER_DAWN if dawn > 0.5 else (0.65, 0.80, 0.96)
    ctx.set_source_rgba(col[0], col[1], col[2], 0.09 + 0.08 * dawn)
    for idx in range(3):
        lx = W * (0.20 + 0.30 * idx) + 28 * math.sin(t * 0.7 + idx)
        ctx.move_to(lx - 45, 0)
        ctx.line_to(lx + 45, 0)
        ctx.line_to(lx + W * 0.16, H)
        ctx.line_to(lx - W * 0.16, H)
        ctx.close_path()
        ctx.fill()

    # Safety hazard stripe line near very bottom (subtle full-bleed motion)
    stripe_off = (t * 36.0) % 48
    ctx.set_source_rgba(SAFETY_YEL[0], SAFETY_YEL[1], SAFETY_YEL[2], 0.18)
    for sx in range(-48, W + 48, 48):
        ctx.move_to(sx + stripe_off, H - 14)
        ctx.line_to(sx + 20 + stripe_off, H - 14)
        ctx.line_to(sx + 8 + stripe_off, H)
        ctx.line_to(sx - 12 + stripe_off, H)
        ctx.close_path()
        ctx.fill()


def draw_punch_clock(ctx, cx, cy, time_str="02:14 AM", sub="SHIFT #412", scale=1.0, accent=SAFETY_YEL, t=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    rounded_rect(ctx, -210, -110, 420, 220, 22)
    ctx.set_source_rgb(*CARD_DARK)
    ctx.fill_preserve()
    ctx.set_source_rgb(*accent)
    ctx.set_line_width(6)
    ctx.stroke()

    # Inner LED screen
    rounded_rect(ctx, -182, -78, 364, 114, 12)
    ctx.set_source_rgb(0.03, 0.05, 0.08)
    ctx.fill()
    # Blinking colon
    shown = time_str if int(t * 2) % 2 == 0 else time_str.replace(":", " ")
    draw_text(ctx, shown, 0, 10, size=76, color=accent, font=FONT_MONO, bold=True, align="center")
    draw_text(ctx, sub, 0, 82, size=32, color=WHITE, font=FONT_HEAD, bold=False, align="center")
    ctx.restore()


def draw_coffee_pot(ctx, cx, cy, scale=1.0, t=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    # Carafe body
    rounded_rect(ctx, -64, -30, 128, 126, 28)
    ctx.set_source_rgba(0.85, 0.92, 0.98, 0.22)
    ctx.fill_preserve()
    ctx.set_source_rgb(*WHITE)
    ctx.set_line_width(5)
    ctx.stroke()
    # Coffee liquid inside
    rounded_rect(ctx, -56, 18, 112, 72, 20)
    ctx.set_source_rgb(0.32, 0.16, 0.08)
    ctx.fill()
    # Handle
    ctx.set_source_rgb(*SAFETY_YEL)
    ctx.set_line_width(9)
    ctx.new_sub_path()
    ctx.arc(64, 24, 34, -math.pi / 2, math.pi / 2)
    ctx.stroke()
    # Lid
    rounded_rect(ctx, -54, -52, 108, 26, 8)
    ctx.set_source_rgb(*CARD_DARK)
    ctx.fill_preserve()
    ctx.set_source_rgb(*WHITE)
    ctx.set_line_width(4)
    ctx.stroke()
    # Steam wisps
    ctx.set_source_rgba(GOLD_LIGHT[0], GOLD_LIGHT[1], GOLD_LIGHT[2], 0.7)
    ctx.set_line_width(5)
    for dx in (-26, 0, 26):
        sy = -66 - ((t * 32 + abs(dx)) % 34)
        ctx.move_to(dx, sy + 18)
        ctx.curve_to(dx - 10, sy + 6, dx + 10, sy - 6, dx, sy - 18)
        ctx.stroke()
    ctx.restore()


def draw_caption(ctx, text, W, y, max_w=1480, font_size=46, accent=SAFETY_YEL):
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
    ctx.set_source_rgba(0.06, 0.09, 0.14, 0.94)
    ctx.fill_preserve()
    ctx.set_source_rgb(*accent)
    ctx.set_line_width(3)
    ctx.stroke()
    draw_text(ctx, text, W / 2, by + ph * 0.68, size=font_size, color=WHITE, font=FONT_BODY, bold=True, align="center", max_w=pw - 40)
