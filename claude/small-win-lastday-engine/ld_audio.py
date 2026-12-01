import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter

SR = 44100
DUR = 42.86
N = int(round(SR * DUR))
BPM = 84.0
BEAT = 60.0 / BPM
BAR = BEAT * 4
rng = np.random.default_rng(20261206)


def nf(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def place(buf, sig, t, g=1.0):
    i = int(round(t * SR))
    if i < 0 or i >= N:
        return
    j = min(N, i + len(sig))
    buf[i:j] += sig[: j - i] * g


def lp(x, f):
    b, a = butter(2, f / (SR / 2.0), "low")
    return lfilter(b, a, x)


def vibe(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    trem = 1.0 + 0.08 * np.sin(2 * np.pi * 5.2 * t)
    s = (
        np.sin(2 * np.pi * f * t)
        + 0.30 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.12)
    ) * trem
    env = np.minimum(1.0, t / 0.005) * np.exp(-t / 1.1) * np.minimum(1.0, (dur - t) / 0.03)
    return s * env * vel * 0.14


def string_pad(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = (
        0.5 * np.sin(2 * np.pi * f * t)
        + 0.3 * np.sin(2 * np.pi * (f * 1.003) * t)
        + 0.2 * np.sin(2 * np.pi * (f * 0.997) * t)
    )
    env = np.minimum(1.0, t / 0.35) * np.minimum(1.0, (dur - t) / 0.35)
    return lp(s, 1400) * env * vel * 0.09


def kick(vel=1.0):
    n = int(SR * 0.18)
    t = np.arange(n) / SR
    f = 48 + 80 * np.exp(-t / 0.035)
    return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.07) * vel * 0.28


def beep_err():
    n = int(SR * 0.26)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 340 * t) + 0.4 * np.sin(2 * np.pi * 510 * t)
    env = np.minimum(1.0, t / 0.005) * np.exp(-t / 0.12)
    return s * env * 0.20


def beep_ok(pitch_mul=1.0):
    n = int(SR * 0.16)
    t = np.arange(n) / SR
    f = 880 * pitch_mul
    s = np.sin(2 * np.pi * f * t)
    env = np.minimum(1.0, t / 0.004) * np.exp(-t / 0.06)
    return s * env * 0.16


def tape_rip():
    n = int(SR * 0.22)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    b, a = butter(2, [1200 / (SR / 2.0), 4200 / (SR / 2.0)], "band")
    s = lfilter(b, a, noise)
    return s * np.exp(-t / 0.07) * 0.14


def lights_clunk():
    n = int(SR * 0.12)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 120 * t) * np.exp(-t / 0.03) + rng.normal(0, 0.2, n) * np.exp(-t / 0.02)
    return s * 0.26


def build_audio(out_wav):
    buf = np.zeros(N, dtype=np.float64)

    # Eb major progression: Eb(63) -> Bb(58) -> Cm(60) -> Ab(56)
    chords = [
        (51, [63, 67, 70]),
        (46, [58, 62, 65]),
        (48, [60, 63, 67]),
        (44, [56, 60, 63]),
    ]

    for bar in range(15):
        t0 = bar * BAR
        # Near silence in empty corridor (bars 7, 8, 9 = ~20s to ~28.5s)
        if 7 <= bar <= 9:
            # Subtle distant clock tick
            for b in range(4):
                place(buf, beep_ok(0.55), t0 + b * BEAT, 0.18)
            continue

        bass, tri = chords[bar % 4]
        gain = 1.15 if bar >= 10 else 0.85
        for n in tri:
            place(buf, string_pad(n, BAR, 0.9), t0, gain)
        place(buf, vibe(bass, BEAT * 2, 0.9), t0, gain)
        for b in range(4):
            place(buf, vibe(tri[b % len(tri)] + 12, BEAT * 1.4, 0.7), t0 + b * BEAT, gain)
            if b in (0, 2) and bar >= 1:
                place(buf, kick(0.75 if bar < 10 else 1.0), t0 + b * BEAT, 1.0)

    # SFX cues matching story beats
    place(buf, beep_err(), 0.08, 1.0)
    place(buf, beep_ok(0.95), 3.10, 1.0)
    for i, st in enumerate([5.2, 6.6, 8.0, 9.4, 10.8]):
        place(buf, beep_ok(1.0 + i * 0.08), st, 1.0)
    place(buf, tape_rip(), 13.5, 1.0)
    place(buf, tape_rip(), 16.0, 0.9)
    place(buf, beep_err(), 25.4, 1.0)
    place(buf, lights_clunk(), 29.05, 1.0)
    # Cheer / warm swell chord at 29.3
    for n in [63, 67, 70, 75, 79]:
        place(buf, string_pad(n, 4.0, 1.0), 29.2, 1.2)
    place(buf, beep_err(), 42.60, 0.7)

    peak = np.max(np.abs(buf))
    if peak > 0:
        buf = buf / peak * 0.85
    sf.write(out_wav, buf, SR)
