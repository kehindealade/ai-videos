import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter

SR = 44100
DUR = 35.0
N = int(round(SR * DUR))
BPM = 114.0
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


def synth_brass(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = (
        0.6 * np.sin(2 * np.pi * f * t)
        + 0.3 * np.sin(2 * np.pi * 2 * f * t)
        + 0.15 * np.sin(2 * np.pi * 3 * f * t)
    )
    env = np.minimum(1.0, t / 0.015) * np.exp(-t / 0.35)
    return s * env * vel * 0.14


def bass_punch(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    env = np.minimum(1.0, t / 0.005) * np.exp(-t / 0.22)
    return s * env * vel * 0.22


def flap_click():
    n = int(SR * 0.035)
    t = np.arange(n) / SR
    return rng.normal(0, 1, n) * np.exp(-t / 0.007) * 0.18


def hat():
    n = int(SR * 0.04)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    b, a = butter(2, 5000 / (SR / 2.0), "high")
    return lfilter(b, a, noise) * np.exp(-t / 0.01) * 0.10


def build_audio(out_wav):
    buf = np.zeros(N, dtype=np.float64)
    # Dm -> Bb -> C -> A7 energetic explainer pulse
    prog = [
        (38, [62, 65, 69]),
        (46, [58, 62, 65]),
        (48, [60, 64, 67]),
        (45, [57, 61, 64]),
    ]
    bars = int(DUR / BAR) + 1
    for bar in range(bars):
        t0 = bar * BAR
        if t0 >= DUR:
            break
        b_midi, ch = prog[bar % 4]
        for b in range(4):
            bt = t0 + b * BEAT
            if bt >= DUR:
                break
            place(buf, bass_punch(b_midi, BEAT * 0.6, 0.9), bt, 1.0)
            place(buf, hat(), bt + BEAT * 0.5, 1.0)
            if b in (0, 2):
                for n in ch:
                    place(buf, synth_brass(n, BEAT * 0.5, 0.75), bt, 0.85)

    for st in [0.1, 3.1, 9.1, 15.1, 21.1, 28.1]:
        place(buf, flap_click(), st, 1.0)

    peak = np.max(np.abs(buf))
    if peak > 0:
        buf = buf / peak * 0.85
    sf.write(out_wav, buf, SR)
