"""Which layer of a speech model best predicts EEG?

Forward (encoding) models on one listener from OpenNeuro ds004408:
  1. the speech envelope (the classic speech-tracking feature)
  2. each of the 13 hidden-state layers of wav2vec 2.0 base (layer 0 = CNN output)
  3. a control: layer features from the audio played backwards in time

Each feature set is lagged 0-400 ms and fitted to 1-8 Hz EEG with ridge regression.
Scores are Pearson r between predicted and held-out EEG, 5 contiguous folds,
ridge strength picked inside the training data only.

Usage: python layer_encoding.py  path/to/audio01.wav  path/to/clean_raw.fif
"""
import sys, json, time
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, hilbert, butter, sosfiltfilt
import mne, torch
from transformers import Wav2Vec2Model, Wav2Vec2FeatureExtractor

FS = 64                       # analysis rate, Hz
LAGS = np.arange(0, int(0.4 * FS) + 1)   # 0..400 ms
N_PC = 16
ALPHAS = 10.0 ** np.arange(0, 10)
rng = np.random.default_rng(0)

wav_path, fif_path = sys.argv[1], sys.argv[2]
t0 = time.time()

# ---------- audio ----------
audio, sr = sf.read(wav_path)
if audio.ndim > 1:
    audio = audio.mean(1)
audio16 = resample_poly(audio, 16000, sr)
dur = len(audio16) / 16000

# envelope: |hilbert|, low-pass 8 Hz, to 64 Hz
env = np.abs(hilbert(audio16))
env = sosfiltfilt(butter(3, 8, fs=16000, output="sos"), env)
env = resample_poly(env, FS, 16000)[:, None]

# ---------- EEG ----------
raw = mne.io.read_raw_fif(fif_path, preload=True, verbose="error")
raw.filter(1, 8, verbose="error")
raw.resample(FS, verbose="error")
eeg = raw.get_data().T                      # samples x channels
n = min(len(eeg), len(env))
eeg, env = eeg[:n], env[:n]
eeg = (eeg - eeg.mean(0)) / eeg.std(0)

# ---------- wav2vec 2.0 hidden states ----------
fe = Wav2Vec2FeatureExtractor.from_pretrained("facebook/wav2vec2-base")
model = Wav2Vec2Model.from_pretrained("facebook/wav2vec2-base").eval()

def layer_feats(x):
    """Hidden states of all 13 layers at 50 Hz, computed in 20 s chunks."""
    chunk = 20 * 16000
    outs = []
    for s in range(0, len(x), chunk):
        seg = x[s:s + chunk]
        if len(seg) < 400:
            break
        inp = fe(seg, sampling_rate=16000, return_tensors="pt")
        with torch.no_grad():
            hs = model(**inp, output_hidden_states=True).hidden_states
        outs.append(np.stack([h[0].numpy() for h in hs]))   # layers x frames x 768
    return np.concatenate(outs, axis=1)

def to_fs(F, n):
    """50 Hz frames -> FS Hz samples by linear interpolation."""
    t_src = (np.arange(F.shape[0]) + 0.5) / 50
    t_dst = np.arange(n) / FS
    return np.stack([np.interp(t_dst, t_src, F[:, j]) for j in range(F.shape[1])], 1)

def pca(F, k):
    F = F - F.mean(0)
    U, S, Vt = np.linalg.svd(F, full_matrices=False)
    return U[:, :k] * S[:k]

import os
CACHE = "w2v_hidden_states.npz"          # wav2vec 2.0 is the slow part: compute once
if os.path.exists(CACHE):
    z = np.load(CACHE); H, H_rev = z["H"], z["H_rev"]
else:
    H = layer_feats(audio16)
    H_rev = layer_feats(audio16[::-1].copy())[:, ::-1]   # reversed audio, flipped back to forward time
    np.savez(CACHE, H=H.astype(np.float32), H_rev=H_rev.astype(np.float32))
print(f"wav2vec 2.0: {H.shape[0]} layers, {H.shape[1]} frames, {time.time()-t0:.0f} s so far")

# ---------- ridge with lags ----------
def lagged(X):
    out = np.zeros((len(X), X.shape[1] * len(LAGS)))
    for i, L in enumerate(LAGS):
        out[L:, i * X.shape[1]:(i + 1) * X.shape[1]] = X[:len(X) - L]
    return out

def ridge_solver(X, Y):
    """Eigen-decompose X'X once; then every ridge strength costs one small matrix product."""
    evals, V = np.linalg.eigh(X.T @ X)
    VtXtY = V.T @ (X.T @ Y)
    return lambda alpha: V @ (VtXtY / (evals + alpha)[:, None])


def corr_cols(a, b):
    a = a - a.mean(0); b = b - b.mean(0)
    return (a * b).sum(0) / np.sqrt((a ** 2).sum(0) * (b ** 2).sum(0))

def score(X):
    X = (X - X.mean(0)) / (X.std(0) + 1e-12)
    X = lagged(X)
    folds = np.array_split(np.arange(n), 5)
    rs = []
    for k, test in enumerate(folds):
        train = np.concatenate([f for j, f in enumerate(folds) if j != k])
        # pick alpha on the last 20 % of the training data
        cut = int(len(train) * 0.8)
        tr, va = train[:cut], train[cut:]
        solve = ridge_solver(X[tr], eeg[tr])
        best = max(ALPHAS, key=lambda a: corr_cols(X[va] @ solve(a), eeg[va]).mean())
        W = ridge_solver(X[train], eeg[train])(best)
        rs.append(corr_cols(X[test] @ W, eeg[test]))
    return np.mean(rs, 0)          # r per channel, averaged over folds

results = {}
r = score(env); results["envelope"] = r
for L in range(H.shape[0]):
    results[f"layer {L}"] = score(pca(to_fs(H[L], n), N_PC))
results["layer 6, reversed audio (control)"] = score(pca(to_fs(H_rev[6], n), N_PC))

print(f"\nEEG {n/FS:.1f} s at {FS} Hz, {eeg.shape[1]} channels; lags 0-400 ms; {N_PC} PCs per layer\n")
print(f"{'features':38s} {'mean r':>7s} {'top-16 mean r':>14s}")
out = {}
for k, r in results.items():
    top = np.sort(r)[-16:].mean()
    out[k] = {"mean_r": round(float(r.mean()), 4), "top16_r": round(float(top), 4)}
    print(f"{k:38s} {r.mean():7.4f} {top:14.4f}")
json.dump(out, open("layer_encoding_results.json", "w"), indent=1)
# ---------- is the envelope result above chance? ----------
# Null: shift the envelope circularly by a random 10-160 s, which keeps its statistics but breaks
# its alignment with the EEG. 100 shifts.
null = []
for k in range(100):
    sh = int(rng.integers(10 * FS, n - 10 * FS))
    null.append(score(np.roll(env, sh, axis=0)).mean())
null = np.array(null)
real = results["envelope"].mean()
p_env = (1 + (null >= real).sum()) / (1 + len(null))
print(f"\nenvelope mean r {real:.4f}; circular-shift null: mean {null.mean():.4f}, 95th percentile "
      f"{np.percentile(null, 95):.4f}; p = {p_env:.3f} (100 shifts)")
out["envelope_null"] = {"null_mean": round(float(null.mean()), 4), "null_p95": round(float(np.percentile(null, 95)), 4),
                        "p": round(float(p_env), 3)}
json.dump(out, open("layer_encoding_results.json", "w"), indent=1)
print(f"\ntotal {time.time()-t0:.0f} s")
