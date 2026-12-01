import math
import cairo

# Palette: "The Real Receipt" (Bill Autopsy)
# Dark matte carbon checkout counter + warm off-white thermal paper + auditor accents
BG_DARK = (0.063, 0.075, 0.106)       # #10131B
BG_MID = (0.098, 0.118, 0.165)        # #191E2A
GRID_COL = (0.145, 0.175, 0.235)      # subtle counter grid
PAPER = (0.965, 0.953, 0.918)         # #F6F3EA thermal receipt paper
PAPER_SHADE = (0.910, 0.894, 0.851)   # receipt shadow / fold
INK = (0.090, 0.102, 0.130)           # #171A21 receipt ink
INK_MUTED = (0.36, 0.39, 0.45)        # secondary receipt ink
WHITE = (0.98, 0.985, 0.99)
SLATE = (0.68, 0.73, 0.81)
AMBER = (0.961, 0.620, 0.043)         # #F59E0B highlighter / warning
CRIMSON = (0.937, 0.267, 0.267)       # #EF4444 markup / surcharge / stamp
EMERALD = (0.063, 0.725, 0.506)       # #10B981 float / savings / verified
CYAN = (0.133, 0.827, 0.933)          # #22D3EE sensor / ADAS tech
CARD_BG = (0.118, 0.145, 0.204)       # #1E2534 dark data card
CARD_BORDER = (0.22, 0.27, 0.36)

FONT_HEAD = "Anton"
FONT_BODY = "Inter"
FONT_MONO = "DejaVu Sans Mono"


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def ease_out(t):
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out(t):
    t = clamp(t)
    return 3 * t * t - 2 * t * t * t


def ease_back(t):
    t = clamp(t)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def draw_bg(ctx, W, H, t):
    """Full-bleed dark carbon checkout counter with subtle moving overhead light & scan grid."""
    pat = cairo.LinearGradient(0, 0, W, H)
    pat.add_color_stop_rgb(0, BG_MID[0], BG_MID[1], BG_MID[2])
    pat.add_color_stop_rgb(0.55, BG_DARK[0], BG_DARK[1], BG_DARK[2])
    pat.add_color_stop_rgb(1, 0.045, 0.055, 0.082)
    ctx.set_source(pat)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    # Subtle animated spotlight breathing slowly across the counter
    cx = W * (0.48 + 0.06 * math.sin(t * 0.45))
    cy = H * (0.36 + 0.04 * math.cos(t * 0.35))
    rad = cairo.RadialGradient(cx, cy, 40, cx, cy, max(W, H) * 0.72)
    rad.add_color_stop_rgba(0, 0.22, 0.28, 0.40, 0.22)
    rad.add_color_stop_rgba(1, 0.06, 0.07, 0.10, 0.0)
    ctx.set_source(rad)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    # Subtle moving counter grid lines
    step = 72
    ox = (t * 14.0) % step
    oy = (t * 8.0) % step
    ctx.set_source_rgba(GRID_COL[0], GRID_COL[1], GRID_COL[2], 0.28)
    ctx.set_line_width(1.0)
    x = -step + ox
    while x < W + step:
        ctx.move_to(x, 0)
        ctx.line_to(x, H)
        x += step
    y = -step + oy
    while y < H + step:
        ctx.move_to(0, y)
        ctx.line_to(W, y)
        y += step
    ctx.stroke()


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
        scale = max_w / ext.width
        ctx.set_font_size(max(20, size * scale))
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


def draw_wrapped(ctx, text, x, y, max_w, size=44, line_h=54, color=WHITE, font=FONT_BODY, bold=True, align="left"):
    weight = cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if ctx.text_extents(test).width <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    for i, ln in enumerate(lines):
        draw_text(ctx, ln, x, y + i * line_h, size=size, color=color, font=font, bold=bold, align=align)
    return len(lines)


