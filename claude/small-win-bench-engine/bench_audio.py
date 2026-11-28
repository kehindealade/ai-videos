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


def guitar(f, dur, amp=0.14):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * 2.6)
    y = (np.sin(2 * math.pi * f * t) + 0.5 * np.sin(4 * math.pi * f * t) * np.exp(-t * 3.5) + 0.2 * np.sin(6 * math.pi * f * t) * np.exp(-t * 6.0)) * env
    return y * amp


def thud(amp=0.28):
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    f = 110 * np.exp(-t * 16) + 40
    return np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 20) * amp


def ratchet(amp=0.14):
    n = int(0.18 * SR)
    out = np.zeros(n)
    for k in range(5):
        i = int(k * 0.032 * SR)
        m = min(int(0.015 * SR), n - i)
        if m > 0:
            t = np.arange(m) / SR
            out[i:i + m] += hp(np.random.randn(m), 2200) * np.exp(-t * 220) * amp
    return out


def chime(f=659.25, dur=1.0, amp=0.18):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(1.0, t / 0.01) * np.exp(-t * 3.2)
    return (np.sin(2 * math.pi * f * t) + 0.35 * np.sin(2 * math.pi * f * 1.5 * t)) * env * amp


def add(buf, sig, t0):
    i = int(t0 * SR)
    if i < 0 or i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[:j - i]


def build(out_wav):
    np.random.seed(7)
    dur = 33.0
    buf = np.zeros(int(dur * SR), dtype=np.float64)

    # Gentle rain bed (first 20s)
    rain_n = int(20.0 * SR)
    rain = lp(hp(np.random.randn(rain_n), 900), 4200) * 0.035
    rain[-int(1.5 * SR):] *= np.linspace(1.0, 0.0, int(1.5 * SR))
    buf[:rain_n] += rain

    # Acoustic guitar arpeggio (G - Em - C - D at 80 bpm, 3s per bar)
    prog = [
        [196.00, 246.94, 293.66, 392.00],
        [164.81, 246.94, 329.63, 392.00],
        [130.81, 196.00, 261.63, 329.63],
        [146.83, 220.00, 293.66, 369.99],
    ]
    for bar in range(11):
        ch = prog[bar % 4]
        for idx, f in enumerate(ch):
            add(buf, guitar(f, 1.4, 0.095), bar * 3.0 + idx * 0.75)

    # Frame 1 heavy toolbox thud
    add(buf, thud(0.32), 0.03)
    # Wrench ratchets during fix (8.0 to 15.0)
    for tr in [8.4, 9.8, 11.4, 13.0, 14.2]:
        add(buf, ratchet(0.16), tr)

    # Morning warm chime at 20.5 ("06:45 AM") and 27.0 (end card)
    add(buf, chime(587.33, 1.0, 0.16), 20.5)
    add(buf, chime(783.99, 1.1, 0.18), 22.8)
    add(buf, chime(523.25, 1.2, 0.14), 27.0)

    buf = np.tanh(buf * 0.9) * 0.85
    sf.write(out_wav, buf, SR)


if __name__ == "__main__":
    import sys
    build(sys.argv[1])
