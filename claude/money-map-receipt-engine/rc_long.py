"""Renderer for Money Map 'The Real Receipt' Ep 1 Long (1920x1080) + Thumbnail."""
import json
import math
import os
import subprocess
import sys
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rc_common as C
import rc_audio

W, H, FPS = 1920, 1080, 30
OUT_DIR = "/tmp/receipt_out"


def draw_car_sensors(ctx, x, y, w, h, local_t):
    """Animated top-down modern car with pulsing ADAS radar & windshield camera waves."""
    C.draw_dark_card(ctx, x, y, w, h, accent_top=C.CYAN)
    C.draw_text(ctx, "INSIDE A $50,318 MODERN CAR", x + 36, y + 66, size=44, color=C.WHITE, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "Kelley Blue Book average new vehicle price", x + 36, y + 106, size=26, color=C.SLATE, bold=False)

    cx = x + w * 0.48
    cy = y + h * 0.56
    cw, ch = 390, 170

    # Pulsing radar arcs at front & rear bumpers
    for side in (-1, 1):
        bx = cx + side * (cw / 2 + 12)
        for ring in range(3):
            phase = ((local_t * 1.4 + ring * 0.33) % 1.0)
            rad = 24 + phase * 115
            alpha = (1.0 - phase) * 0.75
            ctx.set_source_rgba(C.CYAN[0], C.CYAN[1], C.CYAN[2], alpha)
            ctx.set_line_width(4.5)
            ang0, ang1 = (-0.65, 0.65) if side == 1 else (math.pi - 0.65, math.pi + 0.65)
            ctx.new_sub_path()
            ctx.arc(bx, cy, rad, ang0, ang1)
            ctx.stroke()

    # Car body
    C.rounded_rect(ctx, cx - cw / 2, cy - ch / 2, cw, ch, 44)
    ctx.set_source_rgb(0.18, 0.23, 0.32)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.CYAN)
    ctx.set_line_width(4)
    ctx.stroke()

    # Windshield & rear glass
    C.rounded_rect(ctx, cx - 95, cy - ch / 2 + 22, 190, ch - 44, 18)
    ctx.set_source_rgb(0.09, 0.14, 0.22)
    ctx.fill_preserve()
    ctx.set_source_rgb(0.35, 0.55, 0.72)
    ctx.set_line_width(2.5)
    ctx.stroke()

    # Glowing sensor dots (bumpers + windshield + side mirrors)
    pulse = 0.65 + 0.35 * math.sin(local_t * 7.0)
    pts = [
        (cx + cw / 2 - 6, cy - 42), (cx + cw / 2 - 6, cy + 42),
        (cx - cw / 2 + 6, cy - 42), (cx - cw / 2 + 6, cy + 42),
        (cx + 75, cy), (cx + 15, cy - ch / 2 - 6), (cx + 15, cy + ch / 2 + 6),
    ]
    for px, py in pts:
        ctx.set_source_rgba(C.AMBER[0], C.AMBER[1], C.AMBER[2], 0.35 * pulse)
        ctx.arc(px, py, 16, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_source_rgb(*C.AMBER)
        ctx.arc(px, py, 7, 0, 2 * math.pi)
        ctx.fill()

    # Cost comparison pills at bottom
    p = C.ease_out(min(1.0, local_t / 1.4))
    C.rounded_rect(ctx, x + 36, y + h - 120, w / 2 - 52, 84, 14)
    ctx.set_source_rgba(C.SLATE[0], C.SLATE[1], C.SLATE[2], 0.14)
    ctx.fill()
    C.draw_text(ctx, "OLD PLASTIC BUMPER", x + 56, y + h - 84, size=24, color=C.SLATE)
    C.draw_text(ctx, "~$400", x + 56, y + h - 48, size=36, color=C.WHITE, font=C.FONT_MONO)

    C.rounded_rect(ctx, x + w / 2 + 16, y + h - 120, w / 2 - 52, 84, 14)
    ctx.set_source_rgba(C.CRIMSON[0], C.CRIMSON[1], C.CRIMSON[2], 0.22)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.CRIMSON)
    ctx.set_line_width(2.5)
    ctx.stroke()
    val = int(400 + 1600 * p)
    C.draw_text(ctx, "ADAS SENSOR + CALIBRATION", x + w / 2 + 36, y + h - 84, size=24, color=C.AMBER)
    C.draw_text(ctx, f"${val:,}+", x + w / 2 + 36, y + h - 48, size=36, color=C.CRIMSON, font=C.FONT_MONO)


