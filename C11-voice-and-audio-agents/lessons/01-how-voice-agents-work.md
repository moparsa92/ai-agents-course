# C11.1 How voice agents and audio language models work

## In plain words

A voice agent is an agent you talk to, and that talks back. Inside, it is the same loop as every other agent in this course, with two extra problems: **turning sound into something the model can use, and back**, and **doing it fast enough that the conversation feels natural**.

People are extraordinarily fast at taking turns. Across ten languages, the typical gap between one speaker stopping and the next starting is around 200 milliseconds (Stivers et al., 2009), which is shorter than the time it takes to plan a word, so listeners predict the end of a turn before it comes. Any voice agent is judged against that standard, whether its builders know it or not. Speech and language researchers have an unusual advantage here: you already know the science of turn-taking, prosody and speech perception that the engineers are rediscovering.

There are two ways to build a voice agent. The hands-on at the end measures the first one.

![Two ways to build a voice agent](../figures/voice-agents.png)

## How it works inside

### Design 1: the cascade (pipeline)

Four separate models in a row:

| Stage | Job | Typical models | Where the time goes |
|---|---|---|---|
| **VAD** (voice activity detection) | is someone speaking right now? when did they stop? | Silero VAD, WebRTC VAD | the **endpointing** wait: how much silence counts as "done" (often 300–800 ms) |
| **ASR** (speech recognition) | audio → text | Whisper and its faster variants, streaming cloud ASR | streaming ASR has text almost ready at the end; batch ASR starts only then |
| **LLM** (the agent) | text → reply, with tools | any model from this course | time to first token, plus any tool calls |
| **TTS** (speech synthesis) | text → audio | neural TTS, cloud voices | time to the first audio chunk |

Its strengths are the reasons most production voice agents still use it: every stage can be swapped and tested on its own, the transcript is there for logs and evaluation, and the LLM can be any model, with any tools. Its weaknesses: the delays add up, and everything that is not words is thrown away at the ASR step: tone of voice, hesitation, emphasis, laughter, who is speaking.

Total latency is roughly: endpointing wait + ASR finish + LLM time to first token + TTS time to first audio + network. Each term is a design choice. Streaming everything (partial transcripts into the LLM, LLM tokens into TTS sentence by sentence) is how cascades get close to one second.

### Design 2: speech-to-speech (native audio models)

One model takes audio in and produces audio out. Inside, audio is turned into tokens, just as text is (Course B2):

1. An **audio encoder** turns the waveform into a sequence of vectors, typically one every 20–80 ms. Whisper's encoder is the most reused one: it converts 16 kHz audio to a log-Mel spectrogram (80 or 128 frequency bands, 10 ms hop) and passes it through transformer layers.
2. An **adapter** (a small projection, sometimes with pooling to shorten the sequence) maps those vectors into the language model's embedding space, so that to the LLM they look like extra "words".
3. The **LLM** reads audio tokens and text tokens together, in one sequence, with the same attention mechanism as always (B3).
4. For audio output, the model predicts **discrete audio codes** from a neural codec (residual vector quantisation: each 80 ms frame becomes a few code numbers), and the codec's decoder turns codes back into a waveform.

Models built this way include research systems such as SALMONN and Qwen2-Audio (audio in, text out), Moshi (full duplex: it listens and speaks at the same time, on two streams), and commercial real-time APIs from OpenAI and Google (the OpenAI Realtime API and the Gemini Live API). Their advantages: lower latency, and they can hear and produce prosody, emotion and non-speech sounds. Their disadvantages: harder to evaluate stage by stage, fewer model choices, tool use and instruction following that can lag behind text models, and a higher price per minute.

### Turn-taking: the hardest part

Deciding *when to speak* is where most voice agents feel wrong.

| Problem | What happens | Common fixes |
|---|---|---|
| Endpointing too eager | the agent cuts in during a pause in the middle of a sentence | longer silence threshold; a **semantic** end-of-turn model that also reads the words so far |
| Endpointing too slow | long, awkward silences | shorter threshold; start the LLM speculatively on partial text |
| **Barge-in** | the user interrupts and the agent keeps talking | VAD keeps running while the agent speaks; stop TTS at once and tell the LLM what was actually heard |
| Backchannels ("mm-hm", "yeah") | treated as an interruption | classify short utterances; full-duplex models handle them natively |
| Echo | the agent hears itself through the speaker | acoustic echo cancellation, or headphones |

