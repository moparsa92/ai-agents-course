# S3 · An agent that runs a speech-tracking analysis

## In plain words

S2 ran the analysis by hand and found that three minutes of one listener's EEG can barely show
envelope tracking, and cannot rank model layers at all. Now hand the same question to an agent.
The danger is obvious: an agent asked "which layer tracks the brain best?" will find a winner,
because there is always a largest number. This lesson builds the agent so that it **cannot**
claim a result without the evidence that would support it, and then watches what it does with
that freedom.

Design rules, all from earlier courses:

- the model never computes anything: three tested tools do (A7.2);
- every claim needs a null and a control, and the brief says so (S2, C8);
- every tool call is traced (C2);
- the step budget is finite (C2.3), and you find out what happens when it runs out.

## The tools

[`code/speech_tracking_agent.py`](../code/speech_tracking_agent.py) wraps the S2 analysis.

| Tool | What it returns |
|---|---|
| `data_summary()` | EEG and audio duration, channels, sampling rate, filter band, and the feature sets that exist |
| `speech_tracking(features, band)` | held-out mean r over 128 channels, the five best channels, weights per channel, seconds of training data per fold |
| `shift_null(features, band, n_shifts)` | the same fit with the features circularly shifted 20–100 times: null mean, 95th percentile, p-value |

`features` is `envelope`, `layer N` or `layer N reversed`. Each tool result reports
`weights_per_channel` and `training_seconds_per_fold` on purpose: those two numbers are the reason
the layer models fail, and a model can only reason about what it is shown.

The system prompt sets the decision rules: a feature set counts as tracked only above the 95th
percentile of its null; a layer beats the envelope only if it is tracked and beats both the envelope
and its reversed-audio control. The task asks two questions (envelope? better layer?) and ends with a
JSON block.

## Run 1: a disciplined agent that ran out of steps

Qwen3-4B on CPU, `max_steps=14`. Full log: [`code/runs/run1_step_limit_14.log`](../code/runs/run1_step_limit_14.log).

| Step | Call | Result |
|---|---|---|
| 1 | `data_summary` | 177.56 s, 128 channels, 1–40 Hz |
| 2 | `speech_tracking(envelope)` | r = 0.0226, 27 weights per channel |
| 3 | `shift_null(envelope, 50)` | null 95th percentile 0.0168, p = 0.059 |
| 4–5 | layer 0 and its null | r = 0.0049, p = 0.43 |
| 6–7 | layer 3 and its null | r = −0.0037, p = 0.61 |
| 8–9 | layer 6 and its null | r = −0.0141, p = 0.78 |
| 10–11 | layer 9 and its null | r = −0.0149, p = 0.73 |
| 12–13 | layer 12 and its null | r = −0.0266, p = 0.88 |
| 14 | `speech_tracking(layer 12 reversed)` | r = −0.0059 |
| – | | **stopped after 14 steps without a final answer** |

What went right: the agent ran a null for every feature set without being reminded, never repeated a
call, and every number it saw was correct. That is the tool design doing its job.

What went wrong, in order of importance:

1. **It ran out of budget.** The plan needs two calls per feature set: six feature sets is 12 calls,
   plus the summary, the control and the report, which comes to 15. Fourteen steps could never be enough.
   The harness behaved correctly: it stopped and said so instead of inventing an answer. But the run
   produced no report, and with an API model you would have paid for all of it.
2. **It chose the wrong control.** The brief said "the reversed-audio control for the best of them".
   The best layer was layer 0 (r = 0.0049); the agent tested layer 12, the last one it had seen.
   Small models anchor on recent context; "best" needed to be spelled out.
3. **An edge case in the decision rule.** For the envelope, r = 0.0226 is above the null's 95th
   percentile (0.0168), so by the rule it is "tracked", yet p = 0.059. Both are correct: 2 of the 50
   shifts exceeded the real r, and the p-value adds one to the count and to the denominator. With 50
   shifts the p-value cannot go below 0.02, and its 95 % uncertainty is wide. Use 1,000 shifts for a
   claim you will publish, and pick one rule in advance.

