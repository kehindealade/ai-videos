"""Original procedural Emerald-Lobby jazz-pulse audio + SFX for Ep 2 Hotel & Resort Fees."""
import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter, resample_poly

SR = 44100
rng = np.random.default_rng(20261216)


def nf(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def place(buf, sig, t, g=1.0):
    i = int(round(t * SR))
    if i < 0 or i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * g


def hotel_bell():
    # Iconic brass front-desk service bell ding on frame 0!
    n = int(SR * 0.45)
    t = np.arange(n) / SR
    s = (
        np.sin(2 * np.pi * 2093.0 * t) * np.exp(-t / 0.16)
        + 0.45 * np.sin(2 * np.pi * 4186.0 * t) * np.exp(-t / 0.08)
        + 0.25 * np.sin(2 * np.pi * 5588.0 * t) * np.exp(-t / 0.04)
    )
    return s * np.minimum(1.0, t / 0.002) * 0.44


def keycard_beep():
    n = int(SR * 0.14)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 1760 * t) * np.exp(-t / 0.04) * 0.30


def stamp_thud():
    n = int(SR * 0.18)
    t = np.arange(n) / SR
    f = 135 * np.exp(-t / 0.045) + 45
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.55 + rng.normal(0, 0.25, n) * np.exp(-t / 0.01)) * np.exp(-t / 0.055) * 0.55


def register_ding():
    n = int(SR * 0.30)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 1568 * t) + 0.5 * np.sin(2 * np.pi * 2349 * t)
    return s * np.minimum(1.0, t / 0.003) * np.exp(-t / 0.11) * 0.34


def epiano(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.15)
    env = np.minimum(1.0, t / 0.006) * np.exp(-t / 0.42)
    return s * env * vel * 0.11


def upright_bass(midi, dur, vel=1.0):
    n = max(1, int(SR * dur))
    t = np.arange(n) / SR
    f = nf(midi)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.10)
    env = np.minimum(1.0, t / 0.008) * np.exp(-t / 0.32)
    return s * env * vel * 0.22


def brush_hit(vel=1.0):
    n = int(SR * 0.08)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    b, a = butter(2, [2200 / (SR / 2.0), 7500 / (SR / 2.0)], "band")
    return lfilter(b, a, noise) * np.exp(-t / 0.022) * vel * 0.12


def mix_track(vo_wav, total_dur, out_wav, bpm=104.0, sfx_events=None, voice_duck=0.22, reel_mode=False):
    n_tot = int(round(SR * total_dur))
    music = np.zeros(n_tot, dtype=np.float64)
    sfx = np.zeros(n_tot, dtype=np.float64)

    beat = 60.0 / bpm
    bar = beat * 4
    # Smooth Emerald-Lobby Em9 -> Cmaj7 -> Am9 -> B7b9 jazz groove
    prog = [
        (40, [52, 55, 59, 62]),
        (36, [48, 52, 55, 59]),
        (45, [57, 60, 64, 67]),
        (47, [59, 63, 66, 69]),
    ]
    bars = int(total_dur / bar) + 1
    for b_idx in range(bars):
        t0 = b_idx * bar
        if t0 >= total_dur:
            break
        bass, chord = prog[b_idx % 4]
        for b in range(4):
            bt = t0 + b * beat
            if bt >= total_dur:
                break
            if b in (0, 2):
                place(music, upright_bass(bass, beat * 0.85, 0.9), bt, 1.0)
            else:
                place(music, brush_hit(0.9), bt, 1.0)
            if b == 0 or (reel_mode and b == 2):
                for note in chord:
                    place(music, epiano(note, beat * 1.1, 0.55), bt, 0.8)
            place(music, brush_hit(0.55), bt + beat * 0.5, 0.8)

    # Frame-0 brass hotel bell (zero opening silence!)
    place(sfx, hotel_bell(), 0.01, 1.0)
    for kind, st in (sfx_events or []):
        if kind == "bell":
            place(sfx, hotel_bell(), st, 0.75)
        elif kind == "beep":
            place(sfx, keycard_beep(), st, 0.85)
        elif kind == "thud":
            place(sfx, stamp_thud(), st, 0.9)
        elif kind == "ding":
            place(sfx, register_ding(), st, 0.85)

    vo_wv, vo_sr = sf.read(vo_wav)
    if vo_sr != SR:
        vo_44 = resample_poly(vo_wv, SR, vo_sr)
    else:
        vo_44 = vo_wv

    vo_buf = np.zeros(n_tot, dtype=np.float64)
    place(vo_buf, vo_44, 0.0, 1.0)

    if reel_mode:
        # Duck music only during the opening spoken hook, then full groove!
        vo_end = min(n_tot, len(vo_44) + int(0.15 * SR))
        duck = np.ones(n_tot, dtype=np.float64)
        duck[:vo_end] = voice_duck
        ramp_end = min(n_tot, vo_end + int(0.25 * SR))
        if ramp_end > vo_end:
            duck[vo_end:ramp_end] = np.linspace(voice_duck, 1.0, ramp_end - vo_end)
        mix = music * duck * 0.78 + sfx * 0.85 + vo_buf * 1.15
    else:
        mix = music * voice_duck + sfx * 0.65 + vo_buf * 1.15

    pk = np.max(np.abs(mix))
    if pk > 0:
        mix = mix / pk * 0.92
    sf.write(out_wav, mix, SR)
