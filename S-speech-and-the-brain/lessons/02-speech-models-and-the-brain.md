# S2 · How speech models line up with the brain, and how speech is decoded from it

## In plain words

When you listen to a story, activity in your auditory cortex rises and falls with the sound.
EEG and MEG pick up a slow echo of this: the low-frequency signal follows the loudness contour
of speech (the **envelope**) with a delay of about 100 to 200 ms. Measuring that echo is called
**speech tracking**, and it is the basis of a large literature on attention, hearing loss,
ageing, language learning and disorders of consciousness.

Self-supervised speech models (S1) offer a new kind of feature. Instead of asking "does the
brain follow the loudness?", you can ask "does the brain follow layer 3 better than layer 9?",
which is a question about *what level of processing* the signal reflects. The same features
also run the other way, as targets for **decoding**: reading out which speech someone heard, or
what a paralysed person is trying to say, from brain activity.

This lesson runs the encoding analysis on one listener from ds004408 and shows, honestly, what
three minutes of EEG can and cannot tell you.

![The encoding model](../figures/encoding-model.png)

## How it works inside

### Encoding models (forward models, TRFs)

A temporal response function (TRF) is a linear filter from a stimulus feature to the EEG:

EEG(t, channel) = Σ over lags τ of w(τ, channel) × feature(t − τ) + noise

You make copies of the feature shifted by each lag (here 0 to 400 ms at 64 Hz, 26 copies), stack
them as columns of a design matrix, and fit the weights with **ridge regression**, which shrinks
the weights toward zero to stop the fit chasing noise. The strength of the shrinkage (alpha) is
chosen on data the final test never sees. The model is then judged by **prediction**: correlate
the predicted EEG with real EEG on held-out data. A good feature predicts better.

