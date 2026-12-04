"""Audio + Chatterbox Turbo spoken hook for Small Win Films Ep 7: Let Me Check My Schedule (22.0s)."""
import os
import sys
import warnings
import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter, resample_poly

warnings.filterwarnings("ignore")

SR = 44100
DUR = 22.0
N = int(round(SR * DUR))
BPM = 112.0
BEAT = 60.0 / BPM
BAR = BEAT * 4
rng = np.random.default_rng(20261210)

HOOK_TEXT = "When you say let me check my schedule, knowing full well it's empty."
VOICE_A = "am_puck"
VOICE_B = "bm_george"
VOICE_W = 0.52


def nf(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def place(buf, sig, t, g=1.0):
    i = int(round(t * SR))
    if i < 0 or i >= N:
        return
    j = min(N, i + len(sig))
    buf[i:j] += sig[: j - i] * g


def trim_silence(wv, sr):
    nz = np.where(np.abs(wv) > 0.008)[0]
    if len(nz) == 0:
        return wv
    return wv[max(0, nz[0] - int(0.02 * sr)): min(len(wv), nz[-1] + int(0.06 * sr))]


def gen_spoken_hook(cache_dir, yt_mode=False):
    os.makedirs(cache_dir, exist_ok=True)
    tag = "yt" if yt_mode else "fb"
    hook_wav = os.path.join(cache_dir, f"hook_spoken_{tag}.wav")
    if os.path.exists(hook_wav):
        wv, sr = sf.read(hook_wav)
        return wv, sr

    va_name, vb_name, vw = ("am_onyx", "bm_lewis", 0.54) if yt_mode else (VOICE_A, VOICE_B, VOICE_W)
    from kokoro_onnx import Kokoro
    k = Kokoro("/root/kokoro/kokoro-v1.0.onnx", "/root/kokoro/voices-v1.0.bin")
    va = k.get_voice_style(va_name)
    vb = k.get_voice_style(vb_name)
    blend = va * vw + vb * (1.0 - vw)

    ref_text = "Look, I checked my calendar twice just to be polite, even though every single square has been blank since Tuesday."
    ref_wv, ref_sr = k.create(ref_text, voice=blend, speed=0.99, lang="en-us")
    ref_path = os.path.join(cache_dir, f"ref_{tag}.wav")
    sf.write(ref_path, ref_wv, ref_sr)

    wv = None
    sr = 24000
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "money-map-receipt-engine"))
        from rc_tts import try_load_chatterbox
        cb = try_load_chatterbox()
        if cb is not None:
            wav_t = cb.generate(HOOK_TEXT, audio_prompt_path=ref_path)
            wv = wav_t.squeeze().cpu().numpy().astype(np.float32)
            sr = cb.sr
            print(f"[schedule] Chatterbox Turbo hook generated ({len(wv)/sr:.2f}s)", flush=True)
    except Exception as ex:
        print(f"[schedule] Chatterbox fallback: {ex}", flush=True)

    if wv is None:
        wv, sr = k.create(HOOK_TEXT, voice=blend, speed=1.01, lang="en-us")
        print(f"[schedule] Kokoro blend hook generated ({len(wv)/sr:.2f}s)", flush=True)

    wv = trim_silence(np.asarray(wv, dtype=np.float64), sr)
    peak = np.max(np.abs(wv))
    if peak > 0:
        wv = wv / peak * 0.92
    sf.write(hook_wav, wv, sr)
    return wv, sr


def buzz_ping():
    n = int(SR * 0.24)
    t = np.arange(n) / SR
    buzz = np.sin(2 * np.pi * 165 * t) * (t < 0.14) * 0.35
    tp = np.maximum(0, t - 0.08)
    ping = (t >= 0.08) * (np.sin(2 * np.pi * 1318.5 * tp) + 0.5 * np.sin(2 * np.pi * 1760 * tp)) * np.exp(-tp / 0.045) * 0.30
    return buzz + ping


