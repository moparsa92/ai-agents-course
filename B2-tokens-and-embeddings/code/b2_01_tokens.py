"""Lesson B2.1: tokens. Part 1 trains a tiny BPE tokenizer from scratch.
Part 2 looks at the real tokenizers used by GPT-2, GPT-4 and GPT-4o.

Run:  python b2_01_tokens.py
Needs: pip install tiktoken   (it downloads the tokenizer files once)
"""
from collections import Counter

# ---------------------------------------------------------------- Part 1: BPE from scratch
corpus = ("the eeg recorded the speech envelope . the eeg tracked the envelope of speech . "
          "speech tracking in the eeg increased . the listener tracked speech envelopes . "
          "neural tracking of speech is stronger when the listener attends to speech .")

# start: every word is a sequence of single characters, with a marker for the word end
words = Counter(corpus.split())
vocab = {tuple(w) + ("</w>",): n for w, n in words.items()}

def pair_counts(vocab):
    c = Counter()
    for symbols, n in vocab.items():
        for a, b in zip(symbols, symbols[1:]):
            c[(a, b)] += n
    return c

def merge(vocab, pair):
    out = {}
    for symbols, n in vocab.items():
        s, i = [], 0
        while i < len(symbols):
            if i < len(symbols) - 1 and (symbols[i], symbols[i + 1]) == pair:
                s.append(symbols[i] + symbols[i + 1]); i += 2
            else:
                s.append(symbols[i]); i += 1
        out[tuple(s)] = n
    return out

print("PART 1: learning BPE merges from a 41-word corpus")
merges = []
for step in range(1, 16):
    counts = pair_counts(vocab)
    best, freq = counts.most_common(1)[0]
    vocab = merge(vocab, best)
    merges.append(best)
    print(f"  merge {step:>2}: {best[0]!r:>10} + {best[1]!r:<8} -> {best[0]+best[1]!r:<14} (seen {freq} times)")

def encode(word):
    symbols = list(word) + ["</w>"]
    for pair in merges:                      # apply merges in the order they were learned
        symbols = list(merge({tuple(symbols): 1}, pair).keys())[0]
    return symbols

for w in ["speech", "tracking", "envelope", "spectrogram"]:
    print(f"  {w!r:>14} -> {encode(w)}")

# ---------------------------------------------------------------- Part 2: real tokenizers
import tiktoken
encs = {"GPT-2 (2019)": "gpt2", "GPT-4 (cl100k_base)": "cl100k_base", "GPT-4o family (o200k_base)": "o200k_base"}
samples = {
    "English sentence": "The EEG tracked the speech envelope during listening.",
    "Persian sentence": "الکتروانسفالوگرافی پوش گفتار را دنبال کرد.",
    "Number": "3.14159265358979",
    "EEG channel list": "Fp1,Fp2,F7,F3,Fz,F4,F8,T7,C3,Cz,C4,T8,P7,P3,Pz,P4,P8,O1,O2",
    "Python code": "raw.filter(l_freq=1.0, h_freq=40.0)",
}
print("\nPART 2: number of tokens per text")
print(f"  {'text':<18}" + "".join(f"{k:>32}" for k in encs))
for name, text in samples.items():
    row = [len(tiktoken.get_encoding(e).encode(text)) for e in encs.values()]
    print(f"  {name:<18}" + "".join(f"{n:>32}" for n in row))
for k, e in encs.items():
    print(f"  vocabulary size of {k}: {tiktoken.get_encoding(e).n_vocab:,}")

enc = tiktoken.get_encoding("o200k_base")
for text in ["The EEG tracked the speech envelope during listening.", " strawberry", "Strawberry",
             "3.14159265358979", "Fp1,Fp2,F7"]:
    ids = enc.encode(text)
    print(f"\n  {text!r}\n    ids:    {ids}\n    pieces: {[enc.decode([i]) for i in ids]}")
