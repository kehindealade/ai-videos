"""TikTok v2 #4: The Friday Beach Photo (17.0s, Who Is Wrong Here? Dilemma).
Look: Deep Navy Office -> Bright Coral/Sunset split, 3D spinning office clock + frosted social story card.
Voice: af_jessica + bm_fable 0.53 (Chatterbox Turbo hook).
Cover: Diagonal desk vs beach split, text bottom-right ('3 HOURS LATER.').
"""
import math
import cairo
import numpy as np
import soundfile as sf
from v2_common import *

DUR = 17.0
NAVY, NAVY2 = (0.05, 0.09, 0.22), (0.02, 0.04, 0.12)
CORAL, SUN, SKY = (1.0, 0.42, 0.34), (1.0, 0.84, 0.28), (0.18, 0.72, 0.96)
INK = (0.06, 0.08, 0.14)
HOOK_VO = "You covered their Friday shift for an emergency, then saw this."
REF_VO = "At seven forty on a Friday morning, your coworker sends a frantic message begging you to cover their whole shift because of a sudden family emergency."

CAM = fx.Camera3D(cx=870, cy=352, fov_px=540, dist=5.0)
CLOCK_3D = fx.make_cylinder(0.62, 0.16, segs=26, color=(0.88, 0.92, 0.98))


def bg(c, t, beach=0.0):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, *mix(NAVY, (0.96, 0.44, 0.32), beach))
    g.add_color_stop_rgb(1, *mix(NAVY2, (0.14, 0.56, 0.82), beach))
    c.set_source(g)
    c.rectangle(0, 0, VW, VH)
    c.fill()
    # Animated glowing light rays / orbs
    ox = 540 + 190 * math.sin(t * 1.2)
    oy = 720 + 100 * math.cos(t * 1.5)
    col = mix(SKY, SUN, beach)
    fx.draw_glow(
        c,
        lambda cc: (cc.arc(ox, oy, 180, 0, 2 * math.pi), cc.set_source_rgb(*col), cc.fill()),
        bbox=(ox - 190, oy - 190, 380, 380),
        radius=54,
        intensity=0.35,
        additive=True,
    )


def draw_beach_story(c, surf, x, y, w, h, t):
    fx.draw_drop_shadow(
        c, lambda cc: (rrect(cc, x, y, w, h, 34), cc.set_source_rgb(0, 0, 0), cc.fill()),
        bbox=(x, y, w, h), dx=0, dy=14, radius=20, alpha=0.45,
    )
    # Sky + ocean inside social story card
    c.save()
    rrect(c, x, y, w, h, 34)
    c.clip()
    g = cairo.LinearGradient(x, y, x, y + h)
    g.add_color_stop_rgb(0, 0.16, 0.70, 0.96)
    g.add_color_stop_rgb(0.62, 1.0, 0.72, 0.42)
    g.add_color_stop_rgb(0.63, 0.08, 0.56, 0.78)
    g.add_color_stop_rgb(1.0, 0.96, 0.86, 0.64)
    c.set_source(g)
    c.rectangle(x, y, w, h)
    c.fill()
    # Sun + bobbing wave line
    c.arc(x + w * 0.75, y + h * 0.32, 62, 0, 2 * math.pi)
    c.set_source_rgb(*SUN)
    c.fill()
    c.set_source_rgba(1, 1, 1, 0.65)
    c.set_line_width(8)
    wy = y + h * 0.68
    c.move_to(x, wy)
    for i in range(1, 12):
        c.line_to(x + i * (w / 11), wy + 12 * math.sin(t * 6 + i))
    c.stroke()
    c.restore()

    rrect(c, x, y, w, h, 34)
    c.set_source_rgb(*WHITE)
    c.set_line_width(6)
    c.stroke()

    txt(c, "STORY  ·  4 MIN AGO", x + 36, y + 66, 48, WHITE, "Anton", "l", stroke=INK, sw=8)
    fx.draw_wrapped_text(
        c, '"BEST FRIDAY EVER!!"', x + w / 2, y + h - 85, w - 60, 62, WHITE,
        font="Anton", align="c", valign="middle", stroke=INK, sw=10,
    )