def draw_dollar_split_panel(ctx, x, y, w, h, local_t):
    """Animated X-ray split of every $1.00 of auto insurance premium."""
    C.draw_dark_card(ctx, x, y, w, h, accent_top=C.AMBER)
    C.draw_text(ctx, "WHERE EVERY $1.00 GOES (2025)", x + 36, y + 66, size=44, color=C.WHITE, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "NAIC / WSJ / Verisk personal auto filings", x + 36, y + 106, size=26, color=C.SLATE, bold=False)

    bars = [
        ("PAYING ACTUAL CLAIMS", 0.61, "$0.61", "$1,438 / yr", C.AMBER),
        ("OVERHEAD, ADS & ADJUSTERS", 0.31, "$0.31", "$731 / yr", C.CYAN),
        ("PURE UNDERWRITING PROFIT", 0.08, "$0.08", "$188 / yr", C.EMERALD),
    ]
    by = y + 175
    bw_max = w - 72
    for i, (lbl, frac, cents, dollars, col) in enumerate(bars):
        p = C.ease_out(C.clamp((local_t - i * 0.35) / 0.85))
        C.draw_text(ctx, lbl, x + 36, by, size=28, color=C.WHITE)
        C.draw_text(ctx, f"{cents}  ({dollars})", x + w - 36, by, size=30, color=col, font=C.FONT_MONO, align="right")
        C.rounded_rect(ctx, x + 36, by + 16, bw_max, 46, 10)
        ctx.set_source_rgba(1, 1, 1, 0.08)
        ctx.fill()
        fill_w = max(14, bw_max * frac * p)
        C.rounded_rect(ctx, x + 36, by + 16, fill_w, 46, 10)
        ctx.set_source_rgb(*col)
        ctx.fill()
        by += 145

    C.draw_text(ctx, "91.8% combined ratio = $91.80 out per $100 collected", x + 36, y + h - 42, size=26, color=C.SLATE)


def draw_injury_panel(ctx, x, y, w, h, local_t):
    """Animated injury claim surge ($17,014 -> $28,045 -> $46,726 NY) + $188B tort callout."""
    C.draw_dark_card(ctx, x, y, w, h, accent_top=C.CRIMSON)
    C.draw_text(ctx, "HOSPITAL & LAWSUIT INFLATION", x + 36, y + 66, size=44, color=C.WHITE, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "IRC / Triple-I auto liability claim data", x + 36, y + 106, size=26, color=C.SLATE, bold=False)

    items = [
        ("2015 US AVG INJURY CLAIM", 17014, C.SLATE),
        ("2025 US AVG INJURY CLAIM", 28045, C.AMBER),
        ("NEW YORK AVG INJURY CLAIM", 46726, C.CRIMSON),
    ]
    by = y + 170
    bw_max = w - 72
    for i, (lbl, val, col) in enumerate(items):
        p = C.ease_out(C.clamp((local_t - i * 0.35) / 0.9))
        C.draw_text(ctx, lbl, x + 36, by, size=26, color=C.WHITE)
        C.draw_text(ctx, f"${int(val * p):,}", x + w - 36, by, size=34, color=col, font=C.FONT_MONO, align="right")
        C.rounded_rect(ctx, x + 36, by + 16, bw_max, 40, 9)
        ctx.set_source_rgba(1, 1, 1, 0.08)
        ctx.fill()
        C.rounded_rect(ctx, x + 36, by + 16, max(12, bw_max * (val / 50000.0) * p), 40, 9)
        ctx.set_source_rgb(*col)
        ctx.fill()
        by += 118

    # Tort banner
    C.rounded_rect(ctx, x + 36, y + h - 135, w - 72, 96, 14)
    ctx.set_source_rgba(C.CRIMSON[0], C.CRIMSON[1], C.CRIMSON[2], 0.18)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.CRIMSON)
    ctx.set_line_width(2.5)
    ctx.stroke()
    C.draw_text(ctx, "$188.1 BILLION", x + 60, y + h - 82, size=46, color=C.CRIMSON, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "US personal auto tort costs (growing 4x faster than inflation)", x + 60, y + h - 52, size=24, color=C.WHITE)


