"""TikTok v2 #1: The 9:14 PM Boss Text (15.0s, Text-Message Micro-Drama).
Look: Midnight Obsidian + Frosted Glass chat bubbles, Electric Cyan + Coral glow, 3D vibrating phone prop.
Voice: af_alloy + am_liam 0.43 (Chatterbox Turbo hook).
Cover: Subject right (glowing 9:14 PM bubble), text left ('9:14 PM. READ?').
"""
import math
import cairo
import numpy as np
import soundfile as sf
from v2_common import *

DUR = 15.0
OBS, OBS2 = (0.04, 0.06, 0.12), (0.09, 0.05, 0.16)
CYAN, CORAL, SLATE_B = (0.18, 0.88, 0.96), (1.0, 0.32, 0.42), (0.14, 0.22, 0.36)
HOOK_VO = "Nine fourteen on a Sunday night, and he actually texted this."
REF_VO = "I was just sitting on my couch on a quiet Sunday night when my phone buzzed with a message from my manager asking for a quick favor."

CAM = fx.Camera3D(cx=860, cy=352, fov_px=520, dist=5.2)
PHONE_3D = fx.make_box(0.75, 1.35, 0.12, color=(0.18, 0.85, 0.95))


def bg(c, t, tense=0.0):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, *mix(OBS, (0.16, 0.04, 0.08), tense))
    g.add_color_stop_rgb(1, *OBS2)
    c.set_source(g)
    c.rectangle(0, 0, VW, VH)
    c.fill()
    # Moving ambient neon glow orbs (continuous motion)
    ox = 540 + 180 * math.sin(t * 1.4)
    oy = 760 + 110 * math.cos(t * 1.1)
    orb_col = mix(CYAN, CORAL, tense)
    fx.draw_glow(
        c,
        lambda cc: (cc.arc(ox, oy, 170, 0, 2 * math.pi), cc.set_source_rgb(*orb_col), cc.fill()),
        bbox=(ox - 180, oy - 180, 360, 360),
        radius=54,
        intensity=0.38,
        additive=True,
    )


def draw_frame(c, surf, t):
    tense = e(t, 6.8, 9.6) * (1.0 - e(t, 12.6, 13.8))
    bg(c, t, tense=tense)

    # Top header pill inside safe band (y 310..390)
    zoom = 1.0 + 0.05 * e(t, 2.7, 3.1) * (1.0 - e(t, 3.6, 4.0))
    c.save()
    c.translate(VW / 2, 760)
    c.scale(zoom, zoom)
    c.translate(-VW / 2, -760)

    clock_str = "SUN 9:14 PM" if t < 9.8 else "SUN 9:17 PM"
    clock_col = CORAL if (2.7 <= t < 4.2 or t >= 6.8) else CYAN
    rrect(c, 110, 315, 520, 76, 38)
    c.set_source_rgba(0.05, 0.08, 0.14, 0.92)
    c.fill()
    rrect(c, 110, 315, 520, 76, 38)
    c.set_source_rgb(*clock_col)
    c.set_line_width(4)
    c.stroke()
    txt(c, clock_str, 370, 370, 48, WHITE, "Anton", "c")

    # 3D vibrating phone icon top-right
    buzz = 0.25 * math.sin(t * 55) if (t < 1.8 or t > 13.8) else 0.0
    m = PHONE_3D.transformed(rx=0.2, ry=0.4 + t * 0.9 + buzz, rz=buzz * 0.6, pos=(0, 0, 0))
    fx.render_meshes(c, [m], CAM, outline=(0.02, 0.03, 0.06, 0.4), outline_w=1.8)

    if t < 1.8:
        # Frame-0 conflict: boss text slams in + giant hook text
        k = back(e(t, 0.0, 0.35))
        c.save()
        c.translate(lerp(-180, 0, k), 0)
        draw_chat_bubble(
            c, surf, 105, 450, 820,
            "Quick favor before Monday?",
            "BOSS  ·  9:14 PM", False, SLATE_B, WHITE, CORAL, glass=True,
        )
        c.restore()
        fx.draw_wrapped_text(
            c, "9:14 PM. YOUR BOSS TEXTS.", 540, 830, 880, 96, WHITE,
            font="Anton", align="c", valign="top", stroke=OBS, sw=14, max_lines=2,
        )
        flash(c, t, 0.0, CORAL, 0.15, 0.45)

    elif t < 9.6:
        # Escalating conversation bubbles
        y = 430
        h1 = draw_chat_bubble(
            c, surf, 105, y, 790,
            "Quick favor before Monday?",
            "BOSS", False, SLATE_B, WHITE, CORAL, glass=True,
        )
        y += h1 + 22
        if t >= 2.0:
            k2 = back(e(t, 2.0, 2.35))
            c.save()
            c.translate(lerp(180, 0, k2), 0)
            h2 = draw_chat_bubble(
                c, surf, 975, y, 780,
                "I'm off the clock. Can it wait till 9 am?",
                "YOU", True, (0.06, 0.36, 0.46), WHITE, CYAN, glass=True,
            )
            c.restore()
            y += h2 + 22
        if 3.8 <= t < 4.5:
            draw_typing_dots(c, 105, y, t, CORAL)
        elif t >= 4.5:
            k3 = back(e(t, 4.5, 4.85))
            c.save()
            c.translate(lerp(-180, 0, k3), 0)
            h3 = draw_chat_bubble(
                c, surf, 105, y, 810,
                "Takes 10 mins. Team players don't watch the clock.",
                "BOSS", False, SLATE_B, WHITE, CORAL, glass=True,
            )
            c.restore()
            y += h3 + 22
        if t >= 7.2:
            k4 = back(e(t, 7.2, 7.5))
            c.save()
            c.translate(lerp(180, 0, k4), 0)
            draw_chat_bubble(
                c, surf, 975, y, 480,
                "Totally agree.",
                "YOU", True, (0.06, 0.36, 0.46), WHITE, CYAN, glass=True,
            )
            c.restore()
        flash(c, t, 2.8, CYAN, 0.14, 0.30)

    elif t < 13.8:
        # 9.6s Twist reveal after 0.4s silence drop!
        k = back(e(t, 9.8, 10.15))
        c.save()
        c.translate(0, lerp(120, 0, k))
        h1 = draw_chat_bubble(
            c, surf, 975, 445, 850,
            "So I'll leave 10 mins early Friday too, right?",
            "YOU  ·  9:17 PM", True, (0.08, 0.46, 0.56), WHITE, CYAN, glass=True,
        )
        c.restore()
        y_st = 445 + h1 + 26
        txt(c, "READ 9:17 PM", 965, y_st + 36, 48, (0.72, 0.78, 0.90), "Anton", "r")
        if 10.6 <= t < 11.7:
            draw_typing_dots(c, 105, y_st + 52, t, CORAL)
        elif t >= 11.7:
            txt(c, "... (SILENCE)", 110, y_st + 102, 54, CORAL, "Anton", "l")

        if t >= 12.2:
            fx.draw_wrapped_text(
                c, "SEND IT OR STAY QUIET?", 540, 1015, 880, 74, (1.0, 0.85, 0.25),
                font="Anton", align="c", valign="top", stroke=OBS, sw=12, max_lines=2,
            )
            draw_tease_bar(c, "NEXT: THE $1,200 LANDLORD TEXT", OBS, CYAN, y=1225)
        flash(c, t, 9.8, WHITE, 0.18, 0.55)

    else:
        # 13.8 to 15.0s: Seamless loop-back into 9:14 PM buzz
        k = e(t, 13.8, 15.0)
        draw_chat_bubble(
            c, surf, 105, 450, 820,
            "Quick favor before Monday?",
            "BOSS  ·  9:14 PM", False, SLATE_B, WHITE, CORAL, glass=True,
        )
        fx.draw_wrapped_text(
            c, "9:14 PM. YOUR BOSS TEXTS.", 540, 830, 880, 96, WHITE,
            font="Anton", align="c", valign="top", stroke=OBS, sw=14, max_lines=2, a=0.5 + 0.5 * k,
        )
        draw_tease_bar(c, "NEXT: THE $1,200 LANDLORD TEXT", OBS, CYAN, y=1225)

    c.restore()


