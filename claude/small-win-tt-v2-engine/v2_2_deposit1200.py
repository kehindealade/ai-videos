"""TikTok v2 #2: The $1,200 Deposit Text (15.5s, Text-Message Micro-Drama).
Look: Warm Slate-Green + Crisp Cream frosted paper cards, Amber warning, 3D spinning gold coin.
Voice: bf_alice + af_aoede 0.51 (Chatterbox Turbo hook).
Cover: Centered macro photo frame, giant text top-center ('KEEPING $1,200?').
"""
import math
import cairo
import numpy as np
import soundfile as sf
from v2_common import *

DUR = 15.5
BG1, BG2 = (0.07, 0.16, 0.14), (0.04, 0.09, 0.08)
CREAM, INK, GOLD, RED = (0.97, 0.95, 0.88), (0.07, 0.11, 0.10), (0.98, 0.78, 0.20), (0.94, 0.25, 0.25)
MINT = (0.20, 0.86, 0.58)
HOOK_VO = "He tried to keep twelve hundred dollars until she sent one photo."
REF_VO = "Whenever you move into a brand new apartment, take clear photos of every single room on day one before you unpack a single box."

CAM = fx.Camera3D(cx=880, cy=352, fov_px=540, dist=5.0)
COIN_3D = fx.make_cylinder(0.65, 0.14, segs=26, color=GOLD)


def bg(c, t, win=0.0):
    g = cairo.LinearGradient(0, 0, 0, VH)
    g.add_color_stop_rgb(0, *mix(BG1, (0.06, 0.24, 0.16), win))
    g.add_color_stop_rgb(1, *BG2)
    c.set_source(g)
    c.rectangle(0, 0, VW, VH)
    c.fill()
    # Subtle animated architectural grid lines
    c.set_source_rgba(0.98, 0.78, 0.20, 0.055)
    c.set_line_width(2)
    off = (t * 40) % 90
    for y in range(-90, VH + 90, 90):
        c.move_to(0, y + off)
        c.line_to(VW, y + off)
        c.stroke()


def draw_photo_card(c, surf, x, y, w, h, badge_text):
    fx.draw_drop_shadow(
        c, lambda cc: (rrect(cc, x, y, w, h, 26), cc.set_source_rgb(0, 0, 0), cc.fill()),
        bbox=(x, y, w, h), dx=0, dy=12, radius=18, alpha=0.45,
    )
    rrect(c, x, y, w, h, 26)
    c.set_source_rgb(*CREAM)
    c.fill()
    # Carpet texture area inside photo
    rrect(c, x + 20, y + 20, w - 40, h - 108, 16)
    c.set_source_rgb(0.76, 0.72, 0.64)
    c.fill()
    # Clearly visible pre-existing dark stain oval
    c.save()
    c.translate(x + w * 0.54, y + (h - 90) * 0.55)
    c.scale(1.6, 0.9)
    c.arc(0, 0, 56, 0, 2 * math.pi)
    c.set_source_rgba(0.32, 0.22, 0.16, 0.78)
    c.fill()
    c.restore()
    # Red circle highlight around stain
    c.set_source_rgb(*RED)
    c.set_line_width(7)
    c.arc(x + w * 0.54, y + (h - 90) * 0.55, 86, 0, 2 * math.pi)
    c.stroke()
    # Timestamp badge strip
    txt(c, badge_text, x + w / 2, y + h - 26, 48, RED, "Anton", "c")