def draw_frame(c, surf, t):
    beach = e(t, 8.0, 8.4) * (1.0 - e(t, 15.5, 16.0))
    bg(c, t, beach=beach)

    time_str = "FRI 7:40 AM" if t < 4.2 else ("FRI 11:05 AM" if t < 15.5 else "FRI 7:40 AM")
    rrect(c, 100, 315, 580, 76, 38)
    c.set_source_rgba(0.04, 0.06, 0.14, 0.92)
    c.fill()
    rrect(c, 100, 315, 580, 76, 38)
    c.set_source_rgb(*(SUN if beach > 0.5 else SKY))
    c.set_line_width(4)
    c.stroke()
    txt(c, time_str, 390, 370, 48, WHITE, "Anton", "c")

    m = CLOCK_3D.transformed(rx=math.pi / 2 + 0.25, ry=t * 2.0, rz=0.1)
    fx.render_meshes(c, [m], CAM, outline=(0.04, 0.06, 0.14, 0.4), outline_w=1.8)

    if t < 2.0:
        k = back(e(t, 0.0, 0.35))
        c.save()
        c.translate(lerp(-180, 0, k), 0)
        draw_chat_bubble(
            c, surf, 105, 445, 850,
            "Family emergency, can you please cover my Friday?",
            "COWORKER  ·  7:40 AM", False, (0.12, 0.18, 0.34), WHITE, CORAL, glass=True,
        )
        c.restore()
        fx.draw_wrapped_text(
            c, "COVERED THEIR SHIFT. THEN THIS.", 540, 875, 880, 88, SUN,
            font="Anton", align="c", valign="top", stroke=NAVY2, sw=14, max_lines=2,
        )
        flash(c, t, 0.0, SKY, 0.15, 0.45)

    elif t < 7.8:
        if t < 4.2:
            draw_chat_bubble(
                c, surf, 105, 435, 840,
                "Family emergency, can you please cover my Friday?",
                "COWORKER", False, (0.12, 0.18, 0.34), WHITE, CORAL, glass=True,
            )
            k2 = back(e(t, 2.1, 2.45))
            c.save()
            c.translate(lerp(180, 0, k2), 0)
            draw_chat_bubble(
                c, surf, 975, 785, 760,
                "Got you. Hope everything is okay.",
                "YOU", True, (0.08, 0.36, 0.54), WHITE, SKY, glass=True,
            )
            c.restore()
        else:
            # Pattern interrupt: buried under double inbox emails!
            k3 = e(t, 4.2, 7.2)
            inbox = int(lerp(47, 92, k3))
            fx.draw_glass_card(
                c, surf, 110, 460, 860, 500, r=34, blur_radius=16,
                tint=(0.08, 0.12, 0.26, 0.55), border=(*CORAL, 0.9), border_w=5, shadow=True,
            )
            txt(c, "3 HOURS LATER AT WORK", VW / 2, 550, 56, SKY, "Anton", "c")
            txt(c, f"{inbox} UNREAD", VW / 2, 735, 148, CORAL, "Anton", "c", stroke=NAVY2, sw=14)
            txt(c, "DOING BOTH SHIFTS ALONE", VW / 2, 875, 52, WHITE, "Anton", "c")
        flash(c, t, 4.2, CORAL, 0.14, 0.35)

    elif t < 11.8:
        # 8.2s Twist after 0.4s silence drop: beach story pops up!
        k = back(e(t, 8.2, 8.55))
        c.save()
        c.translate(0, lerp(180, 0, k))
        draw_beach_story(c, surf, 130, 445, 820, 560, t)
        c.restore()
        txt(c, "THE 'EMERGENCY'...", VW / 2, 1110, 84, WHITE, "Anton", "c", stroke=INK, sw=14)
        flash(c, t, 8.2, WHITE, 0.18, 0.60)

    elif t < 15.5:
        # Debate A vs B split screen
        k = back(e(t, 11.8, 12.15))
        c.save()
        c.translate(0, lerp(100, 0, k))
        fx.draw_glass_card(
            c, surf, 100, 435, 880, 290, r=30, blur_radius=16,
            tint=(0.04, 0.08, 0.18, 0.65), border=(*SKY, 0.95), border_w=5, shadow=True,
        )
        txt(c, "A", 165, 595, 118, SKY, "Anton", "c")
        fx.draw_wrapped_text(
            c, "STAY QUIET, NEVER COVER AGAIN", 240, 580, 690, 58, WHITE,
            font="Anton", align="l", valign="middle", max_lines=2,
        )

        fx.draw_glass_card(
            c, surf, 100, 770, 880, 290, r=30, blur_radius=16,
            tint=(0.04, 0.08, 0.18, 0.65), border=(*SUN, 0.95), border_w=5, shadow=True,
        )
        txt(c, "B", 165, 930, 118, SUN, "Anton", "c")
        fx.draw_wrapped_text(
            c, "SCREENSHOT AND SEND TO THEM", 240, 915, 690, 58, WHITE,
            font="Anton", align="l", valign="middle", max_lines=2,
        )
        c.restore()
        txt(c, "COMMENT A OR B", VW / 2, 1165, 64, WHITE, "Anton", "c", stroke=INK, sw=10)
        draw_tease_bar(c, "NEXT: THE 9:14 PM BOSS TEXT", NAVY2, SUN, y=1225)
        flash(c, t, 11.8, SUN, 0.15, 0.35)

    else:
        # 15.5 to 17.0s loop-back
        draw_chat_bubble(
            c, surf, 105, 445, 850,
            "Family emergency, can you please cover my Friday?",
            "COWORKER  ·  7:40 AM", False, (0.12, 0.18, 0.34), WHITE, CORAL, glass=True,
        )
        draw_tease_bar(c, "NEXT: THE 9:14 PM BOSS TEXT", NAVY2, SUN, y=1225)


