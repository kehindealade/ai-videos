"""Voice generation for Money Map 'The Real Receipt' (Chatterbox Turbo default, Kokoro ref/fallback)."""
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
import rc_content

# Three brand-new never-used Kokoro blend pairs (verified against claude/voice-rules.md)
VOICES = {
    "long":  {"a": "am_liam",  "b": "bm_daniel",   "w": 0.45, "ref_spd": 0.96, "base_spd": 0.96},
    "short": {"a": "af_aoede", "b": "bf_isabella", "w": 0.55, "ref_spd": 0.98, "base_spd": 0.99},
    "reel":  {"a": "am_eric",  "b": "bm_lewis",    "w": 0.38, "ref_spd": 0.97, "base_spd": 0.98},
}

MOOD_SPD = {
    "surprised": 0.03,
    "curious": 0.01,
    "amused": 0.02,
    "serious": -0.02,
    "calm": -0.02,
    "warm": -0.03,
}


def strip_cb_tags(txt):
    return re.sub(r"\s*\[[a-zA-Z]+\]\s*", " ", txt).strip()


def trim_silence(wv, sr=24000):
    nz = np.where(np.abs(wv) > 0.008)[0]
    if len(nz) == 0:
        return wv
    return wv[max(0, nz[0] - int(0.025 * sr)): min(len(wv), nz[-1] + int(0.10 * sr))]


def get_kokoro():
    from kokoro_onnx import Kokoro
    return Kokoro("/root/kokoro/kokoro-v1.0.onnx", "/root/kokoro/voices-v1.0.bin")


def patch_chatterbox_if_needed():
    """Apply the two float32 patches required on CPU for chatterbox-tts."""
    try:
        import chatterbox.tts_turbo as tt
        import chatterbox.models.s3tokenizer.utils as s3u
        for path in [tt.__file__, s3u.__file__]:
            if not path or not os.path.exists(path):
                continue
            src = open(path, "r", encoding="utf-8").read()
            changed = False
            if "s3tokenizer" in path and "audio = audio.float()" not in src and "def log_mel_spectrogram(" in src:
                src = src.replace("def log_mel_spectrogram(audio,", "def log_mel_spectrogram(audio,")
                if "if not torch.is_tensor(audio):" in src:
                    src = src.replace(
                        "if not torch.is_tensor(audio):\n        audio = torch.from_numpy(audio)",
                        "if not torch.is_tensor(audio):\n        audio = torch.from_numpy(audio)\n    audio = audio.float()",
                    )
                    changed = True
            if "tts_turbo" in path and "s3gen_ref_wav = s3gen_ref_wav.astype(np.float32)" not in src:
                if "s3gen_ref_wav = librosa.util.normalize(" in src:
                    src = src.replace(
                        "s3gen_ref_wav = librosa.util.normalize(",
                        "s3gen_ref_wav = np.asarray(s3gen_ref_wav, dtype=np.float32); s3gen_ref_wav = librosa.util.normalize(",
                    )
                    changed = True
            if changed:
                open(path, "w", encoding="utf-8").write(src)
                print("patched float32 in", path, flush=True)
    except Exception as e:
        print("patch note:", e, flush=True)


def try_load_chatterbox():
    try:
        patch_chatterbox_if_needed()
        from chatterbox.tts_turbo import ChatterboxTurboTTS
        return ChatterboxTurboTTS.from_pretrained(device="cpu")
    except Exception as e:
        print("Chatterbox unavailable, falling back to Kokoro blend:", e, flush=True)
        return None