The mTRF toolbox (Crosse and colleagues, 2016) made this the standard method. Its key results
on this kind of data: the envelope predicts EEG; adding phonetic features improves prediction
beyond the envelope (Di Liberto, O'Sullivan and Lalor, 2015); and word-level semantic
dissimilarity produces an N400-like response that disappears when the listener does not
understand (Broderick and colleagues, 2018).

### Model layers as features

With a deep network, each layer gives a feature set. Fit one encoding model per layer and plot
prediction against depth. Studies with fMRI and intracranial recordings have found that this
curve has structure:

| Study | Recording | Main finding |
|---|---|---|
| Kell and colleagues, Neuron 2018 | fMRI | a network trained on speech and music tasks predicts primary auditory cortex from middle layers and non-primary cortex from later layers |
| Millet and colleagues, NeurIPS 2022 | fMRI, 400+ people | wav2vec 2.0 trained on only 600 hours of speech already maps onto the cortical hierarchy; layers align with regions from Heschl's gyrus outward |
| Vaidya, Jain and Huth, ICML 2022 | fMRI | self-supervised audio models explain cortical responses well, with intermediate layers best for much of auditory cortex |
| Li and colleagues (Chang lab), Nature Neuroscience 2023 | ECoG and single units | layer-wise similarity between deep speech models and the auditory pathway, strongest for models trained on the listener's language |
| Goldstein and colleagues, Nature Neuroscience 2022 | ECoG | brain activity before a word is heard reflects next-word prediction, as in language models |
| Caucheteux and King, Communications Biology 2022 | fMRI and MEG | language-model activations predict brain responses, best in middle layers |

Two warnings that every one of these papers discusses. First, a layer that predicts better shares
more variance with the brain at those lags; that is not evidence that the brain computes the same
thing. Second, deep features are high-dimensional and correlated with simpler ones, so a fair
comparison asks what a layer adds **on top of** the envelope or spectrogram (variance
partitioning, or banded ridge with separate shrinkage per feature set).

### Decoding

Decoding fits the reverse mapping, from brain to stimulus.

| Level | Example | Recording |
|---|---|---|
| Envelope reconstruction | which of two talkers a listener attends to, from about a minute of EEG (O'Sullivan and colleagues, Cerebral Cortex 2015) | EEG |
| Segment identification | which 3 s of speech, out of more than a thousand, a person heard, using a contrastive model on top of wav2vec 2.0 features (Défossez and colleagues, Nature Machine Intelligence 2023); well above chance with MEG, much weaker with EEG | MEG, EEG |
| Meaning | the gist of a story reconstructed as new sentences (Tang and colleagues, Nature Neuroscience 2023); needs hours of training data per person and the person's cooperation | fMRI |
| Attempted speech in paralysis | 62 words per minute (Willett and colleagues, Nature 2023), 78 words per minute with a talking avatar (Metzger and colleagues, Nature 2023), about 97 % word accuracy over months (Card and colleagues, NEJM 2024) | intracortical arrays, ECoG |
| Speech synthesis | intelligible sentences from articulatory decoding (Anumanchipalli, Chartier and Chang, Nature 2019) | ECoG |

The pattern is clear: the closer the electrodes are to the cortex and the more data per person, the
more detailed the decoding. Non-invasive EEG supports attention decoding and coarse identification,
not reading thoughts.

## The analysis on one listener

[`code/layer_encoding.py`](../code/layer_encoding.py) takes the cleaned recording from A7.2
(`clean_raw.fif`: cropped to the audio, 1–40 Hz, average reference), filters it to 1–8 Hz, resamples
to 64 Hz, and fits:

1. the envelope (1 feature × 26 lags = 26 weights per channel);
2. each of the 13 hidden states of wav2vec 2.0 base, reduced to 16 principal components
   (16 × 26 = 416 weights per channel);
3. a control: layer 6 computed on the audio played backwards and then flipped back in time, which
   keeps the timing and loudness but destroys the phonetic content.

Evaluation: 5 contiguous folds; inside each training set, alpha is chosen on its last 20 %; r is
averaged over the 128 channels. For the envelope, a null distribution from 100 circular shifts
(10 to 160 s) of the envelope.

![Results by layer](../figures/layer_encoding.png)

| Feature set | Mean r, 128 channels |
|---|---|
| Envelope | 0.022 |
| Envelope, circular-shift null | mean −0.003, 95th percentile 0.020, **p = 0.05** |
| Best layer (layer 0, the CNN output) | 0.005 |
| Layers 1 to 12 | −0.008 to −0.033 |
| Layer 6 on reversed audio (control) | −0.002 |

Full output: [`code/layer_encoding_output.txt`](../code/layer_encoding_output.txt). It takes under a
minute on a laptop once the wav2vec 2.0 features are cached.

### Reading the result honestly

- **The envelope effect is borderline.** r = 0.022 is in the usual range for single-listener EEG,
  but with 178 s it is right at the edge of the null distribution. Published envelope-tracking
  studies use 10 to 60 minutes per listener and many listeners.
- **No layer beats the envelope, and most are below zero.** A negative held-out r means the model
  learned noise in the training folds. The layer models have 16 times more weights than the
  envelope model and only about 140 s to learn them from. Widening the ridge grid from 10^5 to 10^9
  (the first run is kept in the code folder) helped a little and did not change the picture.
- **The control is as good as the real layers.** So this data cannot say anything about which
  layer the brain "prefers". The claim in the literature is not wrong; this dataset is too small to
  test it.

This is the most useful outcome a beginner can get, because it is what happens in real projects:
an elegant feature space, a small dataset, and a result that is a story about statistical power.
An agent that ran this analysis and reported "layer 0 tracks the brain best" would be reporting
noise. S3 builds an agent that reports the null and the control along with the numbers.

## Doing it properly

1. **Use all the data.** ds004408 has 20 runs of about 3 minutes per participant. Concatenate runs,
   keep whole runs in each fold, and repeat for every participant.
2. **Fit the envelope plus a layer together** and report the gain over the envelope alone, not the
   layer alone.
3. **Use fewer dimensions** (2 to 4 PCs) or banded ridge, so a layer does not need 400 weights per
   channel.
4. **Test at the group level**: one r per participant per feature, then a paired test or a
   permutation test across participants.
5. **Pre-register the layer comparison** if you plan to publish it; the 13 layers are 13 chances to
   find something by luck.

## Exercises

1. Run the script with `N_PC = 2`. Do any layers move above zero?
2. Add the envelope to every layer's design matrix and report r(envelope + layer) − r(envelope).
3. Download three more runs of `sub-001` with `get_data.py` and repeat. How does the envelope p-value
   change with 4 times the data?
4. Replace the 1–8 Hz band with 1–4 Hz (delta) and 4–8 Hz (theta) separately. Which band carries the
   envelope tracking here?

## Read more

- Crosse, Di Liberto, Bednar, Lalor. The multivariate temporal response function (mTRF) toolbox.
  Frontiers in Human Neuroscience 2016.
- Ding and Simon. Emergence of neural encoding of auditory objects while listening to competing
  speakers. PNAS 2012.
- Di Liberto, O'Sullivan, Lalor. Low-frequency cortical entrainment to speech reflects phoneme-level
  processing. Current Biology 2015.
- Broderick, Anderson, Di Liberto, Crosse, Lalor. Electrophysiological correlates of semantic
  dissimilarity reflect the comprehension of natural, narrative speech. Current Biology 2018.
- Millet and colleagues. Toward a realistic model of speech processing in the brain with
  self-supervised learning. NeurIPS 2022.
- Défossez, Caucheteux, Rapin, Kabeli, King. Decoding speech perception from non-invasive brain
  recordings. Nature Machine Intelligence 2023.
- Tang, LeBel, Jain, Huth. Semantic reconstruction of continuous language from non-invasive brain
  recordings. Nature Neuroscience 2023.
- Willett and colleagues; Metzger and colleagues. Speech neuroprostheses. Nature 2023 (two papers).

**Next:** [S3 · An agent that runs a speech-tracking analysis](03-agent-runs-speech-tracking.md)
