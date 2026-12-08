"""TikTok v2 #3: Split It Evenly? (16.5s, Who Is Wrong Here? Dilemma).
Look: Deep Burgundy Bistro + Warm Gold glow, 3D spinning dinner receipt slab + frosted split cards.
Voice: am_echo + bm_daniel 0.46 (Chatterbox Turbo hook).
Cover: Low-angle 3D receipt rising from bottom, text top-left ('$210 BILL. SPLIT?').
"""
import math
import cairo
import numpy as np
import soundfile as sf
from v2_common import *

DUR = 16.5
BURG, BURG2 = (0.20, 0.04, 0.08), (0.09, 0.02, 0.05)
GOLD, CREAM, INK = (1.0, 0.82, 0.28), (0.98, 0.95, 0.89), (0.12, 0.04, 0.06)
RED, TEAL = (0.96, 0.24, 0.30), (0.16, 0.78, 0.74)
HOOK_VO = "He ordered a sixty-five dollar steak, then said let's split it evenly."
REF_VO = "You go out to dinner with three friends, keep your order simple with pasta and water, and then the bill lands right in the middle of the table."

CAM = fx.Camera3D(cx=540, cy=730, fov_px=950, dist=5.4)
RECEIPT_3D = fx.make_box(1.5, 2.1, 0.08, color=CREAM)


def bg(c, t):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, *BURG)
    g.add_color_stop_rgb(1, *BURG2)
    c.set_source(g)
    c.rectangle(0, 0, VW, VH)
    c.fill()
    ox = 540 + 160 * math.cos(t * 1.3)
    oy = 780 + 120 * math.sin(t * 1.0)
    fx.draw_glow(
        c,
        lambda cc: (cc.arc(ox, oy, 200, 0, 2 * math.pi), cc.set_source_rgb(*GOLD), cc.fill()),
        bbox=(ox - 210, oy - 210, 420, 420),
        radius=58,
        intensity=0.28,
        additive=True,
    )


def draw_frame(c, surf, t):
    bg(c, t)

    # Header pill inside safe band
    rrect(c, 190, 315, 700, 76, 38)
    c.set_source_rgba(0.06, 0.01, 0.03, 0.9)
    c.fill()
    rrect(c, 190, 315, 700, 76, 38)
    c.set_source_rgb(*GOLD)
    c.set_line_width(4)
    c.stroke()
    txt(c, "WHO IS WRONG HERE?", VW / 2, 370, 48, GOLD, "Anton", "c")

    if t < 2.1:
        # 3D receipt spinning + slamming down
        m = RECEIPT_3D.transformed(rx=0.18, ry=0.35 + t * 1.1, rz=-0.06)
        fx.render_meshes(c, [m], CAM, outline=(0.1, 0.04, 0.05, 0.35), outline_w=2.0)
        txt(c, "$210", VW / 2, 760, 160, RED, "Anton", "c", stroke=CREAM, sw=16)
        fx.draw_wrapped_text(
            c, "ONE STEAK. SPLIT 4 WAYS?", 540, 1020, 880, 92, WHITE,
            font="Anton", align="c", valign="top", stroke=BURG2, sw=14, max_lines=2,
        )
        flash(c, t, 0.0, GOLD, 0.16, 0.45)

    elif t < 8.0:
        # Pattern interrupt at 2.8s: two frosted glass cards slam in from left & right!
        k = back(e(t, 2.1, 2.55))
        lx = lerp(-480, 95, k)
        rx = lerp(1100, 555, k)
        fx.draw_glass_card(
            c, surf, lx, 440, 430, 380, r=30, blur_radius=16,
            tint=(0.16, 0.78, 0.74, 0.25), border=(*TEAL, 0.9), border_w=4, shadow=True,
        )
        txt(c, "YOU", lx + 215, 515, 58, TEAL, "Anton", "c")
        fx.draw_wrapped_text(c, "Pasta $18\nWater $0", lx + 215, 560, 370, 50, WHITE, font="Inter", align="c")
        txt(c, "$18", lx + 215, 780, 88, WHITE, "Anton", "c")

        fx.draw_glass_card(
            c, surf, rx, 440, 430, 380, r=30, blur_radius=16,
            tint=(0.96, 0.24, 0.30, 0.25), border=(*RED, 0.9), border_w=4, shadow=True,
        )
        txt(c, "FRIEND", rx + 215, 515, 58, GOLD, "Anton", "c")
        fx.draw_wrapped_text(c, "Steak $65\n3 Drinks $48", rx + 215, 560, 370, 50, WHITE, font="Inter", align="c")
        txt(c, "$113", rx + 215, 780, 88, GOLD, "Anton", "c")

        if t >= 4.2:
            k2 = back(e(t, 4.2, 4.55))
            c.save()
            c.translate(0, lerp(140, 0, k2))
            draw_chat_bubble(
                c, surf, 980, 875, 875,
                '"Let\'s just split it evenly! $52.50 each, so easy."',
                "FRIEND", True, CREAM, INK, RED, glass=False,
            )
            c.restore()
        flash(c, t, 4.2, GOLD, 0.14, 0.30)

    elif t < 11.2:
        # 8.4s Twist after 0.4s silence drop: live counter jumps $18 -> $52.50!
        k = e(t, 8.4, 9.5)
        val = lerp(18.0, 52.50, k)
        fx.draw_glass_card(
            c, surf, 110, 460, 860, 480, r=34, blur_radius=18,
            tint=(0.08, 0.02, 0.04, 0.55), border=(*RED, 0.95), border_w=5, shadow=True,
        )
        txt(c, "YOUR REAL BILL: $18", VW / 2, 555, 56, TEAL, "Anton", "c")
        txt(c, f"${val:.2f}", VW / 2, 745, 175, GOLD, "Anton", "c", stroke=BURG2, sw=16)
        txt(c, "+$34.50 FOR THEIR STEAK", VW / 2, 870, 56, RED, "Anton", "c")
        if t >= 9.6:
            txt(c, "2 FRIENDS ALREADY PAID...", VW / 2, 1055, 58, WHITE, "Anton", "c")
        flash(c, t, 8.4, WHITE, 0.18, 0.50)

    elif t < 15.0:
        # Debate A vs B split screen
        k = back(e(t, 11.2, 11.55))
        c.save()
        c.translate(0, lerp(100, 0, k))
        fx.draw_glass_card(
            c, surf, 100, 435, 880, 290, r=30, blur_radius=16,
            tint=(0.16, 0.78, 0.74, 0.28), border=(*TEAL, 0.95), border_w=5, shadow=True,
        )
        txt(c, "A", 165, 595, 118, TEAL, "Anton", "c")
        fx.draw_wrapped_text(
            c, "PAY $52.50 TO KEEP THE PEACE", 240, 580, 690, 62, WHITE,
            font="Anton", align="l", valign="middle", max_lines=2,
        )

        fx.draw_glass_card(
            c, surf, 100, 770, 880, 290, r=30, blur_radius=16,
            tint=(0.96, 0.24, 0.30, 0.28), border=(*GOLD, 0.95), border_w=5, shadow=True,
        )
        txt(c, "B", 165, 930, 118, GOLD, "Anton", "c")
        fx.draw_wrapped_text(
            c, "ASK FOR SEPARATE CHECKS", 240, 915, 690, 62, WHITE,
            font="Anton", align="l", valign="middle", max_lines=2,
        )
        c.restore()
        txt(c, "COMMENT A OR B", VW / 2, 1165, 64, GOLD, "Anton", "c")
        draw_tease_bar(c, "NEXT: THE FAKE FRIDAY SICK DAY", BURG2, GOLD, y=1225)
        flash(c, t, 11.2, GOLD, 0.15, 0.35)

    else:
        # 15.0 to 16.5s loop-back
        m = RECEIPT_3D.transformed(rx=0.18, ry=0.35 + t * 1.1, rz=-0.06)
        fx.render_meshes(c, [m], CAM, outline=(0.1, 0.04, 0.05, 0.35), outline_w=2.0)
        txt(c, "$210", VW / 2, 760, 160, RED, "Anton", "c", stroke=CREAM, sw=16)
        draw_tease_bar(c, "NEXT: THE FAKE FRIDAY SICK DAY", BURG2, GOLD, y=1225)


