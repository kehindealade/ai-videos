"""Chatterbox Turbo voice generator for Money Map 'The Real Receipt' Ep 2 (Hotel & Resort Fees)."""
import json
import os
import re
import sys
import warnings
import numpy as np
import soundfile as sf

warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ht_content

# 3 brand-new never-used Kokoro reference blends (verified against claude/voice-rules.md)
VOICES = {
    "long":  {"a": "am_fenrir", "b": "bm_fable",   "w": 0.48, "ref_spd": 0.96},
    "short": {"a": "af_bella",  "b": "af_jessica", "w": 0.56, "ref_spd": 0.99},
    "reel":  {"a": "bf_lily",   "b": "af_river",   "w": 0.42, "ref_spd": 0.98},
}


def strip_cb_tags(txt):
    return re.sub(r"\s*\[[a-zA-Z]+\]\s*", " ", txt).strip()


def trim_silence(wv, sr):
    nz = np.where(np.abs(wv) > 0.008)[0]
    if len(nz) == 0:
        return wv
    return wv[max(0, nz[0] - int(0.02 * sr)): min(len(wv), nz[-1] + int(0.08 * sr))]


def fmt_srt(s):
    h = int(s // 3600)
    m = int((s % 3600) // 60)
    sec = int(s % 60)
    ms = min(999, int(round((s - int(s)) * 1000)))
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def write_srt(timings, path):
    blocks = []
    for idx, it in enumerate(timings, 1):
        blocks.append(f"{idx}\n{fmt_srt(it['start'])} --> {fmt_srt(it['end'])}\n{it['caption']}\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(blocks))


def build_voice_set(mode):
    cfg = VOICES[mode]
    out_dir = os.path.join(HERE, f"vo_{mode}")
    os.makedirs(out_dir, exist_ok=True)
    meta_path = os.path.join(out_dir, "timings.json")
    wav_path = os.path.join(out_dir, f"vo_{mode}.wav")
    if os.path.exists(meta_path) and os.path.exists(wav_path):
        return json.load(open(meta_path)), wav_path

    if mode == "long":
        lines = ht_content.LONG_LINES
        start_offset = 0.14
    elif mode == "short":
        lines = ht_content.SHORT_LINES
        start_offset = 0.12
    else:
        lines = [ht_content.REEL_HOOK_LINE]
        start_offset = 0.12

    from kokoro_onnx import Kokoro
    k = Kokoro("/root/kokoro/kokoro-v1.0.onnx", "/root/kokoro/voices-v1.0.bin")
    blend = k.get_voice_style(cfg["a"]) * cfg["w"] + k.get_voice_style(cfg["b"]) * (1.0 - cfg["w"])
    ref_text = "When you click a one hundred twenty dollar room and hit checkout, the real bill tells a completely different story."
    ref_wv, ref_sr = k.create(ref_text, voice=blend, speed=cfg["ref_spd"], lang="en-us")
    ref_path = os.path.join(out_dir, "ref.wav")
    sf.write(ref_path, ref_wv, ref_sr)

    sys.path.insert(0, os.path.join(HERE, "..", "money-map-receipt-engine"))
    from rc_tts import try_load_chatterbox
    cb = try_load_chatterbox()

    sr = cb.sr if cb is not None else 24000
    clips = []
    timings = []
    cur = start_offset
    clips.append(np.zeros(int(round(start_offset * sr)), dtype=np.float64))

    for key, mood, gap, spoken, caption in lines:
        cpath = os.path.join(out_dir, f"{key}.wav")
        if os.path.exists(cpath):
            wv, csr = sf.read(cpath)
            if csr != sr:
                from scipy.signal import resample_poly
                wv = resample_poly(wv, sr, csr)
        else:
            if cb is not None:
                wt = cb.generate(spoken, audio_prompt_path=ref_path)
                wv = wt.squeeze().cpu().numpy().astype(np.float64)
            else:
                wv, csr = k.create(strip_cb_tags(spoken), voice=blend, speed=cfg["ref_spd"], lang="en-us")
                wv = np.asarray(wv, dtype=np.float64)
                if csr != sr:
                    from scipy.signal import resample_poly
                    wv = resample_poly(wv, sr, csr)
            wv = trim_silence(wv, sr)
            pk = np.max(np.abs(wv))
            if pk > 0:
                wv = wv / pk * 0.90
            sf.write(cpath, wv, sr)

        dur = len(wv) / sr
        timings.append({
            "key": key,
            "mood": mood,
            "start": round(cur, 3),
            "end": round(cur + dur, 3),
            "spoken": strip_cb_tags(spoken),
            "caption": caption,
        })
        clips.append(wv)
        g_samp = int(round(gap * sr))
        clips.append(np.zeros(g_samp, dtype=np.float64))
        cur += dur + gap

    full = np.concatenate(clips)
    sf.write(wav_path, full, sr)
    meta = {
        "mode": mode,
        "engine": "chatterbox-turbo" if cb is not None else "kokoro-blend",
        "voice": f"{cfg['a']}+{cfg['b']} {cfg['w']}",
        "sr": sr,
        "duration": round(len(full) / sr, 3),
        "timings": timings,
    }
    json.dump(meta, open(meta_path, "w"), indent=2)
    write_srt(timings, os.path.join(out_dir, f"hotel_{mode}.srt"))
    print(f"[ht_tts] {mode}: {meta['duration']:.2f}s ({meta['engine']}, {meta['voice']})", flush=True)
    return meta, wav_path


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "all":
        for m in ("short", "reel", "long"):
            build_voice_set(m)
    else:
        build_voice_set(mode)
