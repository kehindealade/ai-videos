import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter

SR = 44100
DUR = 34.0
N = int(round(SR * DUR))
BPM = 108.0
BEAT = 60.0 / BPM
BAR = BEAT * 4
rng = np.random.default_rng(20261207)


def nf(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def place(buf, sig, t, g=1.0):
    i = int(round(t * SR))
    if i < 0 or i >= N:
        return
    j = min(N, i + len(sig))
    buf[i:j] += sig[: j - i] * g


def pizz(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.05)
    env = np.minimum(1.0, t / 0.004) * np.exp(-t / 0.14)
    return s * env * vel * 0.18


def marimba(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.03)
    env = np.minimum(1.0, t / 0.003) * np.exp(-t / 0.28)
    return s * env * vel * 0.15


def brush_snare(vel=1.0):
    n = int(SR * 0.09)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    b, a = butter(2, [1800 / (SR / 2.0), 6000 / (SR / 2.0)], "band")
    return lfilter(b, a, noise) * np.exp(-t / 0.025) * vel * 0.14


def phone_tap():
    n = int(SR * 0.04)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 1150 * t) * np.exp(-t / 0.008) * 0.20


def build_audio(out_wav):
    buf = np.zeros(N, dtype=np.float64)
    # C major quirky bounce: C(60), Am(57), F(53), G(55)
    prog = [
        (48, [60, 64, 67, 72]),
        (45, [57, 60, 64, 69]),
        (41, [53, 57, 60, 65]),
        (43, [55, 59, 62, 67]),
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
                place(buf, pizz(bass, BEAT * 0.8, 0.9), bt, 1.0)
            else:
                place(buf, brush_snare(0.8), bt, 1.0)
            place(buf, marimba(notes[b], BEAT * 0.6, 0.8), bt, 1.0)
            if b % 2 == 1:
                place(buf, pizz(notes[(b + 1) % 4] + 12, BEAT * 0.4, 0.6), bt + BEAT * 0.5, 0.8)

    for st in [0.1, 3.2, 8.2, 14.2, 20.2, 26.2]:
        place(buf, phone_tap(), st, 1.0)

    peak = np.max(np.abs(buf))
    if peak > 0:
        buf = buf / peak * 0.85
    sf.write(out_wav, buf, SR)
