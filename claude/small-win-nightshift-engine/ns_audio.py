"""Original procedural Rhodes electric piano + warm sub-bass + punch-clock score for Film 10."""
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


def sfx_punch_clack():
    """Crisp mechanical time-clock stamp + chime at frame 0 (Hard Rule 17)."""
    dur = 0.36
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(77)
    click = rng.normal(0, 1, len(t)) * np.exp(-t * 55.0) * 0.45
    bell = (np.sin(2 * math.pi * 880 * t) + 0.35 * np.sin(2 * math.pi * 1760 * t)) * np.exp(-t * 10.0) * 0.28
    return (click + bell).astype(np.float32)


def rhodes_chord(freqs, dur):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.minimum(1.0, t / 0.015) * np.exp(-t * 2.2)
    trem = 0.88 + 0.12 * np.sin(2 * math.pi * 4.5 * t)
    sig = np.zeros_like(t)
    for f in freqs:
        # Warm fundamental + soft tine bell attack
        sig += (0.72 * np.sin(2 * math.pi * f * t) + 0.18 * np.sin(2 * math.pi * f * 2.0 * t) * np.exp(-t * 6.0))
    return (sig / max(1, len(freqs)) * env * trem * 0.32).astype(np.float32)


def synth_score(total_dur, out_wav, is_short=False):
    n = int(total_dur * SR)
    buf = np.zeros(n, dtype=np.float32)
    bpm = 84.0 if not is_short else 96.0
    beat = 60.0 / bpm
    bar = beat * 4.0

    # D minor -> Bbmaj7 -> Fmaj7 -> Csus4 (resolves warmly at sunrise)
    chords = [
        (146.83, 220.00, 261.63, 329.63),  # Dm9
        (116.54, 174.61, 220.00, 293.66),  # Bbmaj7
        (174.61, 220.00, 261.63, 329.63),  # Fmaj7
        (130.81, 196.00, 261.63, 293.66),  # Csus4
    ]
    n_bars = int(total_dur / bar) + 1
    for b in range(n_bars):
        tb = b * bar
        ch = chords[b % 4]
        add_at(buf, rhodes_chord(ch, bar * 0.96), tb)
        # Warm sub-bass root pulse on beats 1 and 3
        for off in (0.0, beat * 2.0):
            bd = beat * 1.4
            bt = np.linspace(0, bd, int(SR * bd), endpoint=False)
            bass = np.sin(2 * math.pi * (ch[0] * 0.5) * bt) * np.exp(-bt * 2.6)
            add_at(buf, (bass * 0.22).astype(np.float32), tb + off)
        # Soft sunrise shimmer chime in final third
        if tb > total_dur * 0.62:
            ct = np.linspace(0, 0.7, int(SR * 0.7), endpoint=False)
            chime = np.sin(2 * math.pi * (ch[3] * 2.0) * ct) * np.exp(-ct * 5.0)
            add_at(buf, (chime * 0.14).astype(np.float32), tb + beat)

    # Frame-0 punch clock hit
    add_at(buf, sfx_punch_clack(), 0.0, gain=0.9)

    fo = min(int(1.2 * SR), n)
    buf[n - fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
    pk = float(np.max(np.abs(buf))) + 1e-9
    if pk > 0.90:
        buf *= (0.90 / pk)
    sf.write(out_wav, buf, SR)
    return out_wav
