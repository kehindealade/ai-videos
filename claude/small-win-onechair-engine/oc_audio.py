"""Original procedural acoustic nylon guitar + glockenspiel score for 'The Apartment With One Chair'."""
import math
import numpy as np
import soundfile as sf

SR = 48000


def add_at(buf, sig, t_sec, gain=1.0):
    i0 = int(t_sec * SR)
    if i0 >= len(buf) or i0 < 0:
        return
    i1 = min(len(buf), i0 + len(sig))
    buf[i0:i1] += sig[: i1 - i0] * gain


def sfx_buzz():
    dur = 0.28
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    s = np.sin(2 * math.pi * 165 * t) * (0.5 + 0.5 * np.sin(2 * math.pi * 24 * t)) * np.exp(-t * 6.0)
    return (s * 0.35).astype(np.float32)


def sfx_glock(freq=1567.98):
    dur = 0.55
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    s = (np.sin(2 * math.pi * freq * t) + 0.25 * np.sin(2 * math.pi * freq * 2.756 * t)) * np.exp(-t * 6.5)
    return (s * 0.22).astype(np.float32)


def synth_score(total_dur, out_wav, is_short=False):
    n = int(total_dur * SR)
    buf = np.zeros(n, dtype=np.float32)
    bpm = 92.0 if not is_short else 102.0
    beat = 60.0 / bpm
    step = beat / 2.0

    # G major / Em warm acoustic progression: Em7 - Cmaj7 - G - Dsus4
    chords = [
        (164.81, 196.00, 246.94, 293.66),  # Em7
        (130.81, 196.00, 246.94, 329.63),  # Cmaj7
        (196.00, 246.94, 293.66, 392.00),  # G
        (146.83, 220.00, 293.66, 392.00),  # Dsus4
    ]
    n_steps = int(total_dur / step)
    for k in range(n_steps):
        tk = k * step
        bar = k // 8
        ch = chords[bar % 4]
        # Fingerpicked nylon guitar arpeggio
        gd = 0.42
        gt = np.linspace(0, gd, int(SR * gd), endpoint=False)
        f = ch[k % 4]
        g_sig = (0.65 * np.sin(2 * math.pi * f * gt) + 0.25 * np.sin(4 * math.pi * f * gt) + 0.10 * np.sin(6 * math.pi * f * gt)) * np.exp(-gt * 6.2)
        add_at(buf, (g_sig * 0.18).astype(np.float32), tk)

        # Bright glockenspiel sparkle on beat 1 of every second bar (or second half)
        if k % 8 == 0 and (tk > total_dur * 0.22):
            add_at(buf, sfx_glock(ch[3] * 4.0), tk, gain=0.65)

        # Warm bass root on beat 1
        if k % 8 == 0:
            bd = 0.85
            bt = np.linspace(0, bd, int(SR * bd), endpoint=False)
            bass = np.sin(2 * math.pi * (ch[0] * 0.5) * bt) * np.exp(-bt * 2.8)
            add_at(buf, (bass * 0.18).astype(np.float32), tk)

    # Frame-0 hit (Hard Rule 17)
    add_at(buf, sfx_buzz(), 0.0, gain=0.85)
    add_at(buf, sfx_glock(1174.66), 0.12, gain=0.75)

    fo = min(int(1.2 * SR), n)
    buf[n - fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
    pk = float(np.max(np.abs(buf))) + 1e-9
    if pk > 0.90:
        buf *= (0.90 / pk)
    sf.write(out_wav, buf, SR)
    return out_wav
