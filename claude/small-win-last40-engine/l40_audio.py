"""Original procedural score (plucked marimba, upright bass, rain, SFX) for 'The Last $40 Before Friday'."""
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


def sfx_click(freq=1400, dur=0.055):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.exp(-t * 80.0)
    return (np.sin(2 * math.pi * freq * t) * env * 0.35).astype(np.float32)


def sfx_beep():
    dur = 0.11
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.exp(-t * 14.0)
    return (np.sin(2 * math.pi * 2200 * t) * env * 0.28).astype(np.float32)


def sfx_thump():
    dur = 0.20
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = 135 * np.exp(-t * 16.0) + 44
    ph = 2 * math.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 16.0) * 0.55).astype(np.float32)


def sfx_hiss(dur=1.4):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(19)
    n = rng.standard_normal(len(t))
    # Simple high-pass feel via difference
    hp = np.diff(n, prepend=0.0)
    env = np.minimum(1.0, t / 0.15) * np.exp(-t * 1.4)
    return (hp * env * 0.12).astype(np.float32)


def sfx_payday_chime():
    dur = 0.85
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    notes = [(0.0, 523.25), (0.11, 659.25), (0.22, 783.99), (0.34, 1046.50)]
    out = np.zeros_like(t)
    for t0, f in notes:
        m = t >= t0
        ts = t[m] - t0
        out[m] += (np.sin(2 * math.pi * f * ts) + 0.25 * np.sin(4 * math.pi * f * ts)) * np.exp(-ts * 5.5) * 0.22
    return out.astype(np.float32)


def synth_score(total_dur, out_wav, is_short=False):
    n = int(total_dur * SR)
    buf = np.zeros(n, dtype=np.float32)
    bpm = 96.0 if not is_short else 104.0
    beat = 60.0 / bpm
    step = beat / 2.0

    # Minor tense progression Mon-Thu, resolving to warm C-major sunrise on Friday!
    minor_prog = [
        (110.00, 220.00, 261.63, 329.63),  # Am
        (87.31,  174.61, 220.00, 261.63),  # F
        (98.00,  196.00, 246.94, 293.66),  # G
        (82.41,  164.81, 196.00, 246.94),  # Em
    ]
    major_prog = [
        (130.81, 261.63, 329.63, 392.00),  # Cmaj
        (174.61, 261.63, 349.23, 440.00),  # Fmaj
        (196.00, 293.66, 392.00, 493.88),  # Gmaj
        (130.81, 261.63, 329.63, 493.88),  # Cmaj7
    ]
    sunrise_t = 145.0 if not is_short else 22.5
    rng = np.random.default_rng(40)

    n_steps = int(total_dur / step)
    for k in range(n_steps):
        tk = k * step
        bar = k // 8
        is_sun = tk >= sunrise_t
        ch = (major_prog if is_sun else minor_prog)[bar % 4]

        # Upright bass on beat 1 & 3
        if k % 4 == 0:
            bd = 0.45
            bt = np.linspace(0, bd, int(SR * bd), endpoint=False)
            bass = (np.sin(2 * math.pi * ch[0] * bt) + 0.35 * np.sin(4 * math.pi * ch[0] * bt)) * np.exp(-bt * 5.2)
            add_at(buf, (bass * 0.22).astype(np.float32), tk)

        # Plucked marimba pattern
        if (k % 2 == 0) or is_sun:
            md = 0.24
            mt = np.linspace(0, md, int(SR * md), endpoint=False)
            f = ch[1 + (k % 3)] * (2.0 if (is_sun and k % 4 == 2) else 1.0)
            mar = (np.sin(2 * math.pi * f * mt) + 0.18 * np.sin(6 * math.pi * f * mt)) * np.exp(-mt * 13.0)
            vol = 0.14 if is_sun else 0.11
            add_at(buf, (mar * vol).astype(np.float32), tk)

        # Soft brushed tick-tock percussion
        if k % 2 == 1:
            hd = 0.03
            ht = np.linspace(0, hd, int(SR * hd), endpoint=False)
            hat = rng.standard_normal(len(ht)) * np.exp(-ht * 130.0) * 0.045
            add_at(buf, hat.astype(np.float32), tk)

    # Frame-0 sound hit (Hard Rule 17: zero opening silence!)
    add_at(buf, sfx_thump(), 0.0, gain=0.85)
    add_at(buf, sfx_click(1700), 0.12, gain=0.75)

    if not is_short:
        # Synced story SFX for the 3-minute film
        add_at(buf, sfx_click(1600), 15.2, gain=0.65)     # Gas pump click
        add_at(buf, sfx_beep(), 46.5, gain=0.65)          # Grocery checkout beep
        add_at(buf, sfx_hiss(1.6), 86.0, gain=0.85)       # Thursday flat tire hiss
        add_at(buf, sfx_thump(), 106.0, gain=0.70)        # $0.40 balance drop
        add_at(buf, sfx_payday_chime(), 145.2, gain=0.95) # Friday 6:00 AM direct deposit chime
    else:
        # Synced SFX for 31s Short
        add_at(buf, sfx_click(1600), 4.5, gain=0.65)
        add_at(buf, sfx_beep(), 9.5, gain=0.65)
        add_at(buf, sfx_hiss(1.0), 14.5, gain=0.75)
        add_at(buf, sfx_thump(), 18.0, gain=0.70)
        add_at(buf, sfx_payday_chime(), 22.6, gain=0.95)

    # Gentle fade-out at end (zero fade-in so frame 0 hits hard!)
    fo = min(int(1.2 * SR), n)
    buf[n - fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)

    pk = float(np.max(np.abs(buf))) + 1e-9
    if pk > 0.90:
        buf *= (0.90 / pk)
    sf.write(out_wav, buf, SR)
    return out_wav
