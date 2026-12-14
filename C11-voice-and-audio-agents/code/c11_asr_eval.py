"""Course C11.2: the listening half of a voice agent, measured on real speech.

Audio: ds004408 stimulus audio01 (an audiobook chapter, 177.5 s) from OpenNeuro, CC0.
Reference: the dataset's own forced alignment (Prosodylab-Aligner TextGrid): 581 words with onsets.

For each Whisper size this script measures, on this computer's CPU:
    speed          seconds of compute per second of audio (real-time factor, RTF)
    accuracy       word error rate (WER) against the aligned transcript, with the error types
    timing         how far Whisper's word onsets are from the forced-alignment onsets
And, separately, how well a voice activity detector (Silero VAD) finds the pauses.

    python c11_asr_eval.py                 all four Whisper sizes
    python c11_asr_eval.py tiny base       only some
"""
import json, re, statistics, sys, time, urllib.request
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "C4-planning-and-reasoning" / "code"))
from tg import read_tier

DATA = HERE / "data"
TEXTGRID = HERE.parents[1] / "C2-agent-loop" / "code" / "data" / "ds004408" / "stimuli" / "audio01.TextGrid"
WAV_URL = "https://s3.amazonaws.com/openneuro.org/ds004408/stimuli/audio01.wav"
MODELS = {"tiny": "openai/whisper-tiny.en", "base": "openai/whisper-base.en", "small": "openai/whisper-small.en",
          "turbo": "openai/whisper-large-v3-turbo"}
PAUSES = {"sp", "sil", ""}


def load_audio():
    wav = DATA / "audio01.wav"
    if not wav.exists():
        DATA.mkdir(exist_ok=True)
        urllib.request.urlretrieve(WAV_URL, wav)
    x, sr = sf.read(wav, dtype="float32")
    x = x.mean(axis=1) if x.ndim == 2 else x                    # stereo -> mono
    return resample_poly(x, 160, 441).astype(np.float32), 16000  # 44.1 kHz -> 16 kHz, Whisper's rate


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def reference():
    tier = read_tier(TEXTGRID, "words")
    return [(a, b, norm(t)) for a, b, t in tier if t.strip().lower() not in PAUSES and norm(t)]


def align(ref, hyp):
    """Levenshtein alignment of two word lists. Returns pairs (i, j) with None for insertions/deletions."""
    n, m = len(ref), len(hyp)
    D = np.zeros((n + 1, m + 1), dtype=np.int32)
    D[:, 0], D[0, :] = np.arange(n + 1), np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i, j] = min(D[i - 1, j] + 1, D[i, j - 1] + 1, D[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]))
    pairs, i, j = [], n, m
    while i or j:
        if i and j and D[i, j] == D[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]):
            pairs.append((i - 1, j - 1)); i -= 1; j -= 1
        elif i and D[i, j] == D[i - 1, j] + 1:
            pairs.append((i - 1, None)); i -= 1
        else:
            pairs.append((None, j - 1)); j -= 1
    return pairs[::-1]


def run_whisper(name, audio, sr):
    import torch
    from transformers import pipeline
    torch.set_num_threads(4)
    asr = pipeline("automatic-speech-recognition", model=MODELS[name], dtype=torch.float32, device="cpu")
    t0 = time.time()
    out = asr(audio.copy(), chunk_length_s=30, batch_size=1, return_timestamps="word",
              generate_kwargs={"num_beams": 1, **({"language": "en"} if name == "turbo" else {})})   # greedy decoding
    secs = time.time() - t0
    words = [(c["timestamp"][0], c["timestamp"][1], norm(c["text"])) for c in out["chunks"] if norm(c["text"])]
    return words, secs, out["text"]


def score(ref, hyp):
    pairs = align([w for *_, w in ref], [w for *_, w in hyp])
    S = sum(1 for i, j in pairs if i is not None and j is not None and ref[i][2] != hyp[j][2])
    Dl = sum(1 for i, j in pairs if j is None)
    I = sum(1 for i, j in pairs if i is None)
    hits = [(ref[i], hyp[j]) for i, j in pairs if i is not None and j is not None and ref[i][2] == hyp[j][2]]
    errs = [1000 * (h[0] - r[0]) for r, h in hits if h[0] is not None]           # hyp onset - ref onset, ms
    absd = sorted(abs(e) for e in errs)
    examples = [(ref[i][2] if i is not None else "-", hyp[j][2] if j is not None else "-") for i, j in pairs
                if i is None or j is None or ref[i][2] != hyp[j][2]]
    return {"ref_words": len(ref), "hyp_words": len(hyp), "S": S, "D": Dl, "I": I,
            "WER_%": round(100 * (S + Dl + I) / len(ref), 2),
            "onset_error_ms": {"median_signed": round(statistics.median(errs), 1),
                               "median_abs": round(statistics.median(absd), 1),
                               "p90_abs": round(absd[int(0.9 * len(absd))], 1),
                               "within_20ms_%": round(100 * sum(a <= 20 for a in absd) / len(absd), 1),
                               "within_50ms_%": round(100 * sum(a <= 50 for a in absd) / len(absd), 1),
                               "over_100ms_%": round(100 * sum(a > 100 for a in absd) / len(absd), 1)},
            "error_examples": examples[:12]}


def vad_vs_alignment(audio, sr, min_pause=0.25):
    """Silero VAD speech segments vs the pauses in the forced alignment."""
    import torch
    from silero_vad import load_silero_vad, get_speech_timestamps
    model = load_silero_vad()
    t0 = time.time()
    segs = get_speech_timestamps(torch.from_numpy(audio), model, sampling_rate=sr, return_seconds=True,
                                 min_silence_duration_ms=int(min_pause * 1000))
    secs = time.time() - t0
    gaps = [(a["end"], b["start"]) for a, b in zip(segs, segs[1:])]
    tier = read_tier(TEXTGRID, "words")
    pauses = [(a, b) for a, b, t in tier if t.strip().lower() in PAUSES and b - a >= min_pause]
    found = [p for p in pauses if any(g0 < p[1] and g1 > p[0] for g0, g1 in gaps)]
    false = [g for g in gaps if not any(g[0] < p[1] and g[1] > p[0] for p in pauses)]
    return {"seconds": round(secs, 2), "speech_segments": len(segs), "vad_gaps": len(gaps),
            f"aligned_pauses_>={min_pause}s": len(pauses), "pauses_found": len(found), "gaps_not_in_alignment": len(false)}


if __name__ == "__main__":
    which = sys.argv[1:] or list(MODELS)
    audio, sr = load_audio()
    dur = len(audio) / sr
    ref = reference()
    print(f"audio {dur:.2f} s, reference {len(ref)} words")
    results = {"audio_seconds": round(dur, 2), "vad": vad_vs_alignment(audio, sr)}
    print("VAD:", results["vad"])
    for name in which:
        hyp, secs, text = run_whisper(name, audio, sr)
        r = score(ref, hyp)
        r.update({"model": MODELS[name], "compute_seconds": round(secs, 1), "RTF": round(secs / dur, 3)})
        results[name] = r
        print(json.dumps(r, indent=1))
        (DATA / f"transcript_{name}.txt").write_text(text)
    out = HERE / "results.json"
    old = json.loads(out.read_text()) if out.exists() else {}
    old.update(results)
    out.write_text(json.dumps(old, indent=1))