If you study turn-taking, prosody or conversational speech, these are open research problems, and the engineering teams building voice agents need your measurements.

### Frameworks and platforms

| Tool | What it is |
|---|---|
| **Pipecat** | open-source Python framework for voice and multimodal pipelines; plug in VAD, ASR, LLM and TTS services |
| **LiveKit Agents** | open-source framework on top of the LiveKit real-time audio/video platform; turn detection, telephony |
| OpenAI Realtime API, Gemini Live API | hosted speech-to-speech models over WebSocket or WebRTC |
| Cloud speech services (AWS, Azure, Google) | ASR and TTS as managed services, also inside each cloud's agent platform (Track E) |

### Where audio agents help in speech and hearing research

| Use | What the agent does | Check you must keep |
|---|---|---|
| Transcribing and aligning stimuli | ASR, then forced alignment to get word and phone onsets for TRF and ERP analysis | ASR word times are not alignment times; the hands-on below measures the difference |
| Annotating corpora | segments, labels speakers, flags disfluencies, writes TextGrids | inter-rater agreement against a human annotator on a sample |
| Running spoken experiments | a voice agent as a consistent interlocutor in a dialogue study | log every turn with timestamps; report its latency like any stimulus property |
| Querying your own data by voice in the lab | "how many trials did participant 12 finish?" | read-only tools, as in every course before this one |
| Accessibility | spoken interfaces for participants who cannot use a screen | test with the actual population |

## Hands-on · The listening half, measured on real speech

`code/c11_asr_eval.py` runs Whisper models of four sizes on the ds004408 audiobook stimulus (177.5 s) and compares them with the dataset's own forced alignment (581 words with onsets). For each size it measures speed (real-time factor on your CPU), word error rate with the error types, and how far Whisper's word onsets are from the aligned onsets. It also checks how well Silero VAD finds the pauses.

```bash
cd code
python c11_asr_eval.py tiny base       # or leave out the sizes to run all four
```

Read the onset differences before anything else. If they are tens of milliseconds, ASR timestamps are not good enough for TRF or ERP analysis, and you need a forced aligner, which is the point of the "Common mistakes" table above.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Measuring only the LLM's latency | the user waits for endpointing + ASR + LLM + TTS | measure from end of speech to first audio out |
| Feeding 44.1 kHz stereo to a 16 kHz model | wrong pitch and speed, or an error | resample to 16 kHz mono first |
| Trusting ASR word timestamps for EEG analysis | onsets off by tens of milliseconds | forced alignment (Montreal Forced Aligner, Prosodylab-Aligner, WhisperX's alignment step) |
| Treating WER as the only quality number | a "low" WER can still miss names, numbers and negations | read the errors; count the ones that change meaning |
| Sending participant voices to a cloud API by default | possible protocol violation (C9) | local models (this lesson runs on a laptop CPU), or check your IRB first |

## Exercises

1. Record yourself asking a question. Measure, by hand in Praat, the gap from your last word to when a voice assistant on your phone starts replying. How does it compare to the 200 ms human gap?
2. Write the latency budget for a lab voice agent: give each of the four stages a number in milliseconds so the total is under 1 second. Which stage is hardest to shrink?
3. Name three things in a participant's speech that a cascade loses at the ASR step. Which of them matter for your research?

## Read more

- Stivers et al., *Universals and cultural variation in turn-taking in conversation*, PNAS 106(26), 2009
- Levinson and Torreira, *Timing in turn-taking and its implications for processing models of language*, Frontiers in Psychology, 2015
- Radford et al., *Robust Speech Recognition via Large-Scale Weak Supervision* (Whisper), arXiv:2212.04356
- Tang et al., *SALMONN: Towards Generic Hearing Abilities for Large Language Models*, arXiv:2310.13289
- Chu et al., *Qwen2-Audio Technical Report*, arXiv:2407.10759
- Défossez et al., *Moshi: a speech-text foundation model for real-time dialogue*, arXiv:2410.00037
- Bain et al., *WhisperX: Time-Accurate Speech Transcription of Long-Form Audio*, arXiv:2303.00747
- Pipecat and LiveKit Agents documentation

**Next:** [Course C12 · Agents over databases](../../C12-agents-over-databases/README.md)
