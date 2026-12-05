"""Shared helpers for the 5 Dec 2026 TikTok revamp batch (4 x 20s tight verticals).
Rendering, audio synthesis, Chatterbox Turbo spoken hook, mux with the safe loudness chain."""
import math
import os
import subprocess
import sys
import warnings

import cairo
import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "small-win-lastday-engine"))
sys.path.insert(0, os.path.join(HERE, "..", "money-map-receipt-engine"))
from ld_common import VW, VH, FPS, WHITE, clamp, e, back, lerp, mix, rrect, txt, sprout, txt_width  # noqa: E402,F401

SR = 44100
DUR = 20.0
N = int(SR * DUR)
OUT = os.environ.get("TT_OUT", "/tmp/tt_batch")
os.makedirs(OUT, exist_ok=True)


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
        s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    elif kind == "square":
        s = np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + 0.3 * np.sin(2 * np.pi * f * t)
    elif kind == "pluck":
        s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.05)
    else:  # marimba-ish
        s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 3.9 * f * t) * np.exp(-t / 0.03)
    return s * np.minimum(1, t / 0.004) * np.exp(-t / decay) * vel * 0.2


def click(freq=2200, vel=1.0, dur=0.03):
    rng = np.random.default_rng(int(freq))
    n = int(SR * dur)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * t) + 0.4 * rng.normal(0, 1, n)) * np.exp(-t / 0.006) * vel * 0.3


def thud(vel=1.0):
    n = int(SR * 0.18)
    t = np.arange(n) / SR
    f = 150 * np.exp(-t / 0.04) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.06) * vel * 0.5


def whoosh(dur=0.35, vel=1.0):
    rng = np.random.default_rng(7)
    n = int(SR * dur)
    t = np.arange(n) / SR
    b, a = butter(2, [400 / (SR / 2), 4200 / (SR / 2)], btype="band")
    s = lfilter(b, a, rng.normal(0, 1, n))
    return s * np.sin(np.pi * t / dur) ** 2 * vel * 0.28


def sweep(f0, f1, dur, vel=1.0):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (dur * 0.7)) * vel * 0.3


def trim_silence(wv, sr):
    nz = np.where(np.abs(wv) > 0.008)[0]
    if len(nz) == 0:
        return wv
    return wv[max(0, nz[0] - int(0.02 * sr)): min(len(wv), nz[-1] + int(0.06 * sr))]


def gen_hook(tag, text, ref_text, va, vb, w, cache_dir="/tmp/tt_cache"):
    """Chatterbox Turbo hook with a Kokoro blend as the reference. Falls back to the Kokoro blend."""
    os.makedirs(cache_dir, exist_ok=True)
    path = os.path.join(cache_dir, f"hook_{tag}.wav")
    if os.path.exists(path):
        return sf.read(path)
    from kokoro_onnx import Kokoro
    k = Kokoro("/root/kokoro/kokoro-v1.0.onnx", "/root/kokoro/voices-v1.0.bin")
    blend = k.get_voice_style(va) * w + k.get_voice_style(vb) * (1.0 - w)
    rwv, rsr = k.create(ref_text, voice=blend, speed=1.0, lang="en-us")
    ref = os.path.join(cache_dir, f"ref_{tag}.wav")
    sf.write(ref, rwv, rsr)
    wv, sr, engine = None, 24000, "kokoro-fallback"
    try:
        from rc_tts import try_load_chatterbox
        cb = try_load_chatterbox()
        if cb is not None:
            wv = cb.generate(text, audio_prompt_path=ref).squeeze().cpu().numpy().astype(np.float32)
            sr, engine = cb.sr, "chatterbox-turbo"
    except Exception as ex:  # noqa
        print(f"[{tag}] chatterbox failed: {ex}", flush=True)
    if wv is None:
        wv, sr = k.create(text, voice=blend, speed=1.05, lang="en-us")
    wv = trim_silence(np.asarray(wv, dtype=np.float32), sr)
    sf.write(path, wv, sr)
    print(f"[{tag}] hook via {engine}: {len(wv)/sr:.2f}s", flush=True)
    return wv, sr


