"""S3: an agent that runs a speech-tracking analysis with tested tools, and must report its controls.

The tools wrap the same analysis as layer_encoding.py (S2). The model chooses which feature sets to
test and whether to run the null; the code does every computation. The brief requires the null test
and the reversed-audio control before any claim, which is what S2 showed matters.

    python layer_encoding.py audio01.wav clean_raw.fif      # once: caches wav2vec 2.0 states
    python speech_tracking_agent.py audio01.wav clean_raw.fif
"""
import json, os, sys, time
from pathlib import Path

import mne
import numpy as np
import soundfile as sf
from scipy.signal import butter, hilbert, resample_poly, sosfiltfilt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "C2-agent-loop" / "code"))
sys.path.insert(0, str(ROOT / "A7-agents-for-scientists" / "code" / "a7_2"))
from mini_agent import Agent, tool                    # noqa: E402
from eeg_agent import OpenAICompatible                # noqa: E402

FS, LAGS, ALPHAS = 64, np.arange(0, 27), 10.0 ** np.arange(0, 10)
WAV, FIF = sys.argv[1], sys.argv[2]
CACHE = Path(os.environ.get("W2V_CACHE", HERE / "w2v_hidden_states.npz"))   # written by layer_encoding.py
OUT = HERE / "out_agent"
rng = np.random.default_rng(0)

# ---------- data, loaded once ----------
audio, sr = sf.read(WAV)
audio16 = resample_poly(audio.mean(1) if audio.ndim > 1 else audio, 16000, sr)
env_full = resample_poly(sosfiltfilt(butter(3, 8, fs=16000, output="sos"), np.abs(hilbert(audio16))), FS, 16000)[:, None]
RAW = mne.io.read_raw_fif(FIF, preload=True, verbose="error")
Z = np.load(CACHE)
H, H_REV = Z["H"], Z["H_rev"]


def _eeg(band):
    lo, hi = (float(x) for x in band.split("-"))
    r = RAW.copy().filter(lo, hi, verbose="error").resample(FS, verbose="error")
    x = r.get_data().T
    return (x - x.mean(0)) / x.std(0)


def _features(name, n):
    name = name.strip().lower()
    if name == "envelope":
        return env_full[:n]
    parts = name.split()
    if parts[0] != "layer" or not parts[1].isdigit() or int(parts[1]) > 12:
        raise ValueError("features must be 'envelope', 'layer N' (0-12) or 'layer N reversed'")
    src = H_REV if name.endswith("reversed") else H
    F = src[int(parts[1])]
    t_src, t_dst = (np.arange(len(F)) + 0.5) / 50, np.arange(n) / FS
    F = np.stack([np.interp(t_dst, t_src, F[:, j]) for j in range(F.shape[1])], 1)
    F = F - F.mean(0)
    U, S, _ = np.linalg.svd(F, full_matrices=False)
    return U[:, :16] * S[:16]


def _score(X, Y):
    n = len(Y)
    X = (X - X.mean(0)) / (X.std(0) + 1e-12)
    L = np.zeros((n, X.shape[1] * len(LAGS)))
    for i, lag in enumerate(LAGS):
        L[lag:, i * X.shape[1]:(i + 1) * X.shape[1]] = X[:n - lag]

    def solver(A, B):
        ev, V = np.linalg.eigh(A.T @ A)
        P = V.T @ (A.T @ B)
        return lambda a: V @ (P / (ev + a)[:, None])

    def corr(a, b):
        a, b = a - a.mean(0), b - b.mean(0)
        return (a * b).sum(0) / np.sqrt((a ** 2).sum(0) * (b ** 2).sum(0))

    rs = []
    folds = np.array_split(np.arange(n), 5)
    for k, test in enumerate(folds):
        train = np.concatenate([f for j, f in enumerate(folds) if j != k])
        cut = int(len(train) * 0.8)
        s = solver(L[train[:cut]], Y[train[:cut]])
        best = max(ALPHAS, key=lambda a: corr(L[train[cut:]] @ s(a), Y[train[cut:]]).mean())
        rs.append(corr(L[test] @ solver(L[train], Y[train])(best), Y[test]))
    return np.mean(rs, 0), L.shape[1]


