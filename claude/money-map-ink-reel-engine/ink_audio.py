import math
import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter

SR = 44100


def lp(x, fc):
    b, a = butter(2, min(0.95, fc / (SR * 0.5)), btype="low")
    return lfilter(b, a, x)


def hp(x, fc):
    b, a = butter(2, max(0.001, fc / (SR * 0.5)), btype="high")
    return lfilter(b, a, x)


def marimba(f, dur=0.45, amp=0.14):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1.0, t / 0.005) * np.exp(-t * 8.5)
    return (np.sin(2 * math.pi * f * t) + 0.3 * np.sin(8 * math.pi * f * t) * np.exp(-t * 20)) * env * amp


def bass(f, dur=0.48, amp=0.18):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1.0, t / 0.01) * np.exp(-t * 4.5)
    return lp(np.sin(2 * math.pi * f * t) + 0.35 * np.sin(4 * math.pi * f * t), 320) * env * amp


def kick(amp=0.25):
    n = int(0.14 * SR)
    t = np.arange(n) / SR
    f = 135 * np.exp(-t * 28) + 46
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18) * amp


def hat(amp=0.06):
    n = int(0.04 * SR)
    t = np.arange(n) / SR
    return hp(np.random.randn(n), 6000) * np.exp(-t * 140) * amp


def stamp(amp=0.28):
    n = int(0.15 * SR)
    t = np.arange(n) / SR
    f = 150 * np.exp(-t * 22) + 50
    return (np.sin(2 * math.pi * np.cumsum(f) / SR) * 0.7 + lp(np.random.randn(n), 900) * 0.3) * np.exp(-t * 22) * amp


def lock_clack(amp=0.20):
    n = int(0.07 * SR)
    t = np.arange(n) / SR
    return (hp(np.random.randn(n), 1500) * 0.6 + np.sin(2 * math.pi * 680 * t) * 0.4) * np.exp(-t * 80) * amp


def chime(f=784.0, dur=0.8, amp=0.18):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * 4.0)
    return (np.sin(2 * math.pi * f * t) + 0.4 * np.sin(2 * math.pi * f * 1.5 * t)) * env * amp


def add(buf, sig, t0):
    i = int(t0 * SR)
    if i < 0 or i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[:j - i]


def build(out_wav):
    np.random.seed(11)
    # 120 bpm -> 0.5s per beat, 70 beats = 35.0s exact loop
    dur = 35.0
    buf = np.zeros(int(dur * SR), dtype=np.float64)

    root_freqs = [130.81, 130.81, 146.83, 164.81, 174.61, 174.61, 196.00, 146.83]
    mel_notes = [523.25, 659.25, 783.99, 659.25, 587.33, 659.25, 783.99, 880.00]

    for beat in range(70):
        t0 = beat * 0.5
        if beat % 2 == 0:
            add(buf, kick(0.22), t0)
        add(buf, hat(0.055), t0 + 0.25)
        rf = root_freqs[(beat // 4) % len(root_freqs)]
        add(buf, bass(rf, 0.45, 0.16), t0)
        if beat >= 8:
            mf = mel_notes[beat % len(mel_notes)]
            add(buf, marimba(mf, 0.35, 0.11), t0)

    # Frame 1 box drop & -$50 stamp
    add(buf, stamp(0.30), 0.04)
    add(buf, stamp(0.24), 1.40)

    # Conveyor cartridge drops (9.0 to 15.5)
    for tc in [9.5, 10.5, 11.5, 12.5, 13.5, 14.5]:
        add(buf, chime(987.77, 0.22, 0.12), tc)

    # Chip lock bounce (17.5, 19.5, 21.0)
    for tl in [17.5, 19.5, 21.0]:
        add(buf, lock_clack(0.22), tl)

    # Payoff at 23.5 & end card at 29.0
    add(buf, stamp(0.26), 23.5)
    add(buf, chime(783.99, 0.9, 0.18), 29.0)

    buf = np.tanh(buf * 0.9) * 0.85
    sf.write(out_wav, buf, SR)


if __name__ == "__main__":
    import sys
    build(sys.argv[1])