def build_audio(out_wav, dur):
    n = int(round(SR * dur))
    buf = np.zeros(n, dtype=np.float64)
    bpm = 112.0
    beat = 60.0 / bpm
    prog = [(52, [64, 67, 71]), (48, [60, 64, 67]), (55, [62, 67, 71]), (50, [62, 66, 69])]
    for b in range(int(dur / beat)):
        t = b * beat
        root, ch = prog[(b // 4) % 4]
        place(buf, tone(root - 12, beat * 0.7, "bass", 0.9, 0.22), t)
        place(buf, tone(ch[b % 3], beat * 0.4, "marimba", 0.7, 0.14), t + beat * 0.5)

    apply_silence_drop(buf, 7.75, 8.18)

    place(buf, pop_sfx(880, 1.0), 0.0)
    place(buf, pop_sfx(980, 0.9), 2.1)
    place(buf, thud_sfx(0.95), 4.2)
    place(buf, riser_sfx(1.6, 0.8), 6.1)
    place(buf, shutter_sfx(1.25), 8.2)
    place(buf, thud_sfx(1.1), 8.25)
    place(buf, pop_sfx(1120, 1.0), 11.8)
    place(buf, pop_sfx(880, 0.9), 15.5)

    wv, sr = gen_vo_hook("v2_beachshift", HOOK_VO, REF_VO, "af_jessica", "bm_fable", 0.53)
    mix_vo(buf, wv, sr, t=0.05)

    peak = np.max(np.abs(buf))
    if peak > 0:
        buf = buf / peak * 0.90
    sf.write(out_wav, buf, SR)


def cover(c, surf):
    """Zero-spoiler cover: diagonal desk vs beach split, giant text bottom-right ('3 HOURS LATER.')."""
    # Top-left navy office
    c.set_source_rgb(*NAVY)
    c.rectangle(0, 0, VW, VH)
    c.fill()
    # Bottom-right coral/sunset diagonal half
    c.move_to(VW, 420)
    c.line_to(VW, VH)
    c.line_to(0, VH)
    c.line_to(0, 1180)
    c.close_path()
    c.set_source_rgb(*CORAL)
    c.fill()
    # Diagonal white divider
    c.set_source_rgb(*WHITE)
    c.set_line_width(12)
    c.move_to(0, 1180)
    c.line_to(VW, 420)
    c.stroke()
    # Top-left 7:40 AM badge + bottom-right sun icon
    txt(c, "7:40 AM", 110, 560, 108, SKY, "Anton", "l", stroke=NAVY2, sw=14)
    c.arc(830, 560, 88, 0, 2 * math.pi)
    c.set_source_rgb(*SUN)
    c.fill()
    fx.draw_wrapped_text(
        c, "3 HOURS\nLATER.", 980, 665, 620, 128, WHITE,
        font="Anton", align="r", valign="top", stroke=INK, sw=16,
    )


if __name__ == "__main__":
    render_video("friday-beach-photo", DUR, draw_frame, build_audio, cover)