def draw_route_m_badge(ctx, x, y, scale=1.0):
    """Money Map brand badge (route-M mark + wordmark)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    rounded_rect(ctx, 0, 0, 52, 52, 12)
    ctx.set_source_rgb(*AMBER)
    ctx.fill()
    # Route M polyline
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(5.5)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(12, 38)
    ctx.line_to(12, 15)
    ctx.line_to(26, 28)
    ctx.line_to(40, 15)
    ctx.line_to(40, 38)
    ctx.stroke()
    # Nodes
    for nx, ny in [(12, 15), (26, 28), (40, 15)]:
        ctx.arc(nx, ny, 3.6, 0, 2 * math.pi)
        ctx.fill()
    draw_text(ctx, "MONEY MAP", 64, 36, size=28, color=WHITE, font=FONT_HEAD, bold=False)
    ctx.restore()


def draw_receipt(ctx, x, y, w, h, title, subtitle, rows, total_label=None, total_val=None,
                 highlight_idx=None, t=0.0, font_scale=1.0, print_progress=1.0):
    """Draw a thermal POS paper receipt with serrated edges, animated line printing, and highlighter."""
    vis_h = max(90, h * clamp(print_progress))
    tooth = 14
    nt = max(4, int(w // tooth))
    tw = w / nt

    ctx.save()
    # Drop shadow
    ctx.set_source_rgba(0, 0, 0, 0.42)
    ctx.rectangle(x + 10, y + 12, w, vis_h)
    ctx.fill()

    # Paper silhouette with serrated top & bottom
    ctx.move_to(x, y + 7)
    for i in range(nt):
        ctx.line_to(x + (i + 0.5) * tw, y)
        ctx.line_to(x + (i + 1) * tw, y + 7)
    ctx.line_to(x + w, y + vis_h - 7)
    for i in range(nt - 1, -1, -1):
        ctx.line_to(x + (i + 0.5) * tw, y + vis_h)
        ctx.line_to(x + i * tw, y + vis_h - 7)
    ctx.close_path()
    ctx.set_source_rgb(*PAPER)
    ctx.fill()

    # Clip content inside paper
    ctx.save()
    ctx.rectangle(x, y + 6, w, vis_h - 12)
    ctx.clip()

    pad = 26 * font_scale
    cy = y + 48 * font_scale
    draw_text(ctx, title, x + w / 2, cy, size=int(34 * font_scale), color=INK, font=FONT_HEAD, bold=False, align="center", max_w=w - pad * 2)
    cy += 30 * font_scale
    draw_text(ctx, subtitle, x + w / 2, cy, size=int(20 * font_scale), color=INK_MUTED, font=FONT_MONO, bold=True, align="center", max_w=w - pad * 2)

    # Dashed divider
    cy += 18 * font_scale
    ctx.set_source_rgb(*INK_MUTED)
    ctx.set_line_width(2)
    ctx.set_dash([8, 6])
    ctx.move_to(x + pad, cy)
    ctx.line_to(x + w - pad, cy)
    ctx.stroke()
    ctx.set_dash([])

    row_step = 54 * font_scale
    cy += 44 * font_scale
    for idx, row in enumerate(rows):
        # row: (label, value, accent_color_or_None)
        lbl, val = row[0], row[1]
        acc = row[2] if len(row) > 2 else None
        if highlight_idx is not None and idx == highlight_idx:
            # Animated amber/crimson highlighter sweep
            sweep = ease_out(min(1.0, (t * 2.5) % 1.0 if t < 0.4 else 1.0))
            hl_col = acc if acc else AMBER
            ctx.set_source_rgba(hl_col[0], hl_col[1], hl_col[2], 0.24)
            rounded_rect(ctx, x + pad - 8, cy - 32 * font_scale, (w - pad * 2 + 16) * sweep, 44 * font_scale, 6)
            ctx.fill()
        lbl_col = acc if acc else INK
        val_col = acc if acc else INK
        draw_text(ctx, lbl, x + pad, cy, size=int(24 * font_scale), color=lbl_col, font=FONT_MONO, bold=True, max_w=w * 0.62)
        draw_text(ctx, val, x + w - pad, cy, size=int(26 * font_scale), color=val_col, font=FONT_MONO, bold=True, align="right")
        cy += row_step

    if total_label and total_val:
        cy += 4 * font_scale
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(2.5)
        ctx.move_to(x + pad, cy - 24 * font_scale)
        ctx.line_to(x + w - pad, cy - 24 * font_scale)
        ctx.stroke()
        draw_text(ctx, total_label, x + pad, cy + 12 * font_scale, size=int(28 * font_scale), color=INK, font=FONT_HEAD, bold=False)
        draw_text(ctx, total_val, x + w - pad, cy + 12 * font_scale, size=int(32 * font_scale), color=CRIMSON, font=FONT_HEAD, bold=False, align="right")

    # Thermal print head glowing line at bottom edge when printing
    if print_progress < 0.99:
        ctx.set_source_rgba(AMBER[0], AMBER[1], AMBER[2], 0.75)
        ctx.rectangle(x, y + vis_h - 10, w, 4)
        ctx.fill()

    ctx.restore()
    ctx.restore()


def draw_stamp(ctx, text, cx, cy, color=CRIMSON, angle=-0.16, scale=1.0, alpha=1.0):
    """Angled rubber auditor ink stamp."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(angle)
    ctx.scale(scale, scale)
    ctx.select_font_face(FONT_HEAD, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(46)
    ext = ctx.text_extents(text)
    pw, ph = ext.width + 40, 66
    rounded_rect(ctx, -pw / 2, -ph / 2, pw, ph, 10)
    ctx.set_source_rgba(color[0], color[1], color[2], 0.14 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(color[0], color[1], color[2], 0.95 * alpha)
    ctx.set_line_width(5)
    ctx.stroke()
    draw_text(ctx, text, 0, 17, size=46, color=(color[0], color[1], color[2], alpha), font=FONT_HEAD, bold=False, align="center")
    ctx.restore()


def draw_dark_card(ctx, x, y, w, h, border_col=CARD_BORDER, accent_top=None):
    rounded_rect(ctx, x, y, w, h, 18)
    ctx.set_source_rgb(*CARD_BG)
    ctx.fill_preserve()
    ctx.set_source_rgb(*border_col)
    ctx.set_line_width(2.5)
    ctx.stroke()
    if accent_top:
        ctx.save()
        rounded_rect(ctx, x, y, w, h, 18)
        ctx.clip()
        ctx.set_source_rgb(*accent_top)
        ctx.rectangle(x, y, w, 8)
        ctx.fill()
        ctx.restore()


def draw_caption_bar(ctx, text, W, y, max_w=960, font_size=48):
    """High-contrast caption pill guaranteed >= 48px inside safe band."""
    if not text:
        return
    ctx.select_font_face(FONT_BODY, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(font_size)
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if ctx.text_extents(test).width <= max_w - 56 or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    lines = lines[:2]
    lh = int(font_size * 1.24)
    box_h = len(lines) * lh + 32
    max_lw = max(ctx.text_extents(ln).width for ln in lines)
    box_w = min(max_w, max_lw + 64)
    bx = (W - box_w) / 2
    by = y - box_h / 2
    rounded_rect(ctx, bx, by, box_w, box_h, 16)
    ctx.set_source_rgba(0.04, 0.05, 0.08, 0.88)
    ctx.fill_preserve()
    ctx.set_source_rgba(AMBER[0], AMBER[1], AMBER[2], 0.55)
    ctx.set_line_width(2.5)
    ctx.stroke()
    for i, ln in enumerate(lines):
        ly = by + 16 + (i + 1) * lh - int(font_size * 0.24)
        draw_text(ctx, ln, W / 2, ly, size=font_size, color=WHITE, font=FONT_BODY, bold=True, align="center")