@tool()
def data_summary() -> str:
    """Basic facts about the cleaned EEG and the audio: durations, channels, sampling rate, filter band."""
    return json.dumps({"eeg_seconds": round(RAW.n_times / RAW.info["sfreq"], 2), "channels": len(RAW.ch_names),
                       "sfreq_hz": RAW.info["sfreq"], "eeg_filter_hz": [RAW.info["highpass"], RAW.info["lowpass"]],
                       "audio_seconds": round(len(audio16) / 16000, 2),
                       "available_features": "envelope; layer 0 .. layer 12 (wav2vec 2.0 base, 16 PCs); "
                                             "'layer N reversed' = control from time-reversed audio"})


@tool()
def speech_tracking(features: str, band: str) -> str:
    """Fit a forward model (TRF, lags 0-400 ms, ridge, 5 contiguous folds) from a stimulus feature set to the EEG
    and return the held-out prediction accuracy.

    Args:
        features: 'envelope', 'layer N' with N from 0 to 12, or 'layer N reversed' (control)
        band: EEG band in Hz, for example '1-8'
    """
    Y = _eeg(band)
    n = min(len(Y), len(env_full))
    r, n_weights = _score(_features(features, n), Y[:n])
    top = np.argsort(r)[-5:][::-1]
    return json.dumps({"features": features, "band_hz": band, "mean_r_all_channels": round(float(r.mean()), 4),
                       "five_best_channels": {RAW.ch_names[i]: round(float(r[i]), 3) for i in top},
                       "weights_per_channel": n_weights, "training_seconds_per_fold": round(0.8 * n / FS, 1)})


@tool()
def shift_null(features: str, band: str, n_shifts: int) -> str:
    """Chance level for speech_tracking: circularly shift the features by a random 10 s to (length - 10 s), which
    breaks their alignment with the EEG, and refit. Returns the null distribution of the mean r and a p-value.

    Args:
        features: the same string you gave speech_tracking
        band: the same band you gave speech_tracking
        n_shifts: number of shifts, 20 to 100
    """
    n_shifts = int(min(max(n_shifts, 20), 100))
    Y = _eeg(band)
    n = min(len(Y), len(env_full))
    X = _features(features, n)
    real = _score(X, Y[:n])[0].mean()
    null = np.array([_score(np.roll(X, int(rng.integers(10 * FS, n - 10 * FS)), axis=0), Y[:n])[0].mean()
                     for _ in range(n_shifts)])
    return json.dumps({"features": features, "real_mean_r": round(float(real), 4),
                       "null_mean": round(float(null.mean()), 4), "null_95th_percentile": round(float(np.percentile(null, 95)), 4),
                       "p_value": round(float((1 + (null >= real).sum()) / (1 + n_shifts)), 3), "n_shifts": n_shifts})


SYSTEM = """You are a careful auditory neuroscientist running a speech-tracking analysis with tested tools.
Rules: every number you report must come from a tool result. A feature set counts as tracked only if its
mean r is above the 95th percentile of its shift null. A model layer counts as better than the envelope only if
it is tracked AND beats both the envelope and its own reversed-audio control. Say plainly when the data
cannot answer a question. Keep the report short."""

TASK = """One listener heard 3 minutes of an audiobook while EEG was recorded. Answer two questions:
1. Does this listener's EEG (1-8 Hz) track the speech envelope?
2. Does any layer of wav2vec 2.0 predict the EEG better than the envelope? Test layers 0, 3, 6, 9 and 12, and the
   reversed-audio control for the layer with the HIGHEST mean r.
End with a JSON block with the keys: envelope_r, envelope_null_p95, envelope_p, envelope_tracked (true/false),
best_layer, best_layer_r, best_layer_control_r, layer_beats_envelope (true/false), conclusion."""


def main():
    OUT.mkdir(exist_ok=True)
    agent = Agent(OpenAICompatible(os.environ.get("LLM_BASE_URL", "http://127.0.0.1:8001/v1"),
                                   model=os.environ.get("LLM_MODEL", "local")),
                  [data_summary, speech_tracking, shift_null], SYSTEM, max_steps=int(os.environ.get("MAX_STEPS", 20)),   # run 1 used 14 and ran out
                 
                  trace_file=str(OUT / "trace.jsonl"), warn_repeats=True)
    (OUT / "trace.jsonl").unlink(missing_ok=True)
    t0 = time.time()
    answer = agent.run(TASK)
    (OUT / "agent_report.md").write_text(answer, encoding="utf-8")
    print(f"\n===== final report ({time.time() - t0:.0f} s) =====\n{answer}")


if __name__ == "__main__":
    main()
