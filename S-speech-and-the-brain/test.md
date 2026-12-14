# Specialisation S · Test

1. Why must audio be resampled to 16 kHz before it goes into wav2vec 2.0 or Whisper, and what happens if you forget?
2. What does the log-mel spectrogram imitate, and which model reads it directly?
3. wav2vec 2.0 base: how many frames per second, how many hidden states, and how wide is each?
4. Whisper tiny had a word error rate of 0.086 on the first 30 s. Why is that number misleading as a measure of hearing?
5. What is a temporal response function, and how is an encoding model judged?
6. In S2, most wav2vec 2.0 layers had a negative held-out r. What does that mean, and what is the main cause here?
7. What does the reversed-audio control keep and what does it destroy, and why is it needed?
8. Rank envelope reconstruction from EEG, segment identification from MEG, and attempted-speech decoding from intracortical arrays by how much detail they recover, and say why.

---

## Answer key

1. They were trained at 16 kHz. A 44.1 kHz signal read as 16 kHz plays nearly three times too slow and low; the model does not complain, it just hears the wrong thing.
2. The cochlea: fine resolution at low frequencies, coarse at high ones, and compressed loudness. Whisper reads 80 mel bands (more in its newest large model).
3. 50 frames per second (one per 20 ms), 13 hidden states (CNN output plus 12 Transformer layers), 768 numbers each.
4. Five of the nine errors were formatting: numbers as digits against spelled-out words, and one spelling of a foreign word. Normalise text before scoring.
5. A linear filter from a stimulus feature, at a range of lags, to each EEG channel, fitted with ridge regression. It is judged by correlating its prediction with held-out EEG.
6. The model predicted held-out data worse than a flat line: it fitted noise. Each layer model had 416 weights per channel and only about 140 s of training data per fold.
7. It keeps the timing and loudness profile but breaks the phonetic content. Without it, a layer could look good only because it tracks loudness, which the envelope already captures.
8. Intracortical attempted speech (word-level, tens of words per minute) > MEG segment identification (which of many 3 s clips) > EEG envelope reconstruction (attention, coarse tracking). Closer electrodes and more data per person give more detail.
