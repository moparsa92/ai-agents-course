# Specialisation S · Speech, audio and the brain

How machines turn sound into representations, how those representations line up with brain
activity, and how to let an agent run a speech-tracking analysis without fooling you. Every number
comes from running the code on OpenNeuro ds004408, a 128-channel EEG dataset of people listening to
an audiobook.

| Lesson | |
|---|---|
| [S1 · How machines hear](lessons/01-how-machines-hear.md) | waveform, spectrogram and log-mel; wav2vec 2.0, HuBERT, WavLM; Whisper with a measured word error rate; audio language models |
| [S2 · How speech models line up with the brain](lessons/02-speech-models-and-the-brain.md) | TRFs and encoding models, model layers as features, decoding from EEG to speech BCIs, and a real layer-by-layer analysis with its null and control |
| [S3 · An agent that runs a speech-tracking analysis](lessons/03-agent-runs-speech-tracking.md) | tested tools, required controls, and what the agent reported |
| [Test](test.md) | eight questions with an answer key |

| Code | |
|---|---|
| `code/how_machines_hear.py` | spectrogram, log-mel, wav2vec 2.0 shapes, Whisper word error rate |
| `code/layer_encoding.py`, `code/plot_layers.py` | envelope and 13 layers as encoding models, reversed-audio control, shift null |
| `code/speech_tracking_agent.py` | the S3 agent: three tools on top of the S2 analysis |

**Next:** [Final project · A speech-neuroscience research agent](../final-project/README.md)
