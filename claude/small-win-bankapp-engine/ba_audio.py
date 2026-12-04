"""Audio + Chatterbox Turbo spoken hook for Small Win Films Ep 6: Checking Bank App (22.0s)."""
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
BPM = 116.0
BEAT = 60.0 / BPM
BAR = BEAT * 4
rng = np.random.default_rng(20261209)

HOOK_TEXT = "Why do I squint like it'll lower the balance?"
VOICE_A = "af_heart"
VOICE_B = "af_sky"
VOICE_W = 0.44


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

    va_name, vb_name, vw = ("af_kore", "af_sarah", 0.46) if yt_mode else (VOICE_A, VOICE_B, VOICE_W)
    from kokoro_onnx import Kokoro
    k = Kokoro("/root/kokoro/kokoro-v1.0.onnx", "/root/kokoro/voices-v1.0.bin")
    va = k.get_voice_style(va_name)
    vb = k.get_voice_style(vb_name)
    blend = va * vw + vb * (1.0 - vw)

    ref_text = "Honestly, every time I open my banking app on a Thursday night, I brace myself like I'm defusing a bomb."
    ref_wv, ref_sr = k.create(ref_text, voice=blend, speed=0.98, lang="en-us")
    ref_path = os.path.join(cache_dir, f"ref_{tag}.wav")
    sf.write(ref_path, ref_wv, ref_sr)

    # Try Chatterbox Turbo first (Rule 7 default), fallback to Kokoro blend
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
            print(f"[bankapp] Chatterbox Turbo hook generated ({len(wv)/sr:.2f}s)", flush=True)
    except Exception as ex:
        print(f"[bankapp] Chatterbox fallback: {ex}", flush=True)

    if wv is None:
        wv, sr = k.create(HOOK_TEXT, voice=blend, speed=1.01, lang="en-us")
        print(f"[bankapp] Kokoro blend hook generated ({len(wv)/sr:.2f}s)", flush=True)

    wv = trim_silence(np.asarray(wv, dtype=np.float64), sr)
    peak = np.max(np.abs(wv))
    if peak > 0:
        wv = wv / peak * 0.92
    sf.write(hook_wav, wv, sr)
    return wv, sr


def faceid_chime():
    n = int(SR * 0.22)
    t = np.arange(n) / SR
    s1 = np.sin(2 * np.pi * 1046.5 * t) * np.exp(-t / 0.05)
    t2 = np.maximum(0, t - 0.07)
    s2 = (t >= 0.07) * np.sin(2 * np.pi * 1568.0 * t2) * np.exp(-t2 / 0.06)
    return (s1 + s2) * 0.36


def ecg_beep(freq=1320.0):
    n = int(SR * 0.075)
    t = np.arange(n) / SR
    env = np.minimum(1.0, t / 0.004) * np.exp(-t / 0.025)
    return np.sin(2 * np.pi * freq * t) * env * 0.22


def brick_slam():
    n = int(SR * 0.24)
    t = np.arange(n) / SR
    f = 150.0 * np.exp(-t / 0.06) + 42.0
    thud = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.07)
    click = rng.normal(0, 1, n) * np.exp(-t / 0.012) * 0.35
    return (thud * 0.55 + click) * 0.85


def relief_chime():
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 523.25 * t) + 0.7 * np.sin(2 * np.pi * 659.25 * t) + 0.6 * np.sin(2 * np.pi * 783.99 * t))
    return s * np.minimum(1.0, t / 0.01) * np.exp(-t / 0.14) * 0.16


def lock_click():
    n = int(SR * 0.06)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1800 * t) + rng.normal(0, 0.4, n)) * np.exp(-t / 0.008) * 0.32


def rhodes(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = np.sin(2 * np.pi * f * t) + 0.28 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.12)
    env = np.minimum(1.0, t / 0.008) * np.exp(-t / 0.38)
    return s * env * vel * 0.12


def sub_bass(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = np.sin(2 * np.pi * f * t) + 0.22 * np.sin(2 * np.pi * 2 * f * t)
    env = np.minimum(1.0, t / 0.01) * np.exp(-t / 0.30)
    return s * env * vel * 0.20


def kick():
    n = int(SR * 0.14)
    t = np.arange(n) / SR
    f = 130.0 * np.exp(-t / 0.032) + 46.0
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.045) * 0.30


def hat():
    n = int(SR * 0.045)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    b, a = butter(2, 6500 / (SR / 2.0), "high")
    return lfilter(b, a, noise) * np.exp(-t / 0.012) * 0.10


def build_audio(out_wav, yt_mode=False):
    music = np.zeros(N, dtype=np.float64)
    sfx = np.zeros(N, dtype=np.float64)

    # Midnight tension groove: Fm -> Db -> Ab -> Eb
    prog = [
        (41, [53, 56, 60, 65]),
        (37, [49, 53, 56, 61]),
        (44, [56, 60, 63, 68]),
        (39, [51, 55, 58, 63]),
    ]
    bars = int(DUR / BAR) + 1
    for bar in range(bars):
        t0 = bar * BAR
        if t0 >= DUR:
            break
        bass, chord = prog[bar % 4]
        for b in range(4):
            bt = t0 + b * BEAT
            if bt >= DUR:
                break
            if b in (0, 2):
                place(music, kick(), bt, 0.9)
                place(music, sub_bass(bass, BEAT * 0.9, 0.9), bt, 1.0)
            place(music, hat(), bt + BEAT * 0.5, 0.85)
            for note in chord:
                place(music, rhodes(note, BEAT * 0.95, 0.55), bt, 0.8)

    # Frame-0 audio hit (zero opening silence!)
    place(sfx, faceid_chime(), 0.01, 1.0)
    # Rising ECG beeps
    for bt, fr in [(2.6, 1180), (3.4, 1240), (4.4, 1340), (5.0, 1420), (5.5, 1520), (8.4, 1650), (9.0, 1740), (9.5, 1820)]:
        place(sfx, ecg_beep(fr), bt, 1.0)
    # Relief chime at $41.80
    place(sfx, relief_chime(), 6.3, 1.0)
    # Three pending charge bricks slamming down
    place(sfx, brick_slam(), 10.25, 1.0)
    place(sfx, brick_slam(), 12.05, 1.0)
    place(sfx, brick_slam(), 13.85, 1.1)
    # Phone face-down lock click
    place(sfx, lock_click(), 16.0, 1.0)
    place(sfx, brick_slam(), 16.1, 0.55)

    # Spoken hook (Chatterbox Turbo) at t=0.18s
    cache_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vo_cache")
    vo_wv, vo_sr = gen_spoken_hook(cache_dir, yt_mode=yt_mode)
    if vo_sr != SR:
        vo_44 = resample_poly(vo_wv, SR, vo_sr)
    else:
        vo_44 = vo_wv

    vo_start = 0.16
    vo_dur = len(vo_44) / SR
    # Duck music sharply under the spoken hook
    duck = np.ones(N, dtype=np.float64)
    i0 = int(0.0 * SR)
    i1 = min(N, int((vo_start + vo_dur + 0.15) * SR))
    duck[i0:i1] = 0.22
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
