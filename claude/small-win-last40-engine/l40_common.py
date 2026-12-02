"""Shared visual primitives for Small Win Films 'The Last $40 Before Friday' (Graphic-Novel Newsprint & Night-Teal)."""
import math
import cairo

# Palette: Warm Graphic-Novel Newsprint + Deep Night-Teal Shadows + Amber/Crimson/Emerald accents
PAPER = (0.957, 0.933, 0.878)         # #F4EEE0 warm newsprint
PAPER_WARM = (0.985, 0.955, 0.885)    # sunrise newsprint
TEAL_DARK = (0.075, 0.145, 0.195)     # #132532 deep night teal
TEAL_MID = (0.125, 0.235, 0.305)      # #203C4E slate teal
INK = (0.102, 0.114, 0.141)           # #1A1D24 bold graphic-novel ink
INK_SOFT = (0.34, 0.37, 0.42)
WHITE = (0.985, 0.985, 0.98)
AMBER = (0.961, 0.620, 0.043)         # #F59E0B low-fuel glow / lamp
SUN_GOLD = (0.988, 0.780, 0.220)      # #FCC738 Friday sunrise
CRIMSON = (0.863, 0.180, 0.180)       # #DC2E2E danger / low balance
EMERALD = (0.063, 0.725, 0.506)       # #10B981 direct deposit / small win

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


def draw_text(ctx, text, x, y, size=48, color=INK, font=FONT_BODY, bold=True, align="left", max_w=None):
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


def draw_bg_mood(ctx, W, H, t, mood="night"):
    """Full-bleed graphic-novel backdrop with subtle moving grain/light."""
    pat = cairo.LinearGradient(0, 0, 0, H)
    if mood == "night":
        pat.add_color_stop_rgb(0, 0.06, 0.12, 0.17)
        pat.add_color_stop_rgb(1, 0.11, 0.20, 0.26)
    elif mood == "day":
        pat.add_color_stop_rgb(0, 0.94, 0.91, 0.84)
        pat.add_color_stop_rgb(1, 0.87, 0.83, 0.75)
    elif mood == "rain":
        pat.add_color_stop_rgb(0, 0.08, 0.13, 0.18)
        pat.add_color_stop_rgb(1, 0.15, 0.21, 0.26)
    else:  # sunrise
        pat.add_color_stop_rgb(0, 0.99, 0.82, 0.42)
        pat.add_color_stop_rgb(0.55, 0.98, 0.92, 0.76)
        pat.add_color_stop_rgb(1, 0.95, 0.90, 0.80)
    ctx.set_source(pat)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    # Subtle animated halftone / ink hatch lines for graphic-novel feel
    step = 90
    ox = (t * 10.0) % step
    ctx.set_source_rgba(0, 0, 0, 0.035 if mood in ("day", "sunrise") else 0.08)
    ctx.set_line_width(1.5)
    x = -step + ox
    while x < W + step:
        ctx.move_to(x, 0)
        ctx.line_to(x - 140, H)
        x += step
    ctx.stroke()


def draw_rain(ctx, W, H, t, count=55):
    ctx.set_source_rgba(0.72, 0.84, 0.95, 0.32)
    ctx.set_line_width(2.5)
    for i in range(count):
        rx = ((i * 197 + t * 180) % (W + 200)) - 100
        ry = ((i * 131 + t * 760) % (H + 120)) - 60
        ctx.move_to(rx, ry)
        ctx.line_to(rx - 14, ry + 42)
    ctx.stroke()


