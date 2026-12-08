"""Shared helpers for Small Win Films TikTok v2 batch (8 Dec 2026):
- Uses tools/gfx_fx.py (frosted glass, soft shadows, glow, 3D meshes, auto-wrap >=48px text)
- Chatterbox Turbo VO hook (Kokoro blend ref >= 5s) + procedural music/SFX + 0.4s silence drop before twist
- Safe loudness mux chain (-16 LUFS, TP < -1 dBTP)
"""
import math
import os
import subprocess
import sys
import warnings

import cairo
import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter, resample_poly

warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "claude", "money-map-receipt-engine"))
import gfx_fx as fx  # noqa: E402

VW, VH, FPS = 1080, 1920, 30
SR = 44100
OUT = os.environ.get("TT_V2_OUT", "/tmp/tt_v2")
CACHE = "/tmp/tt_v2_cache"
os.makedirs(OUT, exist_ok=True)
os.makedirs(CACHE, exist_ok=True)

WHITE = (1.0, 1.0, 1.0)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def e(t, a, b):
    x = clamp((t - a) / max(1e-6, b - a))
    return x * x * (3.0 - 2.0 * x)


def back(x):
    x = clamp(x)
    s = 1.70158
    x -= 1.0
    return x * x * ((s + 1.0) * x + s) + 1.0


def lerp(a, b, k):
    return a + (b - a) * k


def mix(c1, c2, k):
    return tuple(lerp(a, b, k) for a, b in zip(c1, c2))


def rrect(c, x, y, w, h, r):
    fx._rrect_path(c, x, y, w, h, r)


def txt(c, s, x, y, size, col, f="Inter", align="c", a=1.0, bold=True, stroke=None, sw=10):
    c.select_font_face(
        f,
        cairo.FONT_SLANT_NORMAL,
        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL,
    )
    c.set_font_size(size)
    ex = c.text_extents(s)
    if align == "c":
        x -= ex.width / 2.0 + ex.x_bearing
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


def flash(c, t, t0, col=(1, 1, 1), dur=0.16, peak=0.55):
    k = 1.0 - (t - t0) / dur
    if 0.0 < k <= 1.0:
        c.set_source_rgba(*col, k * peak)
        c.rectangle(0, 0, VW, VH)
        c.fill()


def draw_tease_bar(c, text, bg_col=(0.06, 0.08, 0.14), accent=(1.0, 0.82, 0.25), y=1230):
    """Compact next-episode cliffhanger bar inside the safe band (y <= 1340, >=48px text)."""
    rrect(c, 96, y, 888, 92, 46)
    c.set_source_rgba(*bg_col, 0.94)
    c.fill()
    rrect(c, 96, y, 888, 92, 46)
    c.set_source_rgb(*accent)
    c.set_line_width(4)
    c.stroke()
    fx.draw_wrapped_text(
        c, text, VW / 2, y + 46, 820, 48, WHITE, font="Anton", align="c", valign="middle", max_lines=1, min_size=48
    )


def draw_chat_bubble(c, surf, x, y, w, text, sender_label, is_right, bg_col, text_col=WHITE, accent=None, glass=True):
    """Auto-height chat bubble with >=48px wrapped text and optional frosted glass."""
    lines, tw, th = fx.measure_wrapped(c, text, w - 72, 48, font="Inter", bold=True, line_height=1.18)
    h = int(th + (92 if sender_label else 52))
    bx = x - w if is_right else x
    if glass:
        fx.draw_glass_card(
            c, surf, bx, y, w, h, r=30, blur_radius=14,
            tint=(bg_col[0], bg_col[1], bg_col[2], 0.30),
            border=(accent[0], accent[1], accent[2], 0.75) if accent else (1, 1, 1, 0.35),
            border_w=3.0, shadow=True
        )
    else:
        fx.draw_drop_shadow(
            c, lambda cc: (rrect(cc, bx, y, w, h, 30), cc.set_source_rgb(0, 0, 0), cc.fill()),
            bbox=(bx, y, w, h), dx=0, dy=10, radius=14, alpha=0.35
        )
        rrect(c, bx, y, w, h, 30)
        c.set_source_rgb(*bg_col)
        c.fill()
        if accent:
            rrect(c, bx, y, w, h, 30)
            c.set_source_rgb(*accent)
            c.set_line_width(4)
            c.stroke()
    ty = y + 26
    if sender_label:
        txt(c, sender_label, bx + 36, y + 54, 48, accent or (0.85, 0.9, 1.0), "Anton", "l")
        ty = y + 72
    fx.draw_wrapped_text(
        c, text, bx + 36, ty, w - 72, 48, text_col, font="Inter", bold=True, align="l", valign="top", line_height=1.18
    )
    return h