def draw_frame(c, surf, t):
    win = e(t, 11.4, 12.2)
    bg(c, t, win=win)

    # Top deposit pill + spinning 3D coin
    pill_col = MINT if t >= 11.6 else RED
    pill_txt = "DEPOSIT: $1,200 BACK" if t >= 11.6 else "DEPOSIT: -$1,200"
    rrect(c, 100, 315, 650, 78, 39)
    c.set_source_rgba(0.03, 0.06, 0.05, 0.92)
    c.fill()
    rrect(c, 100, 315, 650, 78, 39)
    c.set_source_rgb(*pill_col)
    c.set_line_width(4)
    c.stroke()
    txt(c, pill_txt, 425, 370, 48, WHITE, "Anton", "c")

    m = COIN_3D.transformed(rx=math.pi / 2 + 0.25, ry=t * 2.2, rz=0.15)
    fx.render_meshes(c, [m], CAM, outline=(0.15, 0.10, 0.02, 0.4), outline_w=1.8)

    if t < 1.9:
        k = back(e(t, 0.0, 0.35))
        c.save()
        c.translate(0, lerp(-100, 0, k))
        draw_chat_bubble(
            c, surf, 105, 445, 860,
            "Keeping your $1,200 deposit. Carpet stain in bedroom.",
            "LANDLORD", False, CREAM, INK, RED, glass=False,
        )
        c.restore()
        fx.draw_wrapped_text(
            c, "HE KEPT $1,200. WATCH.", 540, 860, 880, 96, GOLD,
            font="Anton", align="c", valign="top", stroke=BG2, sw=14, max_lines=2,
        )
        flash(c, t, 0.0, GOLD, 0.15, 0.45)

    elif t < 9.6:
        # Pattern interrupt at 3.0s: move-in photo drawer slides up!
        if t < 3.8:
            draw_chat_bubble(
                c, surf, 105, 435, 840,
                "Keeping your $1,200 deposit. Carpet stain in bedroom.",
                "LANDLORD", False, CREAM, INK, RED, glass=False,
            )
            if t >= 2.1:
                k2 = back(e(t, 2.1, 2.45))
                c.save()
                c.translate(lerp(180, 0, k2), 0)
                draw_chat_bubble(
                    c, surf, 975, 760, 790,
                    "Funny. Here is my move-in photo.",
                    "TENANT", True, (0.10, 0.38, 0.28), WHITE, MINT, glass=True,
                )
                c.restore()
        else:
            k3 = back(e(t, 3.8, 4.2))
            c.save()
            c.translate(0, lerp(220, 0, k3))
            draw_photo_card(c, surf, 140, 435, 800, 410, "OCT 1, 2024  ·  SAME STAIN")
            c.restore()
            if t >= 6.8:
                k4 = back(e(t, 6.8, 7.15))
                c.save()
                c.translate(lerp(-180, 0, k4), 0)
                draw_chat_bubble(
                    c, surf, 105, 885, 840,
                    "That photo could be from anywhere.",
                    "LANDLORD", False, CREAM, INK, RED, glass=False,
                )
                c.restore()
        flash(c, t, 3.8, MINT, 0.14, 0.35)

    elif t < 14.2:
        # 10.0s Twist after 0.4s silence drop: email receipt screenshot!
        k = back(e(t, 10.0, 10.35))
        c.save()
        c.translate(0, lerp(140, 0, k))
        fx.draw_glass_card(
            c, surf, 105, 435, 870, 310, r=30, blur_radius=16,
            tint=(0.97, 0.95, 0.88, 0.88), border=(0.20, 0.86, 0.58, 0.95), border_w=5, shadow=True,
        )
        txt(c, "EMAIL: MOVE-IN INSPECTION (OCT 1)", 145, 505, 48, RED, "Anton", "l")
        fx.draw_wrapped_text(
            c, 'Attachment: bedroom_stain.jpg\nLandlord replied: "Thanks, noted!"',
            145, 535, 790, 48, INK, font="Inter", bold=True, align="l",
        )
        c.restore()

        if 10.8 <= t < 11.6:
            draw_typing_dots(c, 105, 785, t, GOLD)
        elif t >= 11.6:
            k5 = back(e(t, 11.6, 11.95))
            c.save()
            c.translate(lerp(-140, 0, k5), 0)
            draw_chat_bubble(
                c, surf, 105, 780, 840,
                "Sending full $1,200 back today.",
                "LANDLORD", False, CREAM, INK, MINT, glass=False,
            )
            c.restore()
            fx.draw_wrapped_text(
                c, "SAVE THIS BEFORE YOU MOVE.", 540, 1095, 880, 62, GOLD,
                font="Anton", align="c", valign="top", stroke=BG2, sw=10, max_lines=1,
            )
            draw_tease_bar(c, "NEXT: THE $65 STEAK BILL SPLIT", BG2, GOLD, y=1225)
        flash(c, t, 10.0, WHITE, 0.18, 0.55)

    else:
        # 14.2 to 15.5s loop-back
        draw_chat_bubble(
            c, surf, 105, 445, 860,
            "Keeping your $1,200 deposit. Carpet stain in bedroom.",
            "LANDLORD", False, CREAM, INK, RED, glass=False,
        )
        fx.draw_wrapped_text(
            c, "HE KEPT $1,200. WATCH.", 540, 860, 880, 96, GOLD,
            font="Anton", align="c", valign="top", stroke=BG2, sw=14, max_lines=2,
        )
        draw_tease_bar(c, "NEXT: THE $65 STEAK BILL SPLIT", BG2, GOLD, y=1225)


def build_audio(out_wav, dur):
    n = int(round(SR * dur))
    buf = np.zeros(n, dtype=np.float64)
    bpm = 108.0
    beat = 60.0 / bpm
    prog = [(50, [62, 65, 69]), (46, [58, 62, 65]), (48, [60, 64, 67]), (45, [57, 60, 64])]
    for b in range(int(dur / beat)):
        t = b * beat
        root, ch = prog[(b // 4) % 4]
        place(buf, tone(root, beat * 0.7, "bass", 0.9, 0.2), t)
        place(buf, tone(ch[b % 3], beat * 0.4, "marimba", 0.7, 0.15), t + beat * 0.5)

    apply_silence_drop(buf, 9.55, 9.98)

    place(buf, thud_sfx(1.0), 0.0)
    place(buf, pop_sfx(960, 0.9), 2.1)
    place(buf, shutter_sfx(1.1), 3.8)
    place(buf, pop_sfx(620, 0.9), 6.8)
    place(buf, riser_sfx(1.8, 0.8), 7.8)
    place(buf, thud_sfx(1.2), 10.0)
    place(buf, pop_sfx(1240, 1.0), 11.6)
    place(buf, tone(84, 0.45, "marimba", 1.0, 0.25), 11.7)

    wv, sr = gen_vo_hook("v2_deposit1200", HOOK_VO, REF_VO, "bf_alice", "af_aoede", 0.51)
    mix_vo(buf, wv, sr, t=0.05)

    peak = np.max(np.abs(buf))
    if peak > 0:
        buf = buf / peak * 0.90
    sf.write(out_wav, buf, SR)


def cover(c, surf):
    """Zero-spoiler cover: centered macro photo frame, giant text top-center ('KEEPING $1,200?')."""
    bg(c, 0.8, win=0.0)
    fx.draw_wrapped_text(
        c, "KEEPING\n$1,200?", 540, 390, 880, 128, GOLD,
        font="Anton", align="c", valign="top", stroke=BG2, sw=16,
    )
    draw_photo_card(c, surf, 160, 740, 760, 460, "MOVE-IN PHOTO  ·  ???")


if __name__ == "__main__":
    render_video("deposit-1200-text", DUR, draw_frame, build_audio, cover)
