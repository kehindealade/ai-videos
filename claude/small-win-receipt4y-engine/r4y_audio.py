"""Original procedural cello + brushed-snare late-night jazz score for 'He Kept the Receipt for Four Years'."""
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


def sfx_mug_clink():
    dur = 0.22
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    s = (np.sin(2 * math.pi * 1820 * t) + 0.5 * np.sin(2 * math.pi * 2740 * t)) * np.exp(-t * 24.0)
    return (s * 0.28).astype(np.float32)


def sfx_diner_bell():
    dur = 0.65
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    s = (np.sin(2 * math.pi * 1318.5 * t) + 0.4 * np.sin(2 * math.pi * 2637.0 * t)) * np.exp(-t * 5.5)
    return (s * 0.26).astype(np.float32)


def sfx_thump():
    dur = 0.18
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = 120 * np.exp(-t * 15.0) + 42
    ph = 2 * math.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 16.0) * 0.50).astype(np.float32)


def synth_score(total_dur, out_wav, is_short=False):
    n = int(total_dur * SR)
    buf = np.zeros(n, dtype=np.float32)
    bpm = 84.0 if not is_short else 96.0
    beat = 60.0 / bpm
    bar = beat * 4.0

    # Warm jazz-cello progression: Fm7 - DbMaj7 - AbMaj7 - EbMaj7 -> bright AbMaj9 at payoff
    prog = [
        (87.31,  174.61, 207.65, 261.63),  # Fm7
        (69.30,  138.59, 174.61, 207.65),  # DbMaj7
        (103.83, 207.65, 261.63, 311.13),  # AbMaj7
        (77.78,  155.56, 196.00, 233.08),  # EbMaj7
    ]
    n_bars = int(math.ceil(total_dur / bar))
    rng = np.random.default_rng(88)

    for b in range(n_bars):
        t0 = b * bar
        ch = prog[b % 4]
        seg_n = min(int(bar * SR), n - int(t0 * SR))
        if seg_n <= 0:
            break
        ts = np.arange(seg_n, dtype=np.float32) / SR
        # Warm bowed cello drone + soft vibrato
        vib = 1.0 + 0.004 * np.sin(2 * math.pi * 4.8 * ts)
        env = np.minimum(1.0, ts / 0.25) * np.minimum(1.0, (bar - ts) / 0.30)
        cello = (
            0.55 * np.sin(2 * math.pi * ch[0] * vib * ts)
            + 0.28 * np.sin(2 * math.pi * ch[1] * vib * ts)
            + 0.14 * np.sin(2 * math.pi * ch[2] * ts)
        )
        add_at(buf, (cello * env * 0.22).astype(np.float32), t0)

        # Warm electric-piano jazz voicings on beats 1 and 3
        for bt_i in (0, 2):
            tb = t0 + bt_i * beat
            pd = min(beat * 1.8, total_dur - tb)
            if pd <= 0.05:
                continue
            pt = np.linspace(0, pd, int(SR * pd), endpoint=False)
            ep = sum(np.sin(2 * math.pi * f * 2.0 * pt) for f in ch[1:]) / 3.0
            add_at(buf, (ep * np.exp(-pt * 3.2) * 0.10).astype(np.float32), tb)

        # Soft brushed snare on beats 2 and 4
        for bt_i in (1, 3):
            tb = t0 + bt_i * beat
            bd = 0.09
            bt = np.linspace(0, bd, int(SR * bd), endpoint=False)
            sn = rng.standard_normal(len(bt)) * np.exp(-bt * 35.0) * 0.055
            add_at(buf, sn.astype(np.float32), tb)

    # Frame-0 hit (Hard Rule 17: zero opening silence)
    add_at(buf, sfx_thump(), 0.0, gain=0.80)
    add_at(buf, sfx_diner_bell(), 0.10, gain=0.75)

    if not is_short:
        add_at(buf, sfx_mug_clink(), 28.0, gain=0.8)
        add_at(buf, sfx_mug_clink(), 52.0, gain=0.9)
        add_at(buf, sfx_diner_bell(), 132.0, gain=0.85)
        add_at(buf, sfx_mug_clink(), 150.0, gain=0.9)
    else:
        add_at(buf, sfx_mug_clink(), 9.0, gain=0.8)
        add_at(buf, sfx_diner_bell(), 20.0, gain=0.85)
        add_at(buf, sfx_mug_clink(), 23.0, gain=0.9)

    fo = min(int(1.2 * SR), n)
    buf[n - fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
    pk = float(np.max(np.abs(buf))) + 1e-9
    if pk > 0.90:
        buf *= (0.90 / pk)
    sf.write(out_wav, buf, SR)
    return out_wav
