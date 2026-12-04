"""Shared Emerald Velvet & Brass Hotel Folio visual primitives for Money Map Ep 2."""
import math
import cairo

EMERALD_DARK = (0.04, 0.11, 0.09)
EMERALD_MID = (0.07, 0.19, 0.16)
BRASS = (0.85, 0.69, 0.24)
BRASS_LIGHT = (0.96, 0.84, 0.45)
IVORY = (0.98, 0.96, 0.92)
INK = (0.08, 0.11, 0.10)
CRIMSON = (0.91, 0.24, 0.25)
SKY = (0.24, 0.74, 0.96)
MINT = (0.10, 0.78, 0.54)
WHITE = (1.0, 1.0, 1.0)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def e(t, a, b):
    x = clamp((t - a) / max(1e-6, b - a))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


def txt(c, s, x, y, size, col, f="Inter", align="c", a=1.0, bold=True, stroke=None, sw=8):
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


_BG_CACHE = {}


def draw_emerald_bg(c, w, h, t):
    key = (w, h)
    base = _BG_CACHE.get(key)
    if base is None:
        base = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        bc = cairo.Context(base)
        g = cairo.LinearGradient(0, 0, w, h)
        g.add_color_stop_rgb(0, *EMERALD_DARK)
        g.add_color_stop_rgb(0.5, *EMERALD_MID)
        g.add_color_stop_rgb(1, *EMERALD_DARK)
        bc.set_source(g)
        bc.rectangle(0, 0, w, h)
        bc.fill()
        rg = cairo.RadialGradient(w * 0.5, h * 0.35, 30, w * 0.5, h * 0.35, max(w, h) * 0.6)
        rg.add_color_stop_rgba(0.0, *BRASS, 0.16)
        rg.add_color_stop_rgba(1.0, *BRASS, 0.0)
        bc.set_source(rg)
        bc.rectangle(0, 0, w, h)
        bc.fill()
        _BG_CACHE[key] = base

    c.set_source_surface(base, 0, 0)
    c.paint()

    # Subtle animated brass diamond lobby lattice (lightweight step)
    c.set_source_rgba(*BRASS, 0.06)
    c.set_line_width(2)
    step = 220
    drift = (t * 22) % step
    for x in range(-step, w + step * 2, step):
        c.move_to(x + drift, 0)
        c.line_to(x + drift - h * 0.45, h)
        c.move_to(x - drift, 0)
        c.line_to(x - drift + h * 0.45, h)
    c.stroke()


def draw_folio_card(c, x, y, w, h, rows, total_str="$189.00", highlight_idx=-1, stamp=None):
    # Shadow
    rrect(c, x + 10, y + 14, w, h, 22)
    c.set_source_rgba(0, 0, 0, 0.45)
    c.fill()
    # Ivory ledger body
    rrect(c, x, y, w, h, 22)
    c.set_source_rgb(*IVORY)
    c.fill()
    rrect(c, x, y, w, h, 22)
    c.set_source_rgb(*BRASS)
    c.set_line_width(6)
    c.stroke()
    # Brass hotel header strip
    rrect(c, x, y, w, 92, 22)
    c.set_source_rgb(*EMERALD_DARK)
    c.fill()
    txt(c, "THE GRAND FOLIO  ·  CHECKOUT", x + w / 2, y + 60, 36 if w < 620 else 42, BRASS_LIGHT, "Anton", "c")

    # Line items
    ry = y + 148
    row_h = 74 if w < 620 else 80
    for idx, (label, val, col) in enumerate(rows):
        if idx == highlight_idx:
            rrect(c, x + 22, ry - 48, w - 44, 62, 12)
            c.set_source_rgba(*BRASS, 0.28)
            c.fill()
        fsize = 34 if w < 620 else 40
        txt(c, label, x + 36, ry, fsize, INK, "DejaVu Sans Mono", "l")
        txt(c, val, x + w - 36, ry, fsize + 4, col, "Anton", "r")
        ry += row_h

    # Divider + Total
    c.set_source_rgba(*INK, 0.25)
    c.set_line_width(3)
    c.move_to(x + 32, y + h - 115)
    c.line_to(x + w - 32, y + h - 115)
    c.stroke()
    txt(c, "TOTAL DUE", x + 36, y + h - 42, 40 if w < 620 else 46, INK, "Anton", "l")
    txt(c, total_str, x + w - 36, y + h - 38, 56 if w < 620 else 66, CRIMSON, "Anton", "r")

    if stamp:
        c.save()
        c.translate(x + w * 0.62, y + h * 0.56)
        c.rotate(-0.22)
        rrect(c, -170, -48, 340, 96, 16)
        c.set_source_rgba(*CRIMSON, 0.14)
        c.fill()
        rrect(c, -170, -48, 340, 96, 16)
        c.set_source_rgb(*CRIMSON)
        c.set_line_width(7)
        c.stroke()
        txt(c, stamp, 0, 20, 48, CRIMSON, "Anton", "c")
        c.restore()


def draw_mm_badge(c, x, y, scale=1.0):
    # Money Map gold route M badge
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    rrect(c, -52, -52, 104, 104, 24)
    c.set_source_rgb(*EMERALD_DARK)
    c.fill()
    rrect(c, -52, -52, 104, 104, 24)
    c.set_source_rgb(*BRASS)
    c.set_line_width(6)
    c.stroke()
    txt(c, "M", 0, 26, 70, BRASS_LIGHT, "Anton", "c")
    c.restore()
