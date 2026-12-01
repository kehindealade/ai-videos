import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter

SR = 44100
DUR = 35.0
N = int(round(SR * DUR))
BPM = 100.0
BEAT = 60.0 / BPM
BAR = BEAT * 4
rng = np.random.default_rng(20261208)


def nf(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def place(buf, sig, t, g=1.0):
    i = int(round(t * SR))
    if i < 0 or i >= N:
        return
    j = min(N, i + len(sig))
    buf[i:j] += sig[: j - i] * g


def guitar(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = (
        np.sin(2 * np.pi * f * t)
        + 0.45 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.16)
        + 0.20 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.08)
    )
    env = np.minimum(1.0, t / 0.004) * np.exp(-t / 0.45)
    return s * env * vel * 0.14


def bass_note(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    env = np.minimum(1.0, t / 0.008) * np.exp(-t / 0.35)
    return s * env * vel * 0.20


def woodblock(vel=1.0):
    n = int(SR * 0.06)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 920 * t) * np.exp(-t / 0.012) * vel * 0.15


def cash_ding():
    n = int(SR * 0.45)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 1568 * t) + 0.5 * np.sin(2 * np.pi * 2352 * t)
    return s * np.exp(-t / 0.15) * 0.18


def build_audio(out_wav):
    buf = np.zeros(N, dtype=np.float64)
    # Fmaj7 -> G6 -> Em7 -> Am7 bossa groove
    prog = [
        (41, [57, 60, 64, 69]),
        (43, [59, 62, 64, 67]),
        (40, [55, 59, 62, 67]),
        (45, [57, 60, 64, 67]),
    ]
    bars = int(DUR / BAR) + 1
    for bar in range(bars):
        t0 = bar * BAR
        if t0 >= DUR:
            break
        b_midi, ch = prog[bar % 4]
        place(buf, bass_note(b_midi, BEAT * 1.5, 0.9), t0, 1.0)
        place(buf, bass_note(b_midi + 7, BEAT * 1.0, 0.7), t0 + BEAT * 2.5, 1.0)
        for off, g_vel in [(0.0, 0.9), (0.75, 0.7), (1.5, 0.8), (2.5, 0.85), (3.25, 0.7)]:
            bt = t0 + off * BEAT
            if bt >= DUR:
                break
            for n in ch:
                place(buf, guitar(n, BEAT * 0.7, g_vel), bt, 0.8)
            place(buf, woodblock(0.7), bt, 1.0)

    place(buf, woodblock(1.2), 0.1, 1.0)
    place(buf, woodblock(1.2), 8.2, 1.0)
    place(buf, cash_ding(), 21.3, 1.0)

    peak = np.max(np.abs(buf))
    if peak > 0:
        buf = buf / peak * 0.85
    sf.write(out_wav, buf, SR)