def draw_uninsured_grid(ctx, x, y, w, h, local_t):
    """10x6 car grid lighting up 15.4% (9 of 60 cars) in crimson."""
    C.draw_dark_card(ctx, x, y, w, h, accent_top=C.CRIMSON)
    C.draw_text(ctx, "15.4% OF US DRIVERS ARE UNINSURED", x + 36, y + 66, size=44, color=C.WHITE, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "Nearly 1 in 6 cars on the highway (IRC / Triple-I)", x + 36, y + 106, size=26, color=C.SLATE, bold=False)

    cols, rows_n = 10, 6
    gw = w - 96
    gh = h - 240
    cw = gw / cols
    ch = gh / rows_n
    lit = int(min(9, local_t * 7.5))
    idx = 0
    for r in range(rows_n):
        for c in range(cols):
            cx = x + 48 + c * cw + 8
            cy = y + 148 + r * ch + 10
            is_unins = idx < 9
            active = idx < lit
            col = C.CRIMSON if (is_unins and active) else (0.24, 0.30, 0.40)
            C.rounded_rect(ctx, cx, cy, cw - 16, ch - 20, 10)
            ctx.set_source_rgb(*col)
            ctx.fill()
            if is_unins and active:
                C.draw_text(ctx, "!", cx + (cw - 16) / 2, cy + (ch - 20) * 0.72, size=28, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
            idx += 1

    C.draw_text(ctx, "Uninsured crash costs get folded straight into insured drivers' premiums", x + 36, y + h - 42, size=25, color=C.AMBER)


def draw_credit_panel(ctx, x, y, w, h, local_t):
    """Side-by-side clean driver comparison: Good Credit $2,357 vs Poor Credit $3,944 (+$1,587)."""
    C.draw_dark_card(ctx, x, y, w, h, accent_top=C.CRIMSON)
    C.draw_text(ctx, "CLEAN RECORD: THE CREDIT SCORE PENALTY", x + 36, y + 66, size=42, color=C.WHITE, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "Identical driver, zero crashes (NerdWallet Nov 2026)", x + 36, y + 106, size=26, color=C.SLATE, bold=False)

    p = C.ease_out(min(1.0, local_t / 1.1))
    # Two vertical columns
    base_y = y + h - 130
    max_bh = 290
    col1_x = x + 150
    col2_x = x + w - 350

    h1 = max_bh * (2357 / 4200.0) * p
    h2 = max_bh * (3944 / 4200.0) * p

    C.rounded_rect(ctx, col1_x, base_y - h1, 200, h1, 14)
    ctx.set_source_rgb(*C.EMERALD)
    ctx.fill()
    C.draw_text(ctx, f"${int(2357 * p):,}", col1_x + 100, base_y - h1 - 18, size=44, color=C.EMERALD, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "GOOD CREDIT", col1_x + 100, base_y + 38, size=28, color=C.WHITE, align="center")
    C.draw_text(ctx, "0 accidents", col1_x + 100, base_y + 72, size=24, color=C.SLATE, align="center")

    C.rounded_rect(ctx, col2_x, base_y - h2, 200, h2, 14)
    ctx.set_source_rgb(*C.CRIMSON)
    ctx.fill()
    C.draw_text(ctx, f"${int(3944 * p):,}", col2_x + 100, base_y - h2 - 18, size=44, color=C.CRIMSON, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "POOR CREDIT", col2_x + 100, base_y + 38, size=28, color=C.WHITE, align="center")
    C.draw_text(ctx, "0 accidents", col2_x + 100, base_y + 72, size=24, color=C.SLATE, align="center")

    # Gap badge in center
    if local_t > 0.6:
        C.draw_stamp(ctx, "+$1,587 / YR", x + w / 2, base_y - 170, color=C.AMBER, angle=-0.08, scale=0.95)


def draw_float_panel(ctx, x, y, w, h, local_t):
    """Animated Cash Float machine: Premiums In -> Invested Float -> $45.7B Underwriting + $148B Net Income."""
    C.draw_dark_card(ctx, x, y, w, h, accent_top=C.EMERALD)
    C.draw_text(ctx, "THE $148 BILLION FLOAT MACHINE", x + 36, y + 66, size=44, color=C.WHITE, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "2025 US Property & Casualty results (Verisk / APCIA)", x + 36, y + 106, size=26, color=C.SLATE, bold=False)

    # 3 connected flow nodes with moving gold coins along connector lines
    ny = y + 250
    nodes = [
        (x + 150, "YOU PAY", "UPFRONT", C.AMBER),
        (x + w / 2, "THE FLOAT", "BONDS & STOCKS", C.CYAN),
        (x + w - 150, "$148B", "NET INCOME", C.EMERALD),
    ]
    ctx.set_source_rgba(1, 1, 1, 0.25)
    ctx.set_line_width(6)
    ctx.move_to(nodes[0][0] + 100, ny)
    ctx.line_to(nodes[2][0] - 100, ny)
    ctx.stroke()

    # Moving dollar dots
    for k in range(5):
        prog = (local_t * 0.55 + k * 0.2) % 1.0
        dx = (nodes[0][0] + 100) + prog * ((nodes[2][0] - 100) - (nodes[0][0] + 100))
        ctx.set_source_rgb(*C.AMBER)
        ctx.arc(dx, ny, 10, 0, 2 * math.pi)
        ctx.fill()

    for nx, t1, t2, col in nodes:
        C.rounded_rect(ctx, nx - 115, ny - 70, 230, 140, 18)
        ctx.set_source_rgb(0.08, 0.11, 0.16)
        ctx.fill_preserve()
        ctx.set_source_rgb(*col)
        ctx.set_line_width(4)
        ctx.stroke()
        C.draw_text(ctx, t1, nx, ny - 6, size=36, color=col, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, t2, nx, ny + 36, size=22, color=C.WHITE, align="center")

    # Bottom stat boxes
    C.rounded_rect(ctx, x + 36, y + h - 155, w / 2 - 52, 110, 14)
    ctx.set_source_rgba(C.EMERALD[0], C.EMERALD[1], C.EMERALD[2], 0.15)
    ctx.fill()
    C.draw_text(ctx, "$45.7 BILLION", x + 60, y + h - 98, size=40, color=C.EMERALD, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "2025 personal lines underwriting profit", x + 60, y + h - 62, size=24, color=C.WHITE)

    C.rounded_rect(ctx, x + w / 2 + 16, y + h - 155, w / 2 - 52, 110, 14)
    ctx.set_source_rgba(C.AMBER[0], C.AMBER[1], C.AMBER[2], 0.15)
    ctx.fill()
    C.draw_text(ctx, "91.8% COMBINED", x + w / 2 + 40, y + h - 98, size=40, color=C.AMBER, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "Best auto underwriting year in 10+ years", x + w / 2 + 40, y + h - 62, size=24, color=C.WHITE)


def draw_spread_panel(ctx, x, y, w, h, local_t):
    """Same driver, same car: $2,000+ spread across major carriers."""
    C.draw_dark_card(ctx, x, y, w, h, accent_top=C.AMBER)
    C.draw_text(ctx, "SAME DRIVER. SAME CAR. $2,000+ GAP.", x + 36, y + 66, size=42, color=C.WHITE, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "Quote spread across major US carriers (Nov 2026)", x + 36, y + 106, size=26, color=C.SLATE, bold=False)

    # Animated sliding indicator bar
    bx, by, bw, bh = x + 60, y + 260, w - 120, 44
    pat = cairo.LinearGradient(bx, 0, bx + bw, 0)
    pat.add_color_stop_rgb(0, *C.EMERALD)
    pat.add_color_stop_rgb(0.5, *C.AMBER)
    pat.add_color_stop_rgb(1, *C.CRIMSON)
    C.rounded_rect(ctx, bx, by, bw, bh, 22)
    ctx.set_source(pat)
    ctx.fill()

    pos = 0.5 + 0.42 * math.sin(local_t * 2.1)
    mx = bx + pos * bw
    ctx.set_source_rgb(*C.WHITE)
    ctx.arc(mx, by + bh / 2, 26, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgb(*C.INK)
    ctx.arc(mx, by + bh / 2, 12, 0, 2 * math.pi)
    ctx.fill()

    C.draw_text(ctx, "LOWEST CARRIER", bx, by - 22, size=26, color=C.EMERALD)
    C.draw_text(ctx, "HIGHEST CARRIER", bx + bw, by - 22, size=26, color=C.CRIMSON, align="right")
    C.draw_text(ctx, "OVER $2,000 / YEAR DIFFERENCE", x + w / 2, by + 125, size=50, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "Loyal renewals rarely drop automatically when claim costs cool.", x + w / 2, by + 175, size=28, color=C.WHITE, align="center")


def render_long_frame(ctx, t, timings, total_dur):
    C.draw_bg(ctx, W, H, t)
    C.draw_route_m_badge(ctx, 56, 36, scale=1.0)

    # Find active line
    active = timings[-1]
    for item in timings:
        if t < item["end"] + item["gap"]:
            active = item
            break
    sid = active["scene"]
    lt = max(0.0, t - active["start"])

    # Top progress bar
    prog = C.clamp(t / max(1.0, total_dur))
    ctx.set_source_rgba(1, 1, 1, 0.10)
    ctx.rectangle(56, 108, W - 112, 6)
    ctx.fill()
    ctx.set_source_rgb(*C.AMBER)
    ctx.rectangle(56, 108, (W - 112) * prog, 6)
    ctx.fill()

    # End card (outro_tease)
    if sid == "outro_tease" and lt > 1.2:
        C.draw_dark_card(ctx, 240, 190, W - 480, 620, border_col=C.AMBER, accent_top=C.AMBER)
        C.draw_text(ctx, "NEXT RECEIPT ON THE COUNTER", W / 2, 290, size=36, color=C.AMBER, align="center")
        C.draw_text(ctx, "$120 HOTEL -> $189 AT CHECKOUT", W / 2, 415, size=82, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "Resort fees, credit card holds, and hidden junk fees.", W / 2, 485, size=34, color=C.SLATE, align="center")
        C.rounded_rect(ctx, W / 2 - 260, 560, 520, 96, 48)
        ctx.set_source_rgb(*C.CRIMSON)
        ctx.fill()
        C.draw_text(ctx, "SUBSCRIBE  •  FOLLOW THE MONEY", W / 2, 622, size=34, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_caption_bar(ctx, active["caption"], W, H - 95, max_w=1540, font_size=44)
        return

    # Persistent left receipt (prints & updates across acts!)
    rows = [
        ("BASE CLAIMS (61c)", "$1,438", C.AMBER if sid in ("dollar_split", "dollar_to_bill", "sensor_car", "sensor_price", "sensor_repair") else None),
        ("INJURY & LEGAL", "$28,045*", C.CRIMSON if sid in ("injury_bar", "tort_bill", "injury_takeaway") else None),
        ("UNINSURED RISK", "15.4%", C.CRIMSON if sid in ("uninsured_grid", "uninsured_who") else None),
        ("CREDIT PENALTY", "+$1,587", C.CRIMSON if sid in ("credit_shock", "credit_math", "credit_gap") else None),
        ("OVERHEAD (31c)", "$731", C.CYAN if sid in ("dollar_split_rest", "dollar_to_bill") else None),
        ("PROFIT (8c+FLOAT)", "$188+", C.EMERALD if sid in ("profit_turn", "combined_ratio", "float_vault", "float_total") else None),
    ]
    hl = None
    if sid in ("dollar_split", "sensor_car", "sensor_price", "sensor_repair"):
        hl = 0
    elif sid in ("injury_bar", "tort_bill", "injury_takeaway"):
        hl = 1
    elif sid in ("uninsured_grid", "uninsured_who"):
        hl = 2
    elif sid in ("credit_shock", "credit_math", "credit_gap"):
        hl = 3
    elif sid == "dollar_split_rest":
        hl = 4
    elif sid in ("profit_turn", "combined_ratio", "float_vault", "float_total"):
        hl = 5

    p_prog = C.ease_out(min(1.0, (t + 0.35) / 2.0))
    C.draw_receipt(
        ctx, 56, 145, 560, 740,
        "AUTO POLICY AUDIT", "US FULL COVERAGE • 2026",
        rows, total_label="ANNUAL TOTAL", total_val="$2,357",
        highlight_idx=hl, t=lt, font_scale=1.0, print_progress=p_prog,
    )

    # Right dynamic panel (650 to 1864 -> w=1214, h=740)
    rx, ry, rw, rh = 656, 145, 1208, 740
    if sid in ("cold_receipt", "cold_twist", "cold_promise"):
        C.draw_dark_card(ctx, rx, ry, rw, rh, accent_top=C.CRIMSON)
        C.draw_text(ctx, "SAME CAR. ZERO ACCIDENTS.", rx + 48, ry + 115, size=48, color=C.AMBER, font=C.FONT_HEAD, bold=False)
        C.draw_text(ctx, "+$576 / YEAR", rx + 48, ry + 285, size=148, color=C.CRIMSON, font=C.FONT_HEAD, bold=False)
        C.draw_text(ctx, "+32% jump since Jan 2023 (NerdWallet) • +50% since 2020 (BLS)", rx + 48, ry + 360, size=32, color=C.WHITE)
        if sid in ("cold_twist", "cold_promise"):
            C.rounded_rect(ctx, rx + 48, ry + 430, rw - 96, 195, 18)
            ctx.set_source_rgba(C.EMERALD[0], C.EMERALD[1], C.EMERALD[2], 0.16)
            ctx.fill_preserve()
            ctx.set_source_rgb(*C.EMERALD)
            ctx.set_line_width(3)
            ctx.stroke()
            C.draw_text(ctx, "$45.7 BILLION", rx + 82, ry + 520, size=76, color=C.EMERALD, font=C.FONT_HEAD, bold=False)
            C.draw_text(ctx, "2025 US personal lines underwriting profit — best in 10+ years", rx + 82, ry + 578, size=30, color=C.WHITE)
        if sid == "cold_promise":
            C.draw_stamp(ctx, "AUDITING NOW", rx + rw - 250, ry + 210, color=C.AMBER, angle=-0.15, scale=1.1)
    elif sid in ("dollar_split", "dollar_split_rest", "dollar_to_bill"):
        draw_dollar_split_panel(ctx, rx, ry, rw, rh, lt)
    elif sid in ("sensor_car", "sensor_price", "sensor_repair"):
        draw_car_sensors(ctx, rx, ry, rw, rh, lt)
    elif sid in ("injury_bar", "tort_bill", "injury_takeaway"):
        draw_injury_panel(ctx, rx, ry, rw, rh, lt)
    elif sid in ("uninsured_grid", "uninsured_who"):
        draw_uninsured_grid(ctx, rx, ry, rw, rh, lt)
    elif sid in ("credit_shock", "credit_math", "credit_gap"):
        draw_credit_panel(ctx, rx, ry, rw, rh, lt)
    elif sid in ("profit_turn", "combined_ratio", "float_vault", "float_total"):
        draw_float_panel(ctx, rx, ry, rw, rh, lt)
    else:
        draw_spread_panel(ctx, rx, ry, rw, rh, lt)

    # Bottom caption pill (phone-readable)
    C.draw_caption_bar(ctx, active["caption"], W, H - 72, max_w=1600, font_size=42)


def render_thumbnail(out_png):
    """High-contrast cliffhanger thumbnail (1280x720) with ZERO answer on it."""
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, TH)
    ctx = cairo.Context(surf)
    C.draw_bg(ctx, TW, TH, 1.2)

    # Left bold cliffhanger typography (upper-left negative space)
    C.draw_text(ctx, "ZERO ACCIDENTS.", 64, 175, size=92, color=C.WHITE, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "+$576 HIGHER?", 64, 295, size=108, color=C.AMBER, font=C.FONT_HEAD, bold=False)

    # Red mystery pill
    C.rounded_rect(ctx, 64, 355, 480, 92, 16)
    ctx.set_source_rgb(*C.CRIMSON)
    ctx.fill()
    C.draw_text(ctx, "WHERE DOES IT GO?", 304, 419, size=52, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    C.draw_route_m_badge(ctx, 64, 610, scale=1.15)

    # Right tilted thermal receipt prop with bold blurred/questioned lines
    ctx.save()
    ctx.translate(995, 385)
    ctx.rotate(0.08)
    C.draw_receipt(
        ctx, -230, -310, 460, 610,
        "AUTO RENEWAL", "CLEAN RECORD • 0 CLAIMS",
        [
            ("SAME CAR", "$1,784", None),
            ("RATE HIKE", "+$576", C.CRIMSON),
            ("HIDDEN LINE", "????", C.AMBER),
        ],
        total_label="NEW BILL", total_val="$2,357",
        highlight_idx=2, t=1.0, font_scale=0.95,
    )
    C.draw_stamp(ctx, "AUDITED", 40, 120, color=C.CRIMSON, angle=-0.22, scale=1.25)
    ctx.restore()

    surf.write_to_png(out_png)
    print("saved thumbnail:", out_png, flush=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    meta = json.load(open(os.path.join(HERE, "vo_long", "voice.json")))
    timings = meta["timings"]
    total_dur = meta["total_dur"]
    n_frames = int(math.ceil(total_dur * FPS))

    if len(sys.argv) >= 4 and sys.argv[1] == "part":
        f0, f1, out_p = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        ff = subprocess.Popen([
            "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-pix_fmt", "yuv420p",
            out_p,
        ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        for fi in range(f0, min(f1, n_frames)):
            render_long_frame(ctx, fi / FPS, timings, total_dur)
            ff.stdin.write(surf.get_data())
            if (fi - f0) % 600 == 0:
                print(f"part [{f0}:{f1}] frame {fi}/{min(f1, n_frames)}", flush=True)
        ff.stdin.close()
        ff.wait()
        if ff.returncode != 0:
            raise SystemExit(f"ffmpeg part failed: {out_p}")
        print("part done:", out_p, flush=True)
        return

    thumb_p = os.path.join(OUT_DIR, "MoneyMap_youtube_car-insurance-receipt_thumb.png")
    render_thumbnail(thumb_p)

    # Mix audio
    stamp_times = [item["start"] + 0.3 for item in timings if item["scene"] in ("cold_promise", "credit_gap", "float_total")]
    mix_wav = os.path.join(OUT_DIR, "long_mix.wav")
    rc_audio.mix_audio(timings, total_dur, mix_wav, style="dark_pulse", stamp_times=stamp_times)

    mid = n_frames // 2
    p0 = os.path.join(OUT_DIR, "long_p0.mp4")
    p1 = os.path.join(OUT_DIR, "long_p1.mp4")
    proc0 = subprocess.Popen([sys.executable, __file__, "part", "0", str(mid), p0])
    proc1 = subprocess.Popen([sys.executable, __file__, "part", str(mid), str(n_frames), p1])
    proc0.wait()
    proc1.wait()
    if proc0.returncode != 0 or proc1.returncode != 0:
        raise SystemExit("parallel long render failed")

    lst = os.path.join(OUT_DIR, "long_parts.txt")
    with open(lst, "w") as f:
        f.write(f"file '{p0}'\nfile '{p1}'\n")
    silent_mp4 = os.path.join(OUT_DIR, "long_silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent_mp4], check=True, stderr=subprocess.DEVNULL)

    final_mp4 = os.path.join(OUT_DIR, "MoneyMap_youtube_car-insurance-receipt.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", mix_wav,
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.79:level=false",
        "-shortest", "-movflags", "+faststart", final_mp4,
    ], check=True, stderr=subprocess.DEVNULL)
    print("rendered long:", final_mp4, flush=True)


if __name__ == "__main__":
    main()
