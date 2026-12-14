"""Figures for Track S: the speech model stack, and the encoding-model analysis."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]

# ---------- 1. three families of speech model ----------
s = S(1500, 820)
s.t(750, 50, "Three ways a machine turns sound into something useful", 28, 800, "#0f172a", "middle")
s.t(750, 82, "All three start from the same waveform. They differ in what they are trained to predict.", 17, 400, "#475569", "middle")
cols = [
    ("Self-supervised encoder", "wav2vec 2.0, HuBERT, WavLM", BLUE, BLUE_L,
     ["waveform, 16 kHz", "7-layer CNN: 20 ms frames (50 per s)", "12 or 24 Transformer layers",
      "trained to fill in masked frames", "output: a 768-number vector", "every 20 ms, per layer"],
     "Use: features for brain encoding, phoneme probes"),
    ("Speech recogniser", "Whisper, Conformer-CTC, Parakeet", TEAL, TEAL_L,
     ["waveform, 16 kHz", "log-mel spectrogram, 80 bands", "Transformer encoder",
      "Transformer decoder writes tokens", "trained on paired audio + text", "output: words, with times"],
     "Use: transcripts, word onsets, ASR in voice agents"),
    ("Audio language model", "GPT realtime, Gemini Live, Qwen-Audio", VIO, VIO_L,
     ["waveform or audio tokens", "audio encoder (often Whisper-like)", "projector into the LLM's space",
      "large language model", "can call tools like any agent", "output: text or speech"],
     "Use: voice agents, questions about a recording"),
]
for i, (title, names, col, fill, steps, use) in enumerate(cols):
    x = 60 + i * 480
    s.rect(x, 120, 440, 640, fill, col, 2, 16)
    s.t(x + 220, 160, title, 22, 800, "#0f172a", "middle")
    s.t(x + 220, 188, names, 15, 500, "#475569", "middle")
    for j, st in enumerate(steps):
        y = 220 + j * 78
        s.rect(x + 30, y, 380, 52, "#ffffff", col, 1.5, 10)
        s.t(x + 220, y + 32, st, 16, 600, "#0f172a", "middle")
        if j < len(steps) - 1:
            s.arrow(f"M{x+220} {y+52} V{y+76}", col=col)
    s.t(x + 220, 730, use, 15, 700, col, "middle")
s.save(f"{out}/speech-model-families")

# ---------- 2. the encoding-model analysis ----------
s = S(1500, 620)
s.t(750, 50, "An encoding model: predict the EEG from features of the sound", 28, 800, "#0f172a", "middle")
s.t(750, 82, "Same recipe for the envelope and for every model layer. Only the features change.", 17, 400, "#475569", "middle")
boxes = [
    (115, "Story audio", "177 s, one speaker", SLT, SLT_L),
    (385, "Features", "envelope, or layer L of\nwav2vec 2.0 (16 PCs)", BLUE, BLUE_L),
    (655, "Time lags", "0 to 400 ms\n(26 copies at 64 Hz)", AMB, AMB_L),
    (925, "Ridge regression", "strength picked on\ntraining data only", VIO, VIO_L),
    (1195, "Held-out EEG", "r per channel,\n5 contiguous folds", TEAL, TEAL_L),
]
for x, a, b, col, fill in boxes:
    s.rect(x, 150, 250, 150, fill, col, 2, 14)
    s.t(x + 125, 200, a, 20, 800, "#0f172a", "middle")
    for k, line in enumerate(b.split("\n")):
        s.t(x + 125, 235 + k * 24, line, 15, 400, "#334155", "middle")
for x in (365, 635, 905, 1175):
    s.arrow(f"M{x} 225 H{x+18}")
s.rect(60, 360, 1380, 200, "#fff", SLT, 1.5, 14)
s.t(90, 400, "What the comparison can and cannot say", 19, 800, "#0f172a")
lines = ["A layer that predicts better shares more variance with the EEG at those lags. It does not mean the brain computes that layer.",
         "The control (layer features from reversed audio, flipped back in time) keeps the timing but breaks the content.",
         "One listener and three minutes give a noisy ranking. Real studies use many listeners, hours of speech and permutation tests."]
for k, l in enumerate(lines):
    s.t(90, 440 + k * 36, "•  " + l, 16, 400, "#334155")
s.save(f"{out}/encoding-model")
print("ok")
