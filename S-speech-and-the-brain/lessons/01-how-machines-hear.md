# S1 · How machines hear

## In plain words

A microphone gives a computer a long list of numbers: how far the air pressure moved,
16,000 times a second for speech models. Nothing in that list says "this is a vowel" or
"this is the word *fish*". Every speech model is a stack of steps that turns that list into
something more useful: energy per frequency, then short vectors that describe each 20 ms of
sound, then words, then meaning. Voice agents (C11) sit on top of these steps, and so does
the brain-encoding work in S2. If you know what each step keeps and what it throws away, you
know what an agent built on it can and cannot hear.

This lesson runs every step on the story that the listeners in OpenNeuro ds004408 heard while
their EEG was recorded. The same audio file is used in A7.2 and S2.

![Three families of speech model](../figures/speech-model-families.png)

## How it works inside

### Step 1. From waveform to spectrogram

![Waveform, spectrogram and log-mel](../figures/waveform_to_mel.png)

*The first 5 s of the story, made by `code/how_machines_hear.py`.*

- **Waveform.** The file is 44.1 kHz stereo. The script averages the two channels and resamples
  to 16 kHz, because almost every speech model was trained at that rate. 177.56 s becomes
  2,841,008 numbers.
- **Spectrogram.** A short-time Fourier transform cuts the signal into 25 ms windows that start
  every 10 ms and measures the energy at each frequency. With a 400-sample window you get 201
  frequency bins; 5 s gives 501 frames. Vowels show up as horizontal stripes (harmonics of the
  voice pitch and the formants), fricatives like *s* as noise above 4 kHz, and stops as short
  vertical bursts.
- **Log-mel spectrogram.** The cochlea does not space frequencies evenly: it resolves low
  frequencies finely and high frequencies coarsely. The mel scale copies that, pooling the 201
  bins into 80 bands, and the log copies the ear's compression of loudness. Whisper reads exactly
  this: 80 mel bands by 3,000 frames, and it always pads or cuts the input to 30 s.

The log-mel image is already a crude model of the auditory periphery. That is why the envelope
and the spectrogram are the standard baseline features in speech-tracking studies.

### Step 2. Self-supervised encoders: wav2vec 2.0, HuBERT, WavLM

These models learn from audio alone, with no transcripts.

| Part | wav2vec 2.0 base, measured by the script |
|---|---|
| Input | raw waveform at 16 kHz |
| Feature encoder | 7 convolution layers, 4.2 M parameters; one output frame every 20 ms (499 frames for 10 s, so 50 per second) |
| Context network | 12 Transformer layers, each frame a vector of 768 numbers |
| Hidden states you can read out | 13 (the CNN output plus each of the 12 layers) |
| Total size | 94.4 M parameters |

Training hides (masks) spans of frames and asks the Transformer to identify what was hidden.
wav2vec 2.0 (Baevski and colleagues, 2020) does this with a contrastive loss against quantised
versions of the true frames. HuBERT (Hsu and colleagues, 2021) first clusters the audio with
k-means and then predicts the cluster label of each masked frame, which works like predicting
discrete "pseudo-phones". WavLM (Chen and colleagues, 2022) adds overlapping speakers and noise
to the input, so it also learns to separate voices.

What this gives you is a hierarchy. Probing studies keep finding the same pattern: early layers
carry acoustic detail close to the spectrogram, middle layers carry phonetic and phonemic
information, and the last layers of a model that was never fine-tuned drift back toward whatever
the training objective needed. S2 uses exactly this hierarchy as a set of candidate features for
the EEG.

### Step 3. Speech recognisers: Whisper and friends

A recogniser is trained on paired audio and text. Whisper (Radford and colleagues, OpenAI) is an
encoder-decoder Transformer: the encoder reads the log-mel image, the decoder writes text tokens
one at a time, like a language model that looks at the audio. It was trained on about 680,000
hours of weakly labelled web audio, which is why it copes with accents and noise but also why it
sometimes writes text that is fluent and wrong when the audio is unclear. Other families use CTC
(connectionist temporal classification), which labels every frame and merges repeats; they cannot
invent words that were never spoken as easily, but they need a separate language model to spell
well.