def resample(wv, sr):
    from scipy.signal import resample_poly
    g = math.gcd(sr, SR)
    return resample_poly(wv, SR // g, sr // g)


def add_voice(buf, wv, sr, t=0.05, gain=1.0):
    v = resample(wv, sr)
    v = v / (np.max(np.abs(v)) + 1e-9) * 0.9 * gain
    # duck the bed under the voice
    i0, i1 = int(t * SR), min(len(buf), int(t * SR) + len(v))
    buf[i0:i1] *= 0.35
    place(buf, v, t, 1.0)
    return len(v) / SR


def finish_audio(buf, out_wav):
    peak = np.max(np.abs(buf))
    if peak > 0:
        buf = buf / peak * 0.9
    sf.write(out_wav, buf, SR)


def render(name, draw_frame, build_audio, cover_fn):
    raw_wav, raw_mp4 = f"{OUT}/{name}_raw.wav", f"{OUT}/{name}_raw.mp4"
    out_mp4 = f"{OUT}/SmallWinFilms_tiktok_{name}.mp4"
    out_png = f"{OUT}/SmallWinFilms_tiktok-cover_{name}.png"
    build_audio(raw_wav)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH)
    cover_fn(cairo.Context(s))
    s.write_to_png(out_png)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{VW}x{VH}",
                          "-pix_fmt", "bgra", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                          "-crf", "18", "-preset", "fast", raw_mp4], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, VW, VH)
    c = cairo.Context(surf)
    for fi in range(int(round(DUR * FPS))):
        c.save()
        draw_frame(c, fi / FPS)
        c.restore()
        surf.flush()
        p.stdin.write(surf.get_data())
    p.stdin.close()
    p.wait()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw_mp4, "-i", raw_wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.79:level=false",
                    "-shortest", "-movflags", "+faststart", out_mp4], check=True)
    print("DONE", out_mp4, out_png, flush=True)


def figure(c, x, y, s=1.0, skin=(0.55, 0.38, 0.28), shirt=(0.2, 0.4, 0.7), arm=0.0, face="neutral", hands_face=False):
    """Faceless-ish adult cartoon figure, feet at y. Torso, head, two arms."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.set_source_rgb(0.12, 0.12, 0.16)  # legs
    rrect(c, -48, -150, 38, 150, 12); c.fill()
    rrect(c, 10, -150, 38, 150, 12); c.fill()
    c.set_source_rgb(*shirt)
    rrect(c, -78, -380, 156, 250, 46); c.fill()
    c.set_source_rgb(*skin)
    c.arc(0, -450, 68, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.1, 0.07, 0.06)
    c.arc(0, -478, 70, math.pi, 2 * math.pi); c.fill()
    # arms
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_width(30)
    c.set_source_rgb(*shirt)
    if hands_face:
        for sx in (-1, 1):
            c.move_to(sx * 72, -340); c.line_to(sx * 70, -420); c.line_to(sx * 28, -445); c.stroke()
        c.set_source_rgb(*skin)
        for sx in (-1, 1):
            c.arc(sx * 28, -445, 20, 0, 2 * math.pi); c.fill()
    else:
        c.move_to(-72, -340); c.line_to(-110, -230 + 30 * math.sin(arm)); c.stroke()
        c.move_to(72, -340); c.line_to(110, -230 - 30 * math.sin(arm)); c.stroke()
        c.set_source_rgb(0.08, 0.05, 0.05)
        if face == "grin":
            c.set_line_width(7); c.arc(0, -435, 24, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
        else:
            c.set_line_width(7); c.move_to(-22, -425); c.line_to(22, -425); c.stroke()
        for sx in (-1, 1):
            c.arc(sx * 24, -462, 6, 0, 2 * math.pi); c.fill()
    c.restore()


def follow_pill(c, label, y=1190, col=(0.95, 0.35, 0.45), a=1.0):
    rrect(c, 220, y, 640, 104, 52)
    c.set_source_rgba(*col, a); c.fill()
    txt(c, label, VW / 2, y + 68, 50, WHITE, "Anton", "c", a=a)


def flash(c, t, t0, col=(1, 1, 1), dur=0.18, peak=0.7):
    k = 1 - (t - t0) / dur
    if 0 < k <= 1:
        c.set_source_rgba(*col, k * peak)
        c.rectangle(0, 0, VW, VH); c.fill()