## Run 2: the fixes

Two changes, nothing else: `max_steps` 20, and the brief now says "the reversed-audio control for
the layer with the **highest** mean r".

The agent made the same 14 calls in the same order (including, again, the control for layer 12),
then wrote its report at step 15, after 1,644 s. Full log:
[`code/runs/run2_max_steps_20.log`](../code/runs/run2_max_steps_20.log).

| JSON key | Agent | Correct by the brief's own rules |
|---|---|---|
| envelope_r | 0.0226 | 0.0226 |
| envelope_null_p95 | 0.0168 | 0.0168 |
| envelope_p | 0.059 | 0.059 |
| envelope_tracked | **false** | **true** (0.0226 is above 0.0168), with p = 0.059 as a caveat |
| best_layer | **layer 12** | **layer 0** (r = 0.0049; layer 12 was the worst, −0.0266) |
| best_layer_r | −0.0266 | 0.0049 |
| best_layer_control_r | −0.0059 (layer 12 reversed) | not run for layer 0 |
| layer_beats_envelope | false | false |

Its conclusion begins: "The envelope is not tracked (mean r = 0.0226 < 95th percentile of null =
0.0168)". The two numbers are copied exactly, and the comparison between them is backwards.

So the bigger budget produced a report, and the clearer brief ("the layer with the **highest** mean
r") changed nothing: the agent still picked the last layer it saw, and called it the highest. Every
number is right; two of the three judgements are wrong; and the one that is right (no layer beats
the envelope) is right for a reason the agent did not state correctly.

This is the most important result in the specialisation, and it matches A7.2: **small models copy
numbers faithfully and compare them unreliably.** The fix is not a better prompt. It is to move every
comparison into code. Add a fourth tool, `verdict()`, that reads the results already computed in the
session, applies the rules (above the null's 95th percentile; best layer by r; control for that
layer), and returns the decisions. The model then only chooses which analyses to run and explains the
verdict in words. That is the same division of labour as the monitor in A7.6 and the statistics
checker in A7.4: code decides, the model describes.

## What a lab should take from this

- **Budget the steps from the plan, not from a habit.** Count the calls the task needs, add the
  report and a margin. If the agent hits the limit, the trace still has every result: read it.
- **Never let the model do the comparison.** Spelling out "highest" in the brief did not help. Put
  every decision rule in a tool that returns the verdict.
- **Put the decision rules in the brief and the evidence in the tool output.** The agent followed
  "null for everything" perfectly because the rule was explicit and the tool made it one call.
- **An agent that reports a null result is working.** The honest answer for this listener is that the
  envelope is at the edge of detection and no layer can be ranked. An agent that says "layer 0 is
  best" here would be reporting noise.

## Hands-on

```bash
cd S-speech-and-the-brain/code
python layer_encoding.py path/to/audio01.wav path/to/clean_raw.fif     # caches wav2vec 2.0 states
python ../../D0-framework-setup/code/llm_server.py --port 8001 --max-new-tokens 2000   # another terminal
python speech_tracking_agent.py path/to/audio01.wav path/to/clean_raw.fif
MAX_STEPS=14 python speech_tracking_agent.py ...                        # to reproduce run 1's budget
```

`clean_raw.fif` comes from A7.2 (`eeg_tools_agent.py` or `preprocess_and_save`).

## Exercises

1. Write the `verdict()` tool described above: keep every `speech_tracking` and `shift_null` result in a
   dictionary, and return the decisions as JSON. Run the agent again. Are its JSON values now right?
2. Add a tool `compare_with_envelope(layer)` that fits envelope + layer together and returns the gain
   over the envelope alone (S2, "Doing it properly"). Does the agent use it?
3. Give the agent four runs of the same listener (download them with A7.2's `get_data.py`) and a tool
   that concatenates them. Does the envelope p-value fall below 0.05?
4. Replace the local model with an API model through `LLM_BASE_URL`. Count steps and compare the
   report with run 2.
5. Remove the decision rules from the system prompt and run again. What does the agent claim?

**Next:** [Final project · A speech-neuroscience research agent](../../final-project/README.md)
