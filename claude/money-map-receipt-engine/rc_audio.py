"""Procedural original synth music bed + thermal printer ticks & auditor stamp SFX."""
import math
import numpy as np
import soundfile as sf

SR = 48000


def resample_24k_to_48k(x):
    n = len(x)
    t_old = np.linspace(0, 1, n, endpoint=False)
    t_new = np.linspace(0, 1, n * 2, endpoint=False)
    return np.interp(t_new, t_old, x).astype(np.float32)


def add_at(buf, sig, t_sec, gain=1.0):
    i0 = int(t_sec * SR)
    if i0 >= len(buf) or i0 < 0:
        return
    i1 = min(len(buf), i0 + len(sig))
    buf[i0:i1] += sig[: i1 - i0] * gain


def sfx_printer_tick():
    """Crisp thermal receipt printer ratchet click."""
    dur = 0.045
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.exp(-t * 95.0)
    rng = np.random.default_rng(42)
    noise = rng.standard_normal(len(t)) * 0.45
    tone = np.sin(2 * math.pi * 1650 * t) * 0.55
    return ((noise + tone) * env * 0.28).astype(np.float32)


def sfx_stamp_thump():
    """Heavy rubber auditor stamp slam."""
    dur = 0.16
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 140 * np.exp(-t * 14.0) + 42
    phase = 2 * math.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 22.0)
    return (np.sin(phase) * env * 0.55).astype(np.float32)


def sfx_chime():
    """Clean two-note checkout audit chime."""
    dur = 0.35
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    e1 = np.exp(-t * 10.0)
    s1 = np.sin(2 * math.pi * 659.25 * t) * e1
    s2 = np.where(t > 0.08, np.sin(2 * math.pi * 987.77 * (t - 0.08)) * np.exp(-(t - 0.08) * 9.0), 0.0)
    return ((s1 + s2) * 0.22).astype(np.float32)


def synth_bed(total_dur, bpm=98.0, style="dark_pulse"):
    """Original procedural synth bed (zero samples).
    style='dark_pulse' for narrated YT Long/Short (subtle warm sub + muted pluck)
    style='reel_groove' for spoken-hook FB Reel (upbeat groove kicking in cleanly after 3.8s).
    """
    n = int(total_dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    buf = np.zeros(n, dtype=np.float32)

    beat = 60.0 / bpm
    # D minor / F major progression: Dm - Bb - F - C
    chords = [
        (146.83, 220.00, 261.63),  # Dm
        (116.54, 174.61, 233.08),  # Bb
        (174.61, 220.00, 261.63),  # F
        (130.81, 196.00, 261.63),  # C
    ]
    bar_dur = beat * 4.0
    n_bars = int(math.ceil(total_dur / bar_dur))

    # Soft warm pad
    for b in range(n_bars):
        t0 = b * bar_dur
        c = chords[b % len(chords)]
        seg_n = min(int(bar_dur * SR), n - int(t0 * SR))
        if seg_n <= 0:
            break
        ts = np.arange(seg_n, dtype=np.float32) / SR
        env = np.minimum(1.0, ts / 0.18) * np.minimum(1.0, (bar_dur - ts) / 0.25)
        pad = sum(np.sin(2 * math.pi * f * ts) for f in c) / 3.0
        vol = 0.055 if style == "dark_pulse" else 0.095
        add_at(buf, (pad * env * vol).astype(np.float32), t0)

    # Rhythmic pulse / pluck
    step_s = beat / 2.0
    n_steps = int(total_dur / step_s)
    rng = np.random.default_rng(7)
    for k in range(n_steps):
        tk = k * step_s
        if style == "reel_groove" and tk < 3.6:
            # Stay quiet under the spoken hook, then drop in!
            continue
        bar_idx = int(tk // bar_dur)
        c = chords[bar_idx % len(chords)]
        # Kick on beats 1 and 3
        if k % 4 == 0:
            kd = 0.12
            kt = np.linspace(0, kd, int(SR * kd), endpoint=False)
            kf = 115 * np.exp(-kt * 26.0) + 46
            kp = 2 * math.pi * np.cumsum(kf) / SR
            kg = 0.09 if style == "dark_pulse" else 0.26
            add_at(buf, (np.sin(kp) * np.exp(-kt * 24.0) * kg).astype(np.float32), tk)
        # Soft hat on off-beats
        if k % 2 == 1:
            hd = 0.03
            ht = np.linspace(0, hd, int(SR * hd), endpoint=False)
            hn = rng.standard_normal(len(ht)) * np.exp(-ht * 120.0)
            hg = 0.022 if style == "dark_pulse" else 0.075
            add_at(buf, (hn * hg).astype(np.float32), tk)
        # Pluck arpeggio
        if style == "reel_groove" or (k % 2 == 0):
            pd = 0.18
            pt = np.linspace(0, pd, int(SR * pd), endpoint=False)
            f = c[k % 3] * (2.0 if (k % 4 == 2) else 1.0)
            pl = (np.sin(2 * math.pi * f * pt) + 0.3 * np.sin(4 * math.pi * f * pt)) * np.exp(-pt * 14.0)
            pg = 0.032 if style == "dark_pulse" else 0.11
            add_at(buf, (pl * pg).astype(np.float32), tk)

    # Gentle fade in/out
    fi = min(int(0.4 * SR), n)
    fo = min(int(1.0 * SR), n)
    buf[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
    buf[n - fo:] *= np.linspace(1, 0, fo, dtype=np.float32)
    return buf


def mix_audio(timings, total_dur, out_wav, style="dark_pulse", stamp_times=None):
    n = int(total_dur * SR)
    bed = synth_bed(total_dur, bpm=98.0 if style == "dark_pulse" else 104.0, style=style)
    mix = bed.copy()
    tick = sfx_printer_tick()
    thump = sfx_stamp_thump()
    chime = sfx_chime()

    for idx, item in enumerate(timings):
        wv, sr = sf.read(item["wav"], dtype="float32")
        if wv.ndim > 1:
            wv = wv.mean(axis=1)
        if sr == 24000:
            wv = resample_24k_to_48k(wv)
        add_at(mix, wv, item["start"], gain=0.92)
        if idx > 0:
            add_at(mix, tick, max(0.0, item["start"] - 0.06), gain=0.45)

    for st in (stamp_times or []):
        add_at(mix, thump, st, gain=0.65)
    add_at(mix, chime, max(0.0, total_dur - 2.2), gain=0.55)

    # Soft peak guard before ffmpeg loudnorm + alimiter
    pk = float(np.max(np.abs(mix))) + 1e-9
    if pk > 0.92:
        mix = mix * (0.92 / pk)
    sf.write(out_wav, mix, SR)
    return out_wav