def page_flip():
    n = int(SR * 0.12)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    b, a = butter(2, [900 / (SR / 2.0), 4200 / (SR / 2.0)], "band")
    return lfilter(b, a, noise) * np.sin(np.pi * t / 0.12) * 0.34


def key_tap():
    n = int(SR * 0.03)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 1450 * t) * np.exp(-t / 0.007) * 0.24


def send_swoosh():
    n = int(SR * 0.16)
    t = np.arange(n) / SR
    f = 420 + 1350 * (t / 0.16)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.06) * 0.28


def pizz(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = np.sin(2 * np.pi * f * t) + 0.32 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.06)
    return s * np.minimum(1.0, t / 0.004) * np.exp(-t / 0.16) * vel * 0.16


def woodblock(vel=1.0):
    n = int(SR * 0.05)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 780 * t) * np.exp(-t / 0.014) * vel * 0.20


def build_audio(out_wav, yt_mode=False):
    music = np.zeros(N, dtype=np.float64)
    sfx = np.zeros(N, dtype=np.float64)

    # Playful G major groove: G -> Em -> C -> D
    prog = [
        (43, [55, 59, 62, 67]),
        (40, [52, 55, 59, 64]),
        (36, [48, 52, 55, 60]),
        (38, [50, 54, 57, 62]),
    ]
    bars = int(DUR / BAR) + 1
    for bar in range(bars):
        t0 = bar * BAR
        if t0 >= DUR:
            break
        bass, notes = prog[bar % 4]
        for b in range(4):
            bt = t0 + b * BEAT
            if bt >= DUR:
                break
            if b in (0, 2):
                place(music, pizz(bass, BEAT * 0.8, 0.9), bt, 1.0)
            else:
                place(music, woodblock(0.85), bt, 1.0)
            place(music, pizz(notes[b], BEAT * 0.55, 0.75), bt, 0.9)
            place(music, pizz(notes[(b + 2) % 4] + 12, BEAT * 0.4, 0.45), bt + BEAT * 0.5, 0.75)

    # Frame-0 buzz + text ping
    place(sfx, buzz_ping(), 0.01, 1.0)
    # Typing taps
    for tt in [2.9, 3.1, 3.3, 3.5, 3.7, 13.9, 14.1, 14.3, 14.5, 14.7]:
        place(sfx, key_tap(), tt, 1.0)
    place(sfx, send_swoosh(), 3.9, 1.0)
    # Page flips for MON..FRI
    for pt in [4.5, 6.25, 7.0, 7.85, 8.65, 11.7]:
        place(sfx, page_flip(), pt, 1.0)
    place(sfx, send_swoosh(), 15.0, 1.0)
    place(sfx, buzz_ping(), 16.0, 0.85)

    cache_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vo_cache")
    vo_wv, vo_sr = gen_spoken_hook(cache_dir, yt_mode=yt_mode)
    if vo_sr != SR:
        vo_44 = resample_poly(vo_wv, SR, vo_sr)
    else:
        vo_44 = vo_wv

    vo_start = 0.16
    vo_dur = len(vo_44) / SR
    duck = np.ones(N, dtype=np.float64)
    i1 = min(N, int((vo_start + vo_dur + 0.15) * SR))
    duck[:i1] = 0.22
    fade_end = min(N, i1 + int(0.25 * SR))
    if fade_end > i1:
        duck[i1:fade_end] = np.linspace(0.22, 1.0, fade_end - i1)

    vo_buf = np.zeros(N, dtype=np.float64)
    place(vo_buf, vo_44, vo_start, 0.92)

    mix_buf = music * duck * 0.72 + sfx * 0.85 + vo_buf * 1.15
    peak = np.max(np.abs(mix_buf))
    if peak > 0:
        mix_buf = mix_buf / peak * 0.90
    sf.write(out_wav, mix_buf, SR)
    return vo_dur
