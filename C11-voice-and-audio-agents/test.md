# Course C11 · Voice and audio agents · Test

1. Name the four stages of a cascaded voice agent.
2. What is the advantage of a speech-to-speech model over a cascade?
3. Which latency should you measure for a voice agent?
4. Why are ASR word timestamps not enough for EEG analysis?
5. What must you do to 44.1 kHz stereo audio before a 16 kHz model?
6. Why is word error rate not enough as a quality measure?

---

## Answer key

1. Voice activity detection and endpointing, speech recognition, the language model, speech synthesis.
2. Lower latency and access to tone and prosody, which a transcript loses.
3. From the end of the user's speech to the first audio out, not the language model alone.
4. They can be off by tens of milliseconds; TRF and ERP analyses need forced alignment.
5. Convert to mono and resample to 16 kHz.
6. A low WER can still miss names, numbers and negations that change meaning; read the errors.