def draw_typing_dots(c, x, y, t, col=(0.75, 0.85, 1.0)):
    rrect(c, x, y, 168, 72, 36)
    c.set_source_rgba(0.12, 0.16, 0.24, 0.9)
    c.fill()
    for i in range(3):
        dy = -8 * math.sin(t * 10 - i * 1.1)
        c.arc(x + 44 + i * 40, y + 36 + dy, 11, 0, 2 * math.pi)
        c.set_source_rgb(*col)
        c.fill()


# ---------------------------------------------------------------------------
# Audio & Chatterbox Turbo VO hook helpers
# ---------------------------------------------------------------------------

def nf(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def place(buf, sig, t, g=1.0):
    i = int(round(t * SR))
    if i < 0 or i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * g


def tone(midi, dur, kind="sine", vel=1.0, decay=0.2):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    if kind == "sine":
        s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    elif kind == "pluck":
        s = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.04)
    elif kind == "bass":
        s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.08)
    else:
        s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 3.8 * f * t) * np.exp(-t / 0.03)
    return s * np.minimum(1.0, t / 0.004) * np.exp(-t / decay) * vel * 0.22


def pop_sfx(freq=880, vel=1.0):
    n = int(SR * 0.08)
    t = np.arange(n) / SR
    f = freq * (1.0 + 0.6 * np.exp(-t / 0.015))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.022) * vel * 0.38


def buzz_sfx(dur=0.22, vel=1.0):
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 145 * t) + 0.6 * np.sin(2 * np.pi * 290 * t)
    mod = 0.5 + 0.5 * np.sin(2 * np.pi * 28 * t)
    return s * mod * np.exp(-t / (dur * 0.8)) * vel * 0.35


def thud_sfx(vel=1.0):
    n = int(SR * 0.20)
    t = np.arange(n) / SR
    f = 155 * np.exp(-t / 0.035) + 42
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.065) * vel * 0.52


def shutter_sfx(vel=1.0):
    rng = np.random.default_rng(42)
    n = int(SR * 0.10)
    t = np.arange(n) / SR
    c1 = (t < 0.03) * rng.normal(0, 1, n) * np.exp(-t / 0.008)
    t2 = np.maximum(0, t - 0.04)
    c2 = (t >= 0.04) * rng.normal(0, 1, n) * np.exp(-t2 / 0.01)
    return (c1 + c2) * vel * 0.40


def riser_sfx(dur=1.2, vel=0.7):
    rng = np.random.default_rng(19)
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = 180.0 * (900.0 / 180.0) ** (t / dur)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.45 + rng.normal(0, 0.12, n)
    return s * (t / dur) ** 2 * vel * 0.25


def apply_silence_drop(buf, t_start, t_end):
    """Cut music bed cleanly for 0.4s before the twist so the punchline hits hard."""
    i0 = max(0, int(t_start * SR))
    i1 = min(len(buf), int(t_end * SR))
    fade = int(0.015 * SR)
    if i1 - i0 > 2 * fade:
        buf[i0 : i0 + fade] *= np.linspace(1.0, 0.05, fade)
        buf[i0 + fade : i1 - fade] *= 0.05
        buf[i1 - fade : i1] *= np.linspace(0.05, 1.0, fade)


def trim_silence(wv, sr):
    nz = np.where(np.abs(wv) > 0.008)[0]
    if len(nz) == 0:
        return wv
    return wv[max(0, nz[0] - int(0.015 * sr)) : min(len(wv), nz[-1] + int(0.05 * sr))]


_CB_STD = None


