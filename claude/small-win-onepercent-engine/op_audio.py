"""Music + Loud SFX Control (NO voice) for Small Win Films Ep 8: Phone at 1% For 45 Minutes (22.0s)."""
import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter

SR = 44100
DUR = 22.0
N = int(round(SR * DUR))
BPM = 128.0
BEAT = 60.0 / BPM
BAR = BEAT * 4
rng = np.random.default_rng(20261211)


def nf(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def place(buf, sig, t, g=1.0):
    i = int(round(t * SR))
    if i < 0 or i >= N:
        return
    j = min(N, i + len(sig))
    buf[i:j] += sig[: j - i] * g


def low_battery_alert():
    n = int(SR * 0.30)
    t = np.arange(n) / SR
    b1 = (t < 0.09) * np.sin(2 * np.pi * 880 * t) * np.exp(-t / 0.04)
    t2 = np.maximum(0, t - 0.12)
    b2 = (t >= 0.12) * np.sin(2 * np.pi * 660 * t2) * np.exp(-t2 / 0.06)
    return (b1 + b2) * 0.42


def tick_click(vel=1.0):
    n = int(SR * 0.03)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2400 * t) + 0.3 * rng.normal(0, 1, n)) * np.exp(-t / 0.006) * vel * 0.24


def plug_click():
    n = int(SR * 0.08)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1650 * t) + 0.6 * rng.normal(0, 1, n)) * np.exp(-t / 0.012) * 0.45


def power_down_droop():
    n = int(SR * 0.85)
    t = np.arange(n) / SR
    f = 620.0 * np.exp(-t / 0.22) + 55.0
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return s * np.exp(-t / 0.40) * 0.48


def synth_pulse(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2 * f * t) + 0.18 * np.sin(2 * np.pi * 3 * f * t)
    env = np.minimum(1.0, t / 0.005) * np.exp(-t / 0.16)
    return s * env * vel * 0.16


def kick():
    n = int(SR * 0.13)
    t = np.arange(n) / SR
    f = 145 * np.exp(-t / 0.028) + 48
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.042) * 0.34


def build_audio(out_wav):
    buf = np.zeros(N, dtype=np.float64)

    # Intense ticking-clock synth pulse (0.0 to 15.6s), stops dead on plug-in!
    prog = [
        (45, [57, 60, 64, 69]),
        (41, [53, 57, 60, 65]),
        (43, [55, 59, 62, 67]),
        (40, [52, 55, 59, 64]),
    ]
    bars = int(15.6 / BAR) + 1
    for bar in range(bars):
        t0 = bar * BAR
        if t0 >= 15.6:
            break
        bass, notes = prog[bar % 4]
        intensity = 0.72 + 0.32 * min(1.0, t0 / 12.0)
        for b in range(4):
            bt = t0 + b * BEAT
            if bt >= 15.6:
                break
            place(buf, kick(), bt, intensity)
            place(buf, synth_pulse(bass, BEAT * 0.7, intensity), bt, 1.0)
            place(buf, tick_click(intensity), bt, 0.9)
            place(buf, tick_click(intensity * 0.65), bt + BEAT * 0.5, 0.85)
            place(buf, synth_pulse(notes[b], BEAT * 0.45, intensity * 0.7), bt + BEAT * 0.5, 0.85)

    # Frame-0 low-battery warning hit (zero opening silence!)
    place(buf, low_battery_alert(), 0.01, 1.0)
    place(buf, low_battery_alert(), 4.3, 0.65)
    place(buf, low_battery_alert(), 8.3, 0.75)

    # USB-C plug-in click at 15.6s -> instant power-down droop!
    place(buf, plug_click(), 15.6, 1.0)
    place(buf, power_down_droop(), 15.75, 1.0)

    # Comedic dead-pan stinger at 18.0s and end card beat at 20.0s
    place(buf, synth_pulse(45, 0.6, 0.9), 18.0, 1.0)
    place(buf, synth_pulse(52, 0.6, 0.8), 18.0, 1.0)
    place(buf, synth_pulse(48, 0.5, 0.75), 18.4, 1.0)
    place(buf, low_battery_alert(), 20.1, 0.8)

    peak = np.max(np.abs(buf))
    if peak > 0:
        buf = buf / peak * 0.90
    sf.write(out_wav, buf, SR)
