"""Renderer for Small Win Films 'The Last $40 Before Friday' (1920x1080, 3:00 Long) + Thumbnail."""
import math
import os
import subprocess
import sys
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import l40_common as C
import l40_audio

W, H, FPS = 1920, 1080, 30
TOTAL_DUR = 180.0
OUT_DIR = "/tmp/last40_out"


def draw_fuel_gauge(ctx, cx, cy, r, needle_frac, t):
    """Animated car fuel gauge with trembling needle on E and pulsing orange low-fuel icon."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.new_sub_path()
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.set_source_rgb(0.08, 0.11, 0.15)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.WHITE)
    ctx.set_line_width(7)
    ctx.stroke()

    # Arc track E to F
    ctx.new_sub_path()
    ctx.arc(0, 0, r - 28, math.pi * 0.80, math.pi * 2.20)
    ctx.set_source_rgba(1, 1, 1, 0.22)
    ctx.set_line_width(14)
    ctx.stroke()

    # Red reserve zone near E
    ctx.new_sub_path()
    ctx.arc(0, 0, r - 28, math.pi * 0.80, math.pi * 1.08)
    ctx.set_source_rgb(*C.CRIMSON)
    ctx.set_line_width(16)
    ctx.stroke()

    C.draw_text(ctx, "E", -r + 54, r * 0.44, size=48, color=C.CRIMSON, font=C.FONT_HEAD, bold=False, align="center")
    C.draw_text(ctx, "F", r - 54, r * 0.44, size=48, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    # Pulsing amber low-fuel warning pill
    pulse = 0.55 + 0.45 * math.sin(t * 9.0)
    C.rounded_rect(ctx, -84, r * 0.30, 168, 52, 10)
    ctx.set_source_rgba(C.AMBER[0], C.AMBER[1], C.AMBER[2], 0.28 + 0.62 * pulse)
    ctx.fill()
    C.draw_text(ctx, "LOW FUEL", 0, r * 0.30 + 38, size=34, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")

    # Needle with subtle tremble
    ang = math.pi * (0.84 + needle_frac * 1.32) + 0.025 * math.sin(t * 15.0)
    ctx.set_source_rgb(*C.CRIMSON)
    ctx.set_line_width(10)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(0, 0)
    ctx.line_to(math.cos(ang) * (r - 40), math.sin(ang) * (r - 40))
    ctx.stroke()
    ctx.new_sub_path()
    ctx.arc(0, 0, 18, 0, 2 * math.pi)
    ctx.set_source_rgb(*C.WHITE)
    ctx.fill()
    ctx.restore()


def draw_gas_pump(ctx, x, y, w, h, dollars, t):
    C.rounded_rect(ctx, x + 8, y + 8, w, h, 24)
    ctx.set_source_rgba(0, 0, 0, 0.4)
    ctx.fill()
    C.rounded_rect(ctx, x, y, w, h, 24)
    ctx.set_source_rgb(0.84, 0.24, 0.22)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.INK)
    ctx.set_line_width(6)
    ctx.stroke()

    # Digital display
    C.rounded_rect(ctx, x + 28, y + 36, w - 56, 150, 14)
    ctx.set_source_rgb(0.06, 0.09, 0.12)
    ctx.fill_preserve()
    ctx.set_source_rgb(*C.WHITE)
    ctx.set_line_width(3)
    ctx.stroke()
    C.draw_text(ctx, "SALE", x + 48, y + 74, size=24, color=C.AMBER, font=C.FONT_MONO)
    C.draw_text(ctx, f"${dollars:05.2f}", x + w - 48, y + 154, size=68, color=C.EMERALD, font=C.FONT_MONO, align="right")
    C.draw_text(ctx, "REGULAR UNLEADED", x + w / 2, y + 250, size=34, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")


def render_frame(ctx, t):
    # Scene timeline (180s total)
    if t < 5.0:
        # 0:00 - 0:05 COLD OPEN (1.3s 3-layer catchy hook!)
        C.draw_bg_mood(ctx, W, H, t, "night")
        draw_fuel_gauge(ctx, 480, 560, 225, 0.04, t)
        # Giant headline on frame 0
        C.draw_text(ctx, "$40.00 LEFT. 4 DAYS TO PAYDAY.", W / 2, 150, size=98, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        # Gas pump & phone shock right side
        dollars = 18.00 if t > 1.2 else 12.40 + t * 4.6
        draw_gas_pump(ctx, 830, 320, 420, 440, dollars, t)
        # Phone checking screen pulsing
        C.rounded_rect(ctx, 1340, 340, 420, 400, 28)
        ctx.set_source_rgb(*C.PAPER)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.INK)
        ctx.set_line_width(6)
        ctx.stroke()
        C.draw_text(ctx, "CHECKING BALANCE", 1550, 420, size=28, color=C.INK_SOFT, font=C.FONT_MONO, align="center")
        C.draw_text(ctx, "$22.00", 1550, 560, size=112, color=C.CRIMSON, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "4 DAYS LEFT", 1550, 645, size=44, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_story_caption(ctx, "Four days until Friday. Every dollar counts.", W, H - 82)

    elif t < 15.0:
        # 0:05 - 0:15 MONDAY 7:10 AM (pattern interrupt: day card + calendar + empty wallet)
        lt = t - 5.0
        C.draw_bg_mood(ctx, W, H, t, "day")
        C.draw_balance_ticker(ctx, W - 430, 46, "$40.00", "MONDAY • 7:10 AM")
        C.draw_text(ctx, "MONDAY MORNING", 84, 136, size=82, color=C.INK, font=C.FONT_HEAD, bold=False)

        # 5-day calendar strip (Mon-Thu dark, Friday PAYDAY gold!)
        days = ["MON", "TUE", "WED", "THU", "FRI PAYDAY"]
        for i, d in enumerate(days):
            bx = 84 + i * 355
            by = 230
            bw = 330 if i < 4 else 350
            is_fri = (i == 4)
            C.rounded_rect(ctx, bx + 6, by + 6, bw, 220, 18)
            ctx.set_source_rgba(0, 0, 0, 0.16)
            ctx.fill()
            C.rounded_rect(ctx, bx, by, bw, 220, 18)
            ctx.set_source_rgb(*(C.EMERALD if is_fri else (C.AMBER if i == 0 else C.WHITE)))
            ctx.fill_preserve()
            ctx.set_source_rgb(*C.INK)
            ctx.set_line_width(5)
            ctx.stroke()
            C.draw_text(ctx, d, bx + bw / 2, by + 115, size=56 if not is_fri else 48, color=C.WHITE if is_fri else C.INK, font=C.FONT_HEAD, bold=False, align="center")
            if i < 4 and lt > 1.2 + i * 0.4:
                C.draw_text(ctx, f"DAY {i + 1}", bx + bw / 2, by + 178, size=30, color=C.INK_SOFT, font=C.FONT_MONO, align="center")

        # Character face close-up + phone
        C.draw_character_head(ctx, 560, 710, r=145, expr="tense", look_x=math.sin(t * 2.0))
        C.rounded_rect(ctx, 860, 520, 780, 310, 22)
        ctx.set_source_rgb(*C.TEAL_DARK)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.INK)
        ctx.set_line_width(6)
        ctx.stroke()
        C.draw_text(ctx, "CHECKING ACCOUNT", 920, 595, size=32, color=C.AMBER, font=C.FONT_MONO)
        C.draw_text(ctx, "$40.00 AVAILABLE", 920, 705, size=82, color=C.WHITE, font=C.FONT_HEAD, bold=False)
        C.draw_text(ctx, "Next deposit: Friday 6:00 AM", 920, 775, size=34, color=C.PAPER)
        C.draw_story_caption(ctx, "Monday, 7:10 AM. Forty dollars until Friday.", W, H - 82)

    elif t < 35.0:
        # 0:15 - 0:35 MONDAY GAS STOP ($40.00 -> $22.00)
        lt = t - 15.0
        C.draw_bg_mood(ctx, W, H, t, "day")
        p = C.ease_out(C.clamp((lt - 2.0) / 8.0))
        spent = 18.00 * p
        bal = 40.00 - spent
        C.draw_balance_ticker(ctx, W - 430, 46, f"${bal:0.2f}", "MONDAY • GAS STOP", danger=(bal < 25))
        C.draw_text(ctx, "MONDAY: THE GAS PUMP", 84, 136, size=76, color=C.INK, font=C.FONT_HEAD, bold=False)

        draw_fuel_gauge(ctx, 430, 540, 220, 0.03 + 0.45 * p, t)
        draw_gas_pump(ctx, 760, 270, 460, 520, spent, t)
        C.draw_character_head(ctx, 1520, 560, r=155, expr="tense", look_x=-0.8)
        if lt > 10.5:
            C.draw_story_caption(ctx, "Half a tank. $22.00 left. Four days to go.", W, H - 82)
        else:
            C.draw_story_caption(ctx, "He watches the pump carefully and stops right at $18.00.", W, H - 82)

    elif t < 60.0:
        # 0:35 - 1:00 TUESDAY GROCERY AISLE ($22.00 -> $12.40)
        lt = t - 35.0
        C.draw_bg_mood(ctx, W, H, t, "day")
        checked_out = lt > 14.0
        bal = 12.40 if checked_out else 22.00
        C.draw_balance_ticker(ctx, W - 430, 46, f"${bal:0.2f}", "TUESDAY • GROCERIES", danger=True)
        C.draw_text(ctx, "TUESDAY: THE GROCERY AISLE", 84, 136, size=76, color=C.INK, font=C.FONT_HEAD, bold=False)

        # Left: Rejected chicken ($8.50) put back on shelf
        C.rounded_rect(ctx, 84, 230, 560, 580, 22)
        ctx.set_source_rgb(*C.WHITE)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.INK)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_text(ctx, "CHICKEN BREAST", 364, 340, size=54, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "$8.50", 364, 480, size=118, color=C.CRIMSON, font=C.FONT_HEAD, bold=False, align="center")
        if lt > 4.0:
            # Put back stamp
            C.rounded_rect(ctx, 154, 560, 420, 96, 14)
            ctx.set_source_rgb(*C.CRIMSON)
            ctx.fill()
            C.draw_text(ctx, "PUT BACK ON SHELF", 364, 626, size=48, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

        # Right: The $9.60 survival basket receipt
        C.rounded_rect(ctx, 710, 230, 1120, 580, 22)
        ctx.set_source_rgb(*C.PAPER_WARM)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.INK)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_text(ctx, "BASKET CHECKOUT", 760, 315, size=56, color=C.INK, font=C.FONT_HEAD, bold=False)
        items = [
            ("RICE (2 LB BAG)", "$2.60", 6.0),
            ("EGGS (1 DOZEN)", "$3.40", 8.0),
            ("BANANAS", "$1.60", 10.0),
            ("LOAF OF BREAD", "$2.00", 12.0),
        ]
        iy = 410
        for name, price, show_t in items:
            if lt >= show_t:
                C.draw_text(ctx, name, 760, iy, size=42, color=C.INK, font=C.FONT_MONO)
                C.draw_text(ctx, price, 1770, iy, size=44, color=C.INK, font=C.FONT_MONO, align="right")
            iy += 78
        if checked_out:
            ctx.set_source_rgb(*C.INK)
            ctx.set_line_width(4)
            ctx.move_to(760, 700)
            ctx.line_to(1770, 700)
            ctx.stroke()
            C.draw_text(ctx, "TOTAL PAID", 760, 770, size=54, color=C.INK, font=C.FONT_HEAD, bold=False)
            C.draw_text(ctx, "-$9.60", 1770, 770, size=64, color=C.CRIMSON, font=C.FONT_HEAD, bold=False, align="right")

        cap = "Dinner for three nights. $12.40 left." if checked_out else "He checks the balance, puts the $8.50 chicken back, and picks four basics."
        C.draw_story_caption(ctx, cap, W, H - 82)

    elif t < 85.0:
        # 1:00 - 1:25 WEDNESDAY LUNCHBOX ($12.40 holds steady!)
        lt = t - 60.0
        C.draw_bg_mood(ctx, W, H, t, "day")
        C.draw_balance_ticker(ctx, W - 430, 46, "$12.40", "WEDNESDAY • LUNCH", danger=True)
        C.draw_text(ctx, "WEDNESDAY: NOON BREAK", 84, 136, size=76, color=C.INK, font=C.FONT_HEAD, bold=False)

        # Left: Burger spot invitation ($16) crossed out
        C.rounded_rect(ctx, 84, 240, 760, 560, 22)
        ctx.set_source_rgb(*C.TEAL_DARK)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.INK)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_text(ctx, "COWORKERS: 'BURGERS?'", 464, 360, size=52, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "$16.00 COMBO", 464, 510, size=92, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        if lt > 4.5:
            C.rounded_rect(ctx, 214, 600, 500, 92, 14)
            ctx.set_source_rgb(*C.AMBER)
            ctx.fill()
            C.draw_text(ctx, "HE WAVES THEM ON", 464, 664, size=48, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")

        # Right: Sunlit concrete step + warm lunchbox with rising steam
        C.rounded_rect(ctx, 910, 240, 920, 560, 22)
        ctx.set_source_rgb(*C.PAPER_WARM)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.INK)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_character_head(ctx, 1180, 520, r=135, expr="tired", look_x=0.3)
        # Lunchbox with animated steam waves
        lx, ly = 1420, 540
        C.rounded_rect(ctx, lx, ly, 290, 150, 18)
        ctx.set_source_rgb(*C.EMERALD)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.INK)
        ctx.set_line_width(5)
        ctx.stroke()
        C.draw_text(ctx, "RICE + EGGS", lx + 145, ly + 92, size=44, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        for s in range(3):
            sx = lx + 70 + s * 75
            sy = ly - 24 - ((t * 40 + s * 25) % 75)
            ctx.set_source_rgba(0.5, 0.55, 0.6, 0.55)
            ctx.set_line_width(5)
            ctx.move_to(sx, sy + 28)
            ctx.line_to(sx + 10 * math.sin(t * 4 + s), sy)
            ctx.stroke()
        C.draw_text(ctx, "$0.00 SPENT", 1565, 360, size=56, color=C.EMERALD, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_story_caption(ctx, "Not this week. Balance holds steady at $12.40.", W, H - 82)

    elif t < 115.0:
        # 1:25 - 1:55 THURSDAY MORNING FLAT TIRE ($12.40 -> $0.40!!)
        lt = t - 85.0
        C.draw_bg_mood(ctx, W, H, t, "rain")
        C.draw_rain(ctx, W, H, t, count=65)
        patched = lt > 19.0
        bal = 0.40 if patched else 12.40
        C.draw_balance_ticker(ctx, W - 430, 46, f"${bal:0.2f}", "THURSDAY • FLAT TIRE", danger=True)
        C.draw_text(ctx, "THURSDAY MORNING: THE HISS", 84, 136, size=76, color=C.WHITE, font=C.FONT_HEAD, bold=False)

        # Flat tire with nail & hissing air particles
        tx, ty = 460, 560
        ctx.save()
        ctx.translate(tx, ty)
        ctx.scale(1.0, 0.72)  # squashed flat tire!
        ctx.new_sub_path()
        ctx.arc(0, 0, 210, 0, 2 * math.pi)
        ctx.set_source_rgb(0.11, 0.12, 0.14)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.WHITE)
        ctx.set_line_width(6)
        ctx.stroke()
        ctx.new_sub_path()
        ctx.arc(0, 0, 100, 0, 2 * math.pi)
        ctx.set_source_rgb(0.65, 0.70, 0.76)
        ctx.fill()
        ctx.restore()

        # Nail stuck in tire + animated hiss lines
        ctx.set_source_rgb(*C.CRIMSON)
        ctx.set_line_width(12)
        ctx.move_to(tx + 150, ty + 65)
        ctx.line_to(tx + 220, ty + 100)
        ctx.stroke()
        if not patched:
            for k in range(4):
                prog = (t * 2.5 + k * 0.25) % 1.0
                hx = tx + 225 + prog * 110
                hy = ty + 100 + (k - 1.5) * 28 * prog
                ctx.set_source_rgba(1, 1, 1, (1 - prog) * 0.85)
                ctx.new_sub_path()
                ctx.arc(hx, hy, 8, 0, 2 * math.pi)
                ctx.fill()

        # Close-up face + corner tire shop sign
        C.draw_character_head(ctx, 1020, 570, r=165, expr="tense", look_x=-0.9)
        C.rounded_rect(ctx, 1310, 290, 520, 480, 22)
        ctx.set_source_rgb(*C.PAPER)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.CRIMSON)
        ctx.set_line_width(7)
        ctx.stroke()
        C.draw_text(ctx, "CORNER TIRE SHOP", 1570, 385, size=48, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "FLAT PATCH", 1570, 480, size=62, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "$12.00", 1570, 625, size=128, color=C.CRIMSON, font=C.FONT_HEAD, bold=False, align="center")
        if patched:
            C.draw_text(ctx, "PAID -> $0.40 LEFT", 1570, 715, size=44, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")

        cap = "Forty cents left. One night to go." if patched else "A nail in the rear tire. A $12 flat patch."
        C.draw_story_caption(ctx, cap, W, H - 82)

    elif t < 145.0:
        # 1:55 - 2:25 THURSDAY NIGHT 11:58 PM ($0.40 on phone, quiet kitchen)
        lt = t - 115.0
        C.draw_bg_mood(ctx, W, H, t, "night")
        C.draw_rain(ctx, W, H, t, count=35)
        C.draw_balance_ticker(ctx, W - 430, 46, "$0.40", "THURSDAY • NIGHT", danger=True)

        # Warm glowing table lamp cone
        rad = cairo.RadialGradient(960, 260, 40, 960, 540, 620)
        rad.add_color_stop_rgba(0, C.AMBER[0], C.AMBER[1], C.AMBER[2], 0.32)
        rad.add_color_stop_rgba(1, 0, 0, 0, 0.0)
        ctx.set_source(rad)
        ctx.rectangle(0, 0, W, H)
        ctx.fill()

        # Kitchen table with phone showing 11:58 PM -> 11:59 PM
        mins = 58 if lt < 15.0 else 59
        C.rounded_rect(ctx, 220, 260, 680, 520, 32)
        ctx.set_source_rgb(0.06, 0.08, 0.11)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.AMBER)
        ctx.set_line_width(6)
        ctx.stroke()
        C.draw_text(ctx, f"11:{mins} PM", 560, 445, size=136, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "BALANCE: $0.40", 560, 575, size=68, color=C.CRIMSON, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "PAYDAY IN 6 HOURS", 560, 685, size=42, color=C.AMBER, font=C.FONT_MONO, align="center")

        # Keys & last plate
        C.draw_character_head(ctx, 1380, 540, r=165, expr="tired", look_x=0.0)
        C.draw_story_caption(ctx, "Last plate washed. Keys by the door. Lamp off.", W, H - 82)

    elif t < 170.0:
        # 2:25 - 2:50 FRIDAY 6:00 AM SUNRISE -> DIRECT DEPOSIT -> $3 PASTRY & $2 COFFEE!
        lt = t - 145.0
        C.draw_bg_mood(ctx, W, H, t, "sunrise")
        # Rising golden sun behind horizon
        sun_y = 660 - C.ease_out(min(1.0, lt / 6.0)) * 220
        ctx.new_sub_path()
        ctx.arc(W / 2, sun_y, 260, 0, 2 * math.pi)
        ctx.set_source_rgba(1.0, 0.92, 0.52, 0.55)
        ctx.fill()

        C.draw_balance_ticker(ctx, W - 430, 46, "PAID!", "FRIDAY • 6:00 AM", paid=True)

        # Green direct deposit notification banner
        C.rounded_rect(ctx, 110, 170, 960, 165, 24)
        ctx.set_source_rgb(*C.EMERALD)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.INK)
        ctx.set_line_width(6)
        ctx.stroke()
        C.draw_text(ctx, "DIRECT DEPOSIT RECEIVED", 590, 250, size=62, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "FRIDAY • 6:00 AM", 590, 305, size=34, color=C.PAPER_WARM, font=C.FONT_MONO, align="center")

        # Smiling face + steaming bakery coffee & warm pastry
        C.draw_character_head(ctx, 640, 610, r=165, expr="smile", look_x=0.0)

        # Coffee cup & $3 pastry card
        C.rounded_rect(ctx, 1080, 410, 680, 410, 24)
        ctx.set_source_rgb(*C.PAPER)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.INK)
        ctx.set_line_width(6)
        ctx.stroke()
        C.draw_text(ctx, "CORNER BAKERY", 1420, 495, size=54, color=C.INK, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "WARM PASTRY     $3.00", 1150, 600, size=40, color=C.INK, font=C.FONT_MONO)
        C.draw_text(ctx, "HOT COFFEE      $2.00", 1150, 675, size=40, color=C.INK, font=C.FONT_MONO)
        C.draw_text(ctx, "MADE IT.", 1420, 775, size=72, color=C.EMERALD, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_story_caption(ctx, "Made it. Small stories. Small wins.", W, H - 82)

    else:
        # 2:50 - 3:00 SERIES CLIFFHANGER END CARD
        C.draw_bg_mood(ctx, W, H, t, "night")
        C.rounded_rect(ctx, 220, 170, W - 440, 680, 28)
        ctx.set_source_rgb(*C.TEAL_DARK)
        ctx.fill_preserve()
        ctx.set_source_rgb(*C.AMBER)
        ctx.set_line_width(6)
        ctx.stroke()
        C.draw_text(ctx, "NEXT FILM THURSDAY", W / 2, 290, size=46, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "HE KEPT A $14 RECEIPT", W / 2, 430, size=94, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")
        C.draw_text(ctx, "FOR FOUR YEARS.", W / 2, 540, size=94, color=C.AMBER, font=C.FONT_HEAD, bold=False, align="center")
        C.rounded_rect(ctx, W / 2 - 310, 625, 620, 108, 54)
        ctx.set_source_rgb(*C.EMERALD)
        ctx.fill()
        C.draw_text(ctx, "SUBSCRIBE  •  SMALL WIN FILMS", W / 2, 696, size=42, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")


def render_thumbnail(out_png):
    """High-contrast cliffhanger thumbnail (1280x720) — zero resolution on image!"""
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, TH)
    ctx = cairo.Context(surf)
    C.draw_bg_mood(ctx, TW, TH, 1.5, "rain")
    C.draw_rain(ctx, TW, TH, 1.5, count=45)

    # Upper-left massive cliffhanger text
    C.draw_text(ctx, "$40 LEFT.", 64, 175, size=128, color=C.WHITE, font=C.FONT_HEAD, bold=False)
    C.draw_text(ctx, "4 DAYS TO GO.", 64, 310, size=112, color=C.AMBER, font=C.FONT_HEAD, bold=False)

    # Red low-balance pill
    C.rounded_rect(ctx, 64, 370, 440, 96, 16)
    ctx.set_source_rgb(*C.CRIMSON)
    ctx.fill()
    C.draw_text(ctx, "THEN IT HIT $0.40", 284, 438, size=50, color=C.WHITE, font=C.FONT_HEAD, bold=False, align="center")

    C.draw_text(ctx, "SMALL WIN FILMS", 64, 650, size=36, color=C.PAPER, font=C.FONT_HEAD, bold=False)

    # Right: large emotional face + fuel gauge on E
    C.draw_character_head(ctx, 940, 420, r=185, expr="tense", look_x=-0.7)
    draw_fuel_gauge(ctx, 1085, 195, 130, 0.03, 1.5)

    surf.write_to_png(out_png)
    print("saved thumbnail:", out_png, flush=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    n_frames = int(math.ceil(TOTAL_DUR * FPS))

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
            render_frame(ctx, fi / FPS)
            ff.stdin.write(surf.get_data())
            if (fi - f0) % 600 == 0:
                print(f"long part [{f0}:{f1}] frame {fi}/{min(f1, n_frames)}", flush=True)
        ff.stdin.close()
        ff.wait()
        if ff.returncode != 0:
            raise SystemExit(f"part failed: {out_p}")
        print("part done:", out_p, flush=True)
        return

    thumb_p = os.path.join(OUT_DIR, "SmallWinFilms_youtube_last-40-before-friday_thumb.png")
    render_thumbnail(thumb_p)

    mix_wav = os.path.join(OUT_DIR, "long_score.wav")
    l40_audio.synth_score(TOTAL_DUR, mix_wav, is_short=False)

    mid = n_frames // 2
    p0 = os.path.join(OUT_DIR, "l40_p0.mp4")
    p1 = os.path.join(OUT_DIR, "l40_p1.mp4")
    proc0 = subprocess.Popen([sys.executable, __file__, "part", "0", str(mid), p0])
    proc1 = subprocess.Popen([sys.executable, __file__, "part", str(mid), str(n_frames), p1])
    proc0.wait()
    proc1.wait()
    if proc0.returncode != 0 or proc1.returncode != 0:
        raise SystemExit("parallel render failed")

    lst = os.path.join(OUT_DIR, "l40_parts.txt")
    with open(lst, "w") as f:
        f.write(f"file '{p0}'\nfile '{p1}'\n")
    silent_mp4 = os.path.join(OUT_DIR, "l40_silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent_mp4], check=True, stderr=subprocess.DEVNULL)

    final_mp4 = os.path.join(OUT_DIR, "SmallWinFilms_youtube_last-40-before-friday.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-i", silent_mp4, "-i", mix_wav,
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.79:level=false",
        "-shortest", "-movflags", "+faststart", final_mp4,
    ], check=True, stderr=subprocess.DEVNULL)
    print("rendered long:", final_mp4, flush=True)


if __name__ == "__main__":
    main()