The script runs the smallest Whisper (38 M parameters) on the first 30 s and compares it with the
forced-alignment transcript in the dataset's TextGrid file.

| Measure | Result |
|---|---|
| Reference words in the first 30 s | 105 |
| Words Whisper wrote | 101 |
| Word error rate | 0.086 (9 errors) |
| Time on 4 CPU cores | 140 s while other jobs were running |

Five of the nine errors are not hearing errors. The reference spells numbers as words and Whisper
writes digits, which costs four errors, and a Spanish word in the story is spelled differently.
So before you compare a transcript with anything, normalise both sides: numbers, punctuation,
case. A word error rate with no normalisation is a number about formatting, not about hearing.

The transcript itself is not printed in the course because the story is a copyrighted novel.
Run the script on your own copy to see it.

### Step 4. Audio language models and voice agents

An audio language model joins an audio encoder (often Whisper-like) to a large language model
through a small projection layer, so the LLM receives audio vectors in the same space as word
embeddings. GPT realtime models, Gemini Live and open models such as Qwen-Audio work this way.
Some of them also produce speech directly, which removes the speech-to-text and text-to-speech
hops of the older cascaded voice agent. C11 builds both designs and measures where the time goes.
For an agent the key fact is that the audio model can still call tools: a voice agent is the same
loop as every other agent in this course, with a different first and last layer.

## Which representation for which job

| Job | Use | Why |
|---|---|---|
| Speech tracking with EEG or MEG | envelope, spectrogram, onsets | interpretable, the standard baseline every reviewer expects |
| Asking *which level* the brain tracks | layers of wav2vec 2.0, HuBERT or WavLM | a graded hierarchy from acoustic to phonetic (S2) |
| Word onsets and surprisal regressors | forced alignment (Montreal Forced Aligner), then a language model | Whisper's own word times are approximate |
| Transcribing interviews or patient speech | Whisper large or a hosted ASR with a data agreement | accuracy; check the data rules in A7.8 |
| A voice agent | audio LLM, or ASR + LLM + TTS | C11 compares the two |

## Hands-on

```bash
pip install transformers torch soundfile scipy matplotlib
python code/how_machines_hear.py path/to/audio01.wav path/to/audio01.TextGrid
```

`get_data.py` in A7.2 downloads the audio and TextGrid from OpenNeuro ds004408. Expected output is
in `code/how_machines_hear_output.txt`. The first run downloads about 500 MB of model weights.

## Common mistakes

- **Feeding 44.1 kHz audio into a 16 kHz model.** The model does not complain; it just hears a
  slowed, low-pitched voice. Always resample.
- **Reading layer 12 as "the best" layer.** For a model that was not fine-tuned, the top layer is
  shaped by the training task, and middle layers are often closer to phonetics.
- **Trusting Whisper's timestamps as word onsets.** Use forced alignment when timing matters at the
  scale of tens of milliseconds, as it does for EEG.
- **Comparing word error rates without normalising text.** Above, more than half of the errors came
  from formatting.

## Exercises

1. Change the STFT window from 25 ms to 5 ms and plot again. What happens to the harmonics and to
   the stop bursts, and why?
2. Run Whisper on 30 s from the middle of the story. Normalise numbers to words before scoring and
   report the new word error rate.
3. Compute the cosine similarity between consecutive frames for layer 1 and layer 8 of wav2vec 2.0.
   Which layer changes faster, and what does that suggest about the time scale each layer encodes?

## Read more

- Baevski, Zhou, Mohamed, Auli. wav2vec 2.0: a framework for self-supervised learning of speech
  representations. NeurIPS 2020.
- Hsu and colleagues. HuBERT: self-supervised speech representation learning by masked prediction
  of hidden units. IEEE/ACM TASLP 2021.
- Chen and colleagues. WavLM: large-scale self-supervised pre-training for full stack speech
  processing. IEEE JSTSP 2022.
- Radford and colleagues. Robust speech recognition via large-scale weak supervision (Whisper).
  ICML 2023.
- Graves and colleagues. Connectionist temporal classification. ICML 2006.

**Next:** [S2 · How speech models line up with the brain](02-speech-models-and-the-brain.md)