def _get_standard_chatterbox():
    global _CB_STD
    if _CB_STD is not None:
        return _CB_STD
    from rc_tts import patch_chatterbox_if_needed
    patch_chatterbox_if_needed()
    from chatterbox.tts import ChatterboxTTS
    _CB_STD = ChatterboxTTS.from_pretrained(device="cpu")
    return _CB_STD


def gen_vo_hook(tag, hook_text, ref_text, va, vb, w):
    """Generate a Standard Chatterbox (ChatterboxTTS) VO hook using a unique Kokoro blend reference >= 5s."""
    path = os.path.join(CACHE, f"vo_std_{tag}.wav")
    if os.path.exists(path):
        return sf.read(path)
    from kokoro_onnx import Kokoro
    k = Kokoro("/root/kokoro/kokoro-v1.0.onnx", "/root/kokoro/voices-v1.0.bin")
    blend = k.get_voice_style(va) * w + k.get_voice_style(vb) * (1.0 - w)
    rwv, rsr = k.create(ref_text, voice=blend, speed=0.96, lang="en-us")
    ref_path = os.path.join(CACHE, f"ref_{tag}.wav")
    sf.write(ref_path, rwv, rsr)
    print(f"[{tag}] ref clip {len(rwv)/rsr:.2f}s ({va}+{vb} {w})", flush=True)

    wv, sr, eng = None, 24000, "kokoro-fallback"
    try:
        cb = _get_standard_chatterbox()
        wv = cb.generate(
            hook_text,
            audio_prompt_path=ref_path,
            exaggeration=0.55,
            cfg_weight=0.5,
        ).squeeze().cpu().numpy().astype(np.float32)
        sr, eng = cb.sr, "chatterbox-standard"
    except Exception as ex:
        print(f"[{tag}] standard chatterbox error: {ex}", flush=True)
    if wv is None:
        wv, sr = k.create(hook_text, voice=blend, speed=1.06, lang="en-us")
    wv = trim_silence(np.asarray(wv, dtype=np.float32), sr)
    sf.write(path, wv, sr)
    print(f"[{tag}] hook via {eng}: {len(wv)/sr:.2f}s", flush=True)
    return wv, sr


def mix_vo(buf, wv, sr, t=0.04, gain=1.05):
    g = math.gcd(sr, SR)
    v = resample_poly(wv, SR // g, sr // g)
    v = v / (np.max(np.abs(v)) + 1e-9) * 0.92 * gain
    i0 = int(t * SR)
    i1 = min(len(buf), i0 + len(v))
    buf[i0:i1] *= 0.28
    place(buf, v, t, 1.0)
    return len(v) / SR


def render_video(slug, dur, draw_frame, build_audio, cover_fn):
    raw_wav = os.path.join(OUT, f"{slug}_raw.wav")
    raw_mp4 = os.path.join(OUT, f"{slug}_raw.mp4")
    out_mp4 = os.path.join(OUT, f"SmallWinFilms_tiktok_{slug}.mp4")
    out_png = os.path.join(OUT, f"SmallWinFilms_tiktok-cover_{slug}.png")

    build_audio(raw_wav, dur)

    csurf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH)
    cover_fn(cairo.Context(csurf), csurf)
    csurf.write_to_png(out_png)

    p = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{VW}x{VH}", "-pix_fmt", "bgra", "-r", str(FPS),
            "-i", "-",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast",
            raw_mp4,
        ],
        stdin=subprocess.PIPE,
    )
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH)
    c = cairo.Context(surf)
    for fi in range(int(round(dur * FPS))):
        c.save()
        draw_frame(c, surf, fi / FPS)
        c.restore()
        surf.flush()
        p.stdin.write(surf.get_data())
    p.stdin.close()
    p.wait()
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg encode failed for {slug}")

    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", raw_mp4, "-i", raw_wav,
            "-map", "0:v", "-map", "1:a",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-af", "loudnorm=I=-14.5:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.79:level=false",
            "-shortest", "-movflags", "+faststart",
            out_mp4,
        ],
        check=True,
    )
    print(f"DONE {out_mp4} {out_png}", flush=True)