def draw_balance_ticker(ctx, x, y, balance_str, day_str, danger=False, paid=False, scale=1.0):
    """Crisp graphic-novel checking balance HUD pill."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    bw, bh = 370, 108
    # Hard ink offset shadow
    rounded_rect(ctx, 8, 8, bw, bh, 16)
    ctx.set_source_rgba(0, 0, 0, 0.45)
    ctx.fill()

    rounded_rect(ctx, 0, 0, bw, bh, 16)
    ctx.set_source_rgb(*(EMERALD if paid else (CRIMSON if danger else INK)))
    ctx.fill_preserve()
    ctx.set_source_rgb(*WHITE)
    ctx.set_line_width(4)
    ctx.stroke()

    draw_text(ctx, day_str, 24, 34, size=24, color=SUN_GOLD if not paid else WHITE, font=FONT_MONO, bold=True)
    draw_text(ctx, balance_str, 24, 88, size=56, color=WHITE, font=FONT_HEAD, bold=False)
    ctx.restore()


def draw_story_caption(ctx, text, W, y, max_w=1400, font_size=46):
    """High-contrast graphic-novel story line pill."""
    if not text:
        return
    ctx.select_font_face(FONT_BODY, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(font_size)
    ext = ctx.text_extents(text)
    pw = min(max_w, ext.width + 72)
    ph = int(font_size * 1.65)
    bx = (W - pw) / 2
    by = y - ph / 2
    rounded_rect(ctx, bx + 6, by + 6, pw, ph, 14)
    ctx.set_source_rgba(0, 0, 0, 0.45)
    ctx.fill()
    rounded_rect(ctx, bx, by, pw, ph, 14)
    ctx.set_source_rgba(0.08, 0.10, 0.14, 0.92)
    ctx.fill_preserve()
    ctx.set_source_rgb(*AMBER)
    ctx.set_line_width(3)
    ctx.stroke()
    draw_text(ctx, text, W / 2, by + ph * 0.68, size=font_size, color=WHITE, font=FONT_BODY, bold=True, align="center", max_w=pw - 40)


def draw_character_head(ctx, cx, cy, r=120, expr="tense", look_x=0.0):
    """Clean, expressive graphic-novel adult face (large enough for >=1/3 frame close-ups)."""
    ctx.save()
    ctx.translate(cx, cy)
    # Neck & shoulders
    ctx.set_source_rgb(0.20, 0.29, 0.38)
    rounded_rect(ctx, -r * 1.15, r * 0.72, r * 2.3, r * 1.1, 44)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6)
    ctx.stroke()

    # Face circle
    ctx.new_sub_path()
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.set_source_rgb(0.86, 0.68, 0.55)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6)
    ctx.stroke()

    # Hair cap
    ctx.new_sub_path()
    ctx.arc(0, -r * 0.12, r * 1.02, math.pi * 1.05, math.pi * 1.95)
    ctx.close_path()
    ctx.set_source_rgb(0.12, 0.13, 0.16)
    ctx.fill()

    # Eyes
    ex_off = r * 0.34
    ey = -r * 0.06
    for side in (-1, 1):
        ctx.new_sub_path()
        ctx.arc(side * ex_off + look_x * 6, ey, r * 0.085, 0, 2 * math.pi)
        ctx.set_source_rgb(*INK)
        ctx.fill()
        # Eyebrows
        ctx.set_line_width(6)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if expr == "tense":
            ctx.move_to(side * ex_off - 22, ey - 28 + (6 if side == -1 else -4))
            ctx.line_to(side * ex_off + 22, ey - 28 + (-4 if side == -1 else 6))
        elif expr == "tired":
            ctx.move_to(side * ex_off - 22, ey - 24)
            ctx.line_to(side * ex_off + 22, ey - 24)
        else:  # smile
            ctx.move_to(side * ex_off - 22, ey - 30)
            ctx.line_to(side * ex_off + 22, ey - 34)
        ctx.stroke()

    # Mouth
    ctx.set_line_width(6)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if expr == "tense":
        ctx.move_to(-r * 0.24, r * 0.38)
        ctx.line_to(r * 0.24, r * 0.36)
    elif expr == "tired":
        ctx.new_sub_path()
        ctx.arc(0, r * 0.56, r * 0.24, math.pi * 1.15, math.pi * 1.85)
    else:  # warm smile
        ctx.new_sub_path()
        ctx.arc(0, r * 0.24, r * 0.30, math.pi * 0.15, math.pi * 0.85)
    ctx.stroke()
    ctx.restore()
