# Lesson C1.1 · One call to a language model, measured

## In plain words

Every agent in this course, however clever it looks, is built from one operation
repeated many times: **send a request to a language model and read the response.**
Track C builds agents from scratch, so it starts here, with that one call, taken apart
completely.

To see everything with nothing hidden, this lesson runs a small open model,
Qwen2.5-1.5B-Instruct, **on your own computer**. You need no account and no key, and
nothing leaves your machine. The cloud APIs in Lesson C1.2 work the same way. The only
difference is that their servers do the middle part.

You will measure five things:

1. what the model actually receives;
2. what comes back;
3. whether the model remembers your last message (it doesn't);
4. what temperature and the random seed do;
5. what happens when you don't give it enough room to answer.

![One call to a language model](../figures/one-call.png)

## How it works inside

### 1. What the model receives

You write a list of **messages**, each with a **role**:

```python
messages = [
    {"role": "system", "content": "You are a careful assistant for an EEG lab. Answer in at most three sentences."},
    {"role": "user",   "content": "What is a temporal response function (TRF) in speech EEG research?"},
]
```

The model never sees this list. A **chat template** (Lesson B4.2) first turns it into one
long piece of text with special marker tokens. This is the exact text Qwen received:

```
<|im_start|>system
You are a careful assistant for an EEG lab. Answer in at most three sentences.<|im_end|>
<|im_start|>user
What is a temporal response function (TRF) in speech EEG research?<|im_end|>
<|im_start|>assistant
```

That text is 45 tokens. The last line is an open assistant turn. The model's only job is
to continue the text from there, one token at a time (Lessons B3.4 and B4.2), until it
writes the end-of-turn token `<|im_end|>`.

The three roles mean:

| Role | Who writes it | What it is for |
|---|---|---|
| `system` | you, the developer | standing rules: who the assistant is, its limits, the output format |
| `user` | the person, or your program | the request |
| `assistant` | the model (or you, when you resend its earlier replies) | the replies |

Cloud APIs have a fourth kind of content, **tool results**, which Course C2 adds.

### 2. What comes back

The script wraps the model in a function that returns the same fields a cloud API does:

```python
{'text': 'A temporal response function (TRF) in speech EEG research refers to the time
          course of changes in brain activity that occur as a result of processing
          auditory input ... ',
 'stop_reason': 'end_turn',
 'usage': {'input_tokens': 45, 'output_tokens': 71},
 'seconds': 13.1}
```

- **text.** The answer. Read it as a scientist would: it is vague and partly wrong. A TRF
  is a linear filter, estimated by regularised regression, that maps a stimulus feature
  (for example the speech envelope) onto the EEG at a range of time lags. The answer
  doesn't say "linear", "regression" or "lag". A 1.5B model knows the words around a
  topic better than the topic.
- **stop_reason.** *Why* it stopped. `end_turn` means the model chose to stop. Always
  check this field (see section 5).
- **usage.** 45 tokens in, 71 out. Cloud providers bill these two numbers, at different
  prices: output tokens usually cost several times more than input tokens.
- **seconds.** 13.1 s, which is **5.4 output tokens per second** on this laptop CPU.
  Cloud models usually run many times faster on GPUs. Speed matters for agents, because
  an agent makes many calls.

### 3. The model does not remember

This is the most important fact in this lesson. The script tells the model a participant
code and a sampling rate, then asks for them back in a **new call**:

| | What was sent | The model's reply |
|---|---|---|
| Turn 1 | system + "My participant code is P-0417 and the recording is 128 channels at 512 Hz." | "Your participant's code is P-0417 ... 128 channels sampled at a rate of 512 Hz ..." |
| Turn 2, history **not** resent | system + "What was the participant code and the sampling rate I gave you?" | "I'm sorry, but as an AI language model, I do not have access to any specific information about participants ..." |
| Turn 2, history resent | system + turn 1 + the model's reply + the question | "The participant code provided was P-0417, and the sampling rate was 512 Hz." |

A language model is a function. It has no memory between calls. When ChatGPT or Claude
"remembers" what you said a minute ago, it is because their program **resends the whole
conversation** with every new message. Your agent must do the same.

That has a cost: turn 1 was 56 input tokens; turn 2 with the history was **139**. Every
call pays again for everything before it. A long agent run, with dozens of tool results
in its history, can send hundreds of thousands of input tokens in total. Courses C3
(memory) and C10 (production) are largely about managing this.

### 4. Temperature and the random seed

At each step the model gives a probability to every token in its vocabulary (Lesson
B3.4). **Temperature** controls how it picks one:

- **temperature 0** (in practice, greedy decoding): always take the most likely token.
  The same input gives the same output.
- **temperature 0.7**: sample, with the distribution slightly sharpened. Varied but sensible.
- **temperature 1.5**: sample from a flattened distribution. Unlikely tokens get picked,
  and the text can fall apart.

The script asked five times for a paper title on cortical tracking of speech in noise:

| Temperature | Different titles in 5 calls | Example |
|---|---|---|
| 0 | 1 | "Enhanced Cortical Tracking of Speech in Noisy Environments: A Neuroimaging Study" (all five identical) |
| 0.7 | 5 | "Adaptive Cortical Tracking of Speech Across Noisy Environments" |
| 1.5 | 5 | "Quantifying Cortical Signal Dynamics under Speech Interaction in Noise Stress: A Radﺍ(X doğirling buz harar כל batch …" |

At 1.5 one title collapsed into a mix of Arabic, Turkish and Hebrew fragments. That is
what happens when you sample too far into the tail of the distribution.

Sampling uses a random number generator. With the **same seed**, the "random" choices
repeat: two calls at temperature 0.7 with seed 42 gave identical text. On your own
computer, that makes experiments reproducible.

Three things change with cloud models:

- **Most cloud models are not perfectly reproducible**, even at temperature 0, because
  the servers batch many requests together and floating-point sums come out slightly
  differently. Some APIs accept a seed, but promise only "mostly" repeatable results.
- **Reasoning models often don't accept temperature at all.** On the newest Claude
  models, for example, sending `temperature` is an error; you control **effort**
  (how much the model thinks) instead. Check each model's documentation.
- **For science, log everything**: the model name, every parameter, the full request and
  the full response. That is your methods section (Course C10).

When to use what: low temperature (or low effort) for extraction, classification and
tool calls, where there is one right answer; moderate temperature for brainstorming
titles or hypotheses.

### 5. When max_tokens is too small

`max_tokens` is the most the model may write in this call. It is a hard cut, and the
model doesn't know about it in advance:

| max_tokens | stop_reason | output_tokens | The answer |
|---|---|---|---|
| 25 | `max_tokens` | 25 | "Preprocessing of EEG data typically involves several key steps: electrode selection, artifact removal (e.g., eye blinks, muscle" |
| 300 | `end_turn` | 78 | the full list, ending in a complete sentence |

At 25, the answer stops mid-word. Nothing raises an error. If your program uses the text
without checking `stop_reason`, it silently works with half an answer. For an agent this
is worse: a tool call cut in half is invalid JSON.

**Rule:** after every call, check why it stopped, and handle `max_tokens` (retry with
more room, or ask the model to continue). Set `max_tokens` generously. You pay only for
the tokens actually written, not for the limit.

(The longer answer also shows the model's limits again: "spatial normalization to align
brain regions across subjects" is an fMRI step, not an EEG preprocessing step.)

## Hands-on

```bash
pip install torch transformers
cd C1-talking-to-llms/code
python c1_01_local_chat.py
```

It downloads Qwen2.5-1.5B-Instruct (about 3 GB) once, and runs in about five minutes on a
laptop CPU. Your speeds will differ; the behaviour won't.

To run local models more conveniently, people use **Ollama** or **llama.cpp**, which
run quantised models fast on a laptop and offer an HTTP API that looks like OpenAI's.
**LM Studio** does the same with a desktop window. For private data (patient recordings,
unpublished results) a local model means nothing leaves your machine.

## Common mistakes

- **Assuming the model remembers.** It doesn't. Resend the history.
- **Ignoring `stop_reason`.** A cut-off answer looks like a normal answer.
- **Setting `max_tokens` too low to save money.** You pay for what is written, not for
  the limit.
- **High temperature for tasks with one right answer.** Extraction, labels and tool
  calls want low temperature or low effort.
- **Believing fluent text.** The TRF answer was fluent and wrong. Check content against
  sources, always.

## Exercises

1. Change the system prompt to *"Answer in one word."* and ask the TRF question again.
   How many output tokens? What does `stop_reason` say?
2. Run the three-turn memory test, but resend only the user messages, not the model's
   reply. Does the model still answer correctly? Why?
3. Ask for ten titles at temperature 1.0 with seeds 0 to 9. How many are usable?
4. Find the smallest `max_tokens` that lets the preprocessing answer finish. Then
   change the system prompt to "Answer in at most two sentences" and find it again.
5. Write down the five fields you would log for every call in a real study.

## Read more

1. Hugging Face, [Chat templates](https://huggingface.co/docs/transformers/chat_templating).
2. Holtzman, A. et al. (2020). The curious case of neural text degeneration (top-p
   sampling). [arXiv:1904.09751](https://arxiv.org/abs/1904.09751).
3. Crosse, M. J. et al. (2016). The multivariate temporal response function (mTRF)
   toolbox. *Frontiers in Human Neuroscience*, 10, 604.
   [doi:10.3389/fnhum.2016.00604](https://doi.org/10.3389/fnhum.2016.00604).
4. Ollama, [ollama.com](https://ollama.com); llama.cpp,
   [github.com/ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp).

Next: [Lesson C1.2 · Claude, GPT and Gemini from Python](02-three-apis.md).
