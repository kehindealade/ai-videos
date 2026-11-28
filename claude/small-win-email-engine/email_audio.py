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


def rhodes(f, dur, amp=0.14):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1.0, t / 0.015) * np.exp(-t * 2.2)
    y = (np.sin(2 * math.pi * f * t) + 0.35 * np.sin(4 * math.pi * f * t) * np.exp(-t * 5.0)) * env
    return y * amp


def click(amp=0.16):
    n = int(0.035 * SR)
    t = np.arange(n) / SR
    noise = hp(np.random.randn(n), 1800) * np.exp(-t * 140)
    body = np.sin(2 * math.pi * 420 * t) * np.exp(-t * 120)
    return (noise * 0.7 + body * 0.3) * amp


def thud(amp=0.22):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    f = 130 * np.exp(-t * 18) + 45
    return np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 24) * amp


def tick(amp=0.07):
    n = int(0.025 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * math.pi * 1400 * t) * np.exp(-t * 180) * amp


def chime(f=880, dur=0.9, amp=0.22):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * 3.8)
    return (np.sin(2 * math.pi * f * t) + 0.4 * np.sin(2 * math.pi * f * 1.5 * t)) * env * amp


def add(buf, sig, t0):
    i = int(t0 * SR)
    if i >= len(buf) or i < 0:
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[:j - i]


def build(out_wav):
    np.random.seed(42)
    dur = 32.0
    buf = np.zeros(int(dur * SR), dtype=np.float64)

    # Warm Cmaj7 -> Am9 -> Fmaj7 -> G6 loop (8 bars at 60 bpm = 32s)
    chords = [
        [261.63, 329.63, 392.00, 493.88],
        [220.00, 261.63, 329.63, 392.00],
        [174.61, 220.00, 261.63, 329.63],
        [196.00, 246.94, 293.66, 329.63],
    ]
    for bar in range(8):
        ch = chords[bar % 4]
        t0 = bar * 4.0
        for idx, f in enumerate(ch):
            add(buf, rhodes(f, 3.8, 0.085), t0 + idx * 0.04)

    # Frame 1 backspace thud + delete
    add(buf, thud(0.26), 0.02)
    add(buf, click(0.18), 0.15)

    # Typing bursts across drafts 1..6 (2.5s to 18.0s)
    for t_burst in [2.6, 3.0, 3.4, 5.2, 5.6, 8.0, 8.3, 8.6, 10.5, 10.8, 13.5, 13.8, 14.2, 14.6, 16.5, 16.9]:
        add(buf, click(0.14), t_burst)

    # Backspace thuds on each deleted draft
    for td in [4.5, 6.8, 9.8, 12.4, 15.8]:
        add(buf, thud(0.20), td)

    # Clock ticks (7.0 to 13.0)
    for tt in np.arange(7.0, 13.0, 0.5):
        add(buf, tick(0.06), float(tt))

    # Send whoosh/click at 18.2
    add(buf, thud(0.18), 18.2)
    add(buf, chime(523.25, 0.4, 0.14), 18.25)

    # Reply notification chime at 21.5 ("I waited for the longer version.")
    add(buf, chime(880.0, 1.0, 0.24), 21.5)
    add(buf, chime(1174.66, 1.1, 0.18), 21.62)

    # End card gentle chime
    add(buf, chime(659.25, 1.2, 0.14), 26.0)

    buf = np.tanh(buf * 0.9) * 0.85
    sf.write(out_wav, buf, SR)


if __name__ == "__main__":
    import sys
    build(sys.argv[1])