def build_audio(out_wav, dur):
    n = int(round(SR * dur))
    buf = np.zeros(n, dtype=np.float64)
    bpm = 114.0
    beat = 60.0 / bpm
    prog = [(45, [57, 60, 64]), (41, [53, 57, 60]), (43, [55, 59, 62]), (40, [52, 55, 59])]
    for b in range(int(dur / beat)):
        t = b * beat
        root, ch = prog[(b // 4) % 4]
        place(buf, tone(root, beat * 0.75, "bass", 0.9, 0.22), t)
        place(buf, tone(ch[b % 3], beat * 0.45, "pluck", 0.65, 0.14), t + beat * 0.5)

    # 0.4s silence drop right before the 9.8s twist
    apply_silence_drop(buf, 9.35, 9.78)

    # Synced SFX
    place(buf, buzz_sfx(0.25, 1.0), 0.0)
    place(buf, pop_sfx(920, 0.9), 2.0)
    place(buf, pop_sfx(640, 0.9), 4.5)
    place(buf, pop_sfx(980, 0.9), 7.2)
    place(buf, riser_sfx(1.6, 0.8), 7.8)
    place(buf, thud_sfx(1.2), 9.8)
    place(buf, pop_sfx(1180, 1.0), 9.82)
    place(buf, buzz_sfx(0.22, 0.9), 13.85)

    wv, sr = gen_vo_hook("v2_boss914", HOOK_VO, REF_VO, "af_alloy", "am_liam", 0.43)
    mix_vo(buf, wv, sr, t=0.05)

    peak = np.max(np.abs(buf))
    if peak > 0:
        buf = buf / peak * 0.90
    sf.write(out_wav, buf, SR)


def cover(c, surf):
    """Zero-spoiler cover: subject right (glowing 9:14 PM bubble), giant text left ('9:14 PM. READ?')."""
    bg(c, 0.5, tense=0.35)
    # Glowing notification card pushed right
    fx.draw_glass_card(
        c, surf, 490, 500, 520, 320, r=36, blur_radius=18,
        tint=(0.14, 0.22, 0.36, 0.42), border=(1.0, 0.32, 0.42, 0.9), border_w=5, shadow=True,
    )
    txt(c, "BOSS", 530, 585, 56, CORAL, "Anton", "l")
    fx.draw_wrapped_text(c, "Quick favor before Monday?", 530, 620, 440, 52, WHITE, font="Inter", align="l")
    # Giant cliffhanger text left (3 words, inside y 384..900)
    fx.draw_wrapped_text(
        c, "9:14 PM.\nREAD?", 100, 460, 380, 130, (1.0, 0.85, 0.22),
        font="Anton", align="l", valign="top", stroke=OBS, sw=16,
    )


if __name__ == "__main__":
    render_video("boss-914-text", DUR, draw_frame, build_audio, cover)
