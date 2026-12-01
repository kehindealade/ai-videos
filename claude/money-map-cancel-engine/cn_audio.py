import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter

SR = 44100
DUR = 35.0
N = int(round(SR * DUR))
BPM = 116.0
BEAT = 60.0 / BPM
BAR = BEAT * 4
rng = np.random.default_rng(20261209)


def nf(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def place(buf, sig, t, g=1.0):
    i = int(round(t * SR))
    if i < 0 or i >= N:
        return
    j = min(N, i + len(sig))
    buf[i:j] += sig[: j - i] * g


def marimba(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.03)
    env = np.minimum(1.0, t / 0.003) * np.exp(-t / 0.24)
    return s * env * vel * 0.16


def pizz(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.05)
    env = np.minimum(1.0, t / 0.004) * np.exp(-t / 0.14)
    return s * env * vel * 0.18


def mouse_click():
    n = int(SR * 0.03)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 1650 * t) * np.exp(-t / 0.006) * 0.22


def build_audio(out_wav):
    buf = np.zeros(N, dtype=np.float64)
    # Em -> C -> G -> D clockwork groove
    prog = [
        (40, [64, 67, 71, 76]),
        (48, [60, 64, 67, 72]),
        (43, [62, 67, 71, 74]),
        (50, [62, 66, 69, 74]),
    ]
    bars = int(DUR / BAR) + 1
    for bar in range(bars):
        t0 = bar * BAR
        if t0 >= DUR:
            break
        b_midi, notes = prog[bar % 4]
        for b in range(4):
            bt = t0 + b * BEAT
            if bt >= DUR:
                break
            place(buf, pizz(b_midi, BEAT * 0.7, 0.85), bt, 1.0)
            place(buf, marimba(notes[b], BEAT * 0.5, 0.85), bt, 1.0)
            place(buf, marimba(notes[(b + 2) % 4], BEAT * 0.3, 0.55), bt + BEAT * 0.5, 0.8)

    for st in [0.8, 3.8, 6.2, 8.2, 10.2, 12.2, 14.2, 16.5, 19.2, 21.5]:
        place(buf, mouse_click(), st, 1.0)

    peak = np.max(np.abs(buf))
    if peak > 0:
        buf = buf / peak * 0.85
    sf.write(out_wav, buf, SR)
