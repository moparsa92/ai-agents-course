"""From waveform to words: the representations a speech model passes through.

1. waveform -> spectrogram -> log-mel (what Whisper reads)
2. wav2vec 2.0: frame rate, layer count, parameter count, measured on the clip
3. Whisper tiny transcribes the first 30 s; word error rate against the
   forced-alignment transcript shipped with the dataset (TextGrid word tier)

Usage: python how_machines_hear.py audio01.wav audio01.TextGrid
"""
import sys, re, time
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, stft
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import torch
from transformers import (Wav2Vec2Model, WhisperProcessor,
                          WhisperForConditionalGeneration)

wav, tg = sys.argv[1], sys.argv[2]
x, sr = sf.read(wav)
x = x.mean(1) if x.ndim > 1 else x
x16 = resample_poly(x, 16000, sr)
print(f"audio: {len(x)/sr:.2f} s at {sr} Hz -> {len(x16)} samples at 16 kHz")

# ---------- 1. spectrogram and log-mel ----------
f, t, Z = stft(x16[:5 * 16000], fs=16000, nperseg=400, noverlap=240)   # 25 ms window, 10 ms hop
S = 20 * np.log10(np.abs(Z) + 1e-6)
proc = WhisperProcessor.from_pretrained("openai/whisper-tiny")
mel = proc.feature_extractor(x16[:5 * 16000], sampling_rate=16000, return_tensors="np").input_features[0]
print(f"spectrogram: {S.shape[0]} frequency bins x {S.shape[1]} frames for 5 s (10 ms hop)")
print(f"Whisper log-mel input: {mel.shape[0]} mel bins x {mel.shape[1]} frames (always padded to 30 s)")

fig, ax = plt.subplots(3, 1, figsize=(9, 7), constrained_layout=True)
tt = np.arange(5 * 16000) / 16000
ax[0].plot(tt, x16[:5 * 16000], lw=0.4, color="#1f4e79"); ax[0].set_title("1  Waveform: 16,000 numbers per second")
ax[0].set_xlim(0, 5); ax[0].set_ylabel("amplitude")
ax[1].pcolormesh(t, f / 1000, S, shading="auto", cmap="magma", vmin=S.max() - 80)
ax[1].set_title("2  Spectrogram: energy per frequency, every 10 ms"); ax[1].set_ylabel("kHz")
ax[2].imshow(mel[:, :500], aspect="auto", origin="lower", cmap="magma", extent=[0, 5, 0, 80])
ax[2].set_title("3  Log-mel spectrogram: 80 bands spaced like the cochlea (Whisper's input)")
ax[2].set_ylabel("mel band"); ax[2].set_xlabel("time (s)")
fig.savefig("waveform_to_mel.png", dpi=150)

# ---------- 2. wav2vec 2.0 shapes ----------
w2v = Wav2Vec2Model.from_pretrained("facebook/wav2vec2-base").eval()
with torch.no_grad():
    out = w2v(torch.tensor(x16[:10 * 16000], dtype=torch.float32)[None], output_hidden_states=True)
n_par = sum(p.numel() for p in w2v.parameters())
n_cnn = sum(p.numel() for p in w2v.feature_extractor.parameters())
print(f"wav2vec 2.0 base: {n_par/1e6:.1f} M parameters ({n_cnn/1e6:.1f} M in the CNN front end)")
print(f"  10 s of audio -> {out.hidden_states[0].shape[1]} frames ({out.hidden_states[0].shape[1]/10:.0f} per second), "
      f"{len(out.hidden_states)} hidden states of width {out.hidden_states[0].shape[2]}")

# ---------- 3. Whisper transcript vs aligned words ----------
def words_from_textgrid(path, t_end):
    txt = open(path).read()
    tier = txt.split('name = "words"')[1]
    ws = re.findall(r'xmin = ([\d.]+)\s+xmax = ([\d.]+)\s+text = "([^"]*)"', tier)
    return [w.lower() for a, b, w in ws if w not in ("", "sil", "sp") and float(b) <= t_end]

def norm(s):
    return re.sub(r"[^a-z' ]", " ", s.lower()).split()

def wer(ref, hyp):
    d = np.arange(len(hyp) + 1)
    for i, r in enumerate(ref, 1):
        prev, d[0] = d[0], i
        for j, h in enumerate(hyp, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (r != h))
    return d[-1] / len(ref)

clip = x16[:30 * 16000]
asr = WhisperForConditionalGeneration.from_pretrained("openai/whisper-tiny").eval()
n_asr = sum(p.numel() for p in asr.parameters())
t0 = time.time()
feats = proc(clip, sampling_rate=16000, return_tensors="pt").input_features
with torch.no_grad():
    ids = asr.generate(feats, language="en", task="transcribe")
hyp = proc.batch_decode(ids, skip_special_tokens=True)[0]
dt = time.time() - t0
ref = words_from_textgrid(tg, 30.0)
hyp_w = norm(hyp)
# compare only words up to the last reference word time: trim hypothesis to same length +/- 3
e = wer(ref, hyp_w[:len(ref) + 3])
print(f"\nWhisper tiny ({n_asr/1e6:.0f} M parameters), first 30 s, {dt:.1f} s on CPU")
# The story is a copyrighted novel, so the transcript itself is not printed.
print(f"reference words (TextGrid, ends <= 30 s): {len(ref)}; hypothesis words: {len(hyp_w)}")
print(f"word error rate: {e:.3f}")