def build_audio(out_wav, dur):
    n = int(round(SR * dur))
    buf = np.zeros(n, dtype=np.float64)
    bpm = 118.0
    beat = 60.0 / bpm
    prog = [(48, [60, 63, 67]), (46, [58, 62, 65]), (44, [56, 60, 63]), (43, [55, 59, 62])]
    for b in range(int(dur / beat)):
        t = b * beat
        root, ch = prog[(b // 4) % 4]
        place(buf, tone(root, beat * 0.7, "bass", 0.9, 0.2), t)
        place(buf, tone(ch[b % 3], beat * 0.4, "pluck", 0.7, 0.14), t + beat * 0.5)

    apply_silence_drop(buf, 7.95, 8.38)

    place(buf, thud_sfx(1.1), 0.0)
    place(buf, pop_sfx(840, 0.9), 2.15)
    place(buf, pop_sfx(680, 0.9), 4.2)
    place(buf, riser_sfx(1.6, 0.8), 6.3)
    place(buf, thud_sfx(1.2), 8.4)
    place(buf, pop_sfx(1100, 1.0), 11.2)
    place(buf, thud_sfx(0.9), 15.0)

    wv, sr = gen_vo_hook("v2_splitbill", HOOK_VO, REF_VO, "am_echo", "bm_daniel", 0.46)
    mix_vo(buf, wv, sr, t=0.05)

    peak = np.max(np.abs(buf))
    if peak > 0:
        buf = buf / peak * 0.90
    sf.write(out_wav, buf, SR)


def cover(c, surf):
    """Zero-spoiler cover: low-angle 3D receipt rising from bottom, text top-left ('$210 BILL. SPLIT?')."""
    bg(c, 0.4)
    cam_low = fx.Camera3D(cx=660, cy=1030, fov_px=1050, dist=4.9)
    m = RECEIPT_3D.transformed(rx=-0.32, ry=-0.42, rz=0.14)
    fx.render_meshes(c, [m], cam_low, outline=(0.12, 0.04, 0.06, 0.45), outline_w=2.4)
    fx.draw_wrapped_text(
        c, "$210 BILL.\nSPLIT?", 100, 410, 620, 134, GOLD,
        font="Anton", align="l", valign="top", stroke=BURG2, sw=16,
    )


if __name__ == "__main__":
    render_video("split-bill-evenly", DUR, draw_frame, build_audio, cover)