def fmt_srt_time(s):
    h = int(s // 3600)
    m = int((s % 3600) // 60)
    sec = int(s % 60)
    ms = int(round((s - int(s)) * 1000))
    if ms >= 1000:
        ms = 999
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def write_srt(timings, path):
    out = []
    for idx, item in enumerate(timings, 1):
        out.append(f"{idx}\n{fmt_srt_time(item['start'])} --> {fmt_srt_time(item['end'])}\n{item['caption']}\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))


def build_voice_set(mode, force_kokoro=False, max_new=None):
    cfg = VOICES[mode]
    out_dir = os.path.join(HERE, f"vo_{mode}")
    os.makedirs(out_dir, exist_ok=True)
    refp = os.path.join(out_dir, "ref.wav")
    meta_p = os.path.join(out_dir, "voice.json")

    if mode == "long":
        lines = rc_content.LONG_LINES
    elif mode == "short":
        lines = rc_content.SHORT_LINES
    else:
        # Reel only speaks the 3.5s opening hook!
        lines = [("r_hook", "surprised", 0.25, rc_content.REEL_HOOK_LINE[0], rc_content.REEL_HOOK_LINE[1])]

    k = get_kokoro()
    style = cfg["w"] * k.get_voice_style(cfg["a"]) + (1.0 - cfg["w"]) * k.get_voice_style(cfg["b"])

    if not os.path.exists(refp):
        sample_txt = " ".join(strip_cb_tags(l[3]) for l in lines[:3])
        if len(sample_txt) < 80:
            sample_txt += " Zero accidents, same car, yet your bill jumped five hundred seventy-six dollars."
        audio, sr = k.create(sample_txt, voice=style, speed=cfg["ref_spd"], lang="en-us")
        audio = audio[: int(10.5 * sr)].astype("float32")
        sf.write(refp, audio, sr)

    cb = None if force_kokoro else try_load_chatterbox()
    engine_used = "chatterbox_turbo" if cb is not None else "kokoro_blend"
    print(f"[{mode}] engine={engine_used} blend={cfg['a']}+{cfg['b']} w={cfg['w']}", flush=True)

    timings = []
    cur_t = 0.25 if mode != "reel" else 0.15
    generated_new = 0
    for i, (sid, mood, gap, spoken, cap) in enumerate(lines):
        wav_p = os.path.join(out_dir, f"{i:02d}.wav")
        if not os.path.exists(wav_p):
            if max_new is not None and generated_new >= max_new:
                print(f"[{mode}] batch limit {max_new} reached at line {i}/{len(lines)}; re-run to continue.", flush=True)
                return None
            if cb is not None:
                try:
                    wv = cb.generate(spoken, audio_prompt_path=refp).squeeze(0).detach().cpu().numpy().astype("float32")
                    if cb.sr != 24000:
                        import librosa
                        wv = librosa.resample(wv, orig_sr=cb.sr, target_sr=24000).astype("float32")
                except Exception as e:
                    print(f"  line {i} chatterbox err ({e}), using kokoro", flush=True)
                    spd = max(0.85, min(1.06, cfg["base_spd"] + MOOD_SPD.get(mood, 0.0)))
                    wv, sr = k.create(strip_cb_tags(spoken), voice=style, speed=spd, lang="en-us")
                    wv = wv.astype("float32")
            else:
                spd = max(0.85, min(1.06, cfg["base_spd"] + MOOD_SPD.get(mood, 0.0)))
                wv, sr = k.create(strip_cb_tags(spoken), voice=style, speed=spd, lang="en-us")
                wv = wv.astype("float32")
            wv = trim_silence(wv, 24000)
            sf.write(wav_p, wv, 24000)
            generated_new += 1
            print(f"  [{mode}] line {i}/{len(lines)} -> {round(len(wv)/24000, 2)}s", flush=True)
        dur = sf.info(wav_p).duration
        timings.append({
            "idx": i,
            "scene": sid,
            "mood": mood,
            "start": round(cur_t, 3),
            "end": round(cur_t + dur, 3),
            "dur": round(dur, 3),
            "gap": gap,
            "wav": wav_p,
            "spoken": spoken,
            "caption": cap,
        })
        cur_t += dur + gap

    total_dur = round(cur_t + (1.8 if mode == "long" else 1.0), 3)
    meta = {
        "mode": mode,
        "engine": engine_used,
        "blend": f"{cfg['a']}+{cfg['b']}",
        "weight_a": cfg["w"],
        "ref_speed": cfg["ref_spd"],
        "total_dur": total_dur,
        "timings": timings,
    }
    json.dump(meta, open(meta_p, "w"), indent=2)
    write_srt(timings, os.path.join(out_dir, f"{mode}.srt"))
    print(f"[{mode}] done: {len(timings)} lines, total_dur={total_dur:.2f}s -> {meta_p}", flush=True)
    return meta


if __name__ == "__main__":
    args = sys.argv[1:] or ["short", "reel", "long"]
    force_k = "--kokoro" in args
    max_new = None
    modes = []
    i = 0
    while i < len(args):
        if args[i] == "--batch" and i + 1 < len(args):
            max_new = int(args[i + 1])
            i += 2
        elif args[i].startswith("--"):
            i += 1
        else:
            modes.append(args[i])
            i += 1
    for m in modes:
        build_voice_set(m, force_kokoro=force_k, max_new=max_new)
