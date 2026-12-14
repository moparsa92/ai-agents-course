# A7.2 · An agent analyses an EEG recording for you, and you check it

## In plain words

The promise is simple: point an agent at a folder of EEG data, ask for a quality check, and get
a clean file and a report. This lesson does exactly that with a real recording, a small model
that runs on a laptop, and two different agent designs. Then it checks every sentence of the
agent's report against a ground truth that I worked out by hand.

The short version: when the agent had to write its own analysis code, it never produced a
result. When it called a small library of tested tools, every number was right, and the
interpretation was still wrong in two places that matter. That second result is the realistic
picture of agents in research today, and it is why the checking step is not optional.

![Two designs](../figures/two-designs.png)

## The data and the task

One recording from OpenNeuro **ds004408**: a participant listening to an audiobook while 128
channels of EEG were recorded. `code/a7_2/get_data.py` downloads only the files needed for
`sub-001`, run 1, and the matching audio.

The task, word for word in `eeg_agent.py`, asks for seven things: basic facts (sampling rate,
channels, lengths), number of events, the amplitude scale after a 1–40 Hz filter and average
reference, power-line noise, the alpha peak, abnormal channels with reasons, and a cleaned file
cropped to the audio. It ends with a JSON block with fixed keys, so the report can be scored by
code (`compare.py`).

## The ground truth comes first

Before running any agent, I wrote [`truth.py`](../code/a7_2/truth.py) and read its output
line by line ([`truth_output.txt`](../code/a7_2/truth_output.txt)). The recording looks
ordinary and has six traps.

| Check | Truth | Why it is a trap |
|---|---|---|
| Basics | 512 Hz, 128 channels, EEG 196.0 s, audio 177.563 s | the EEG runs 18.4 s past the audio; the README says to crop to the audio |
| Events | 0 markers in the `.vmrk` file | alignment relies on the README, not on triggers |
| Amplitude scale | median SD 6.35 in what MNE calls volts | 6 V is impossible on a scalp. The numbers are microvolts stored with a volt label. Code that multiplies by 10^6 "to get µV" gives millions of µV |
| Line noise | at most 2.5 dB above baseline (60 Hz) | there is no meaningful line noise; a notch filter would only add ringing |
| Alpha | 9.75 Hz | the easy one |
| "Abnormal" channels | 9 channels with robust z > 5, all at the front of the head (y = 0.073 to 0.095 m) | their extra power is in 1–4 Hz, and C13 shows 22 blink-like events (7.4 per minute). They carry eye activity; they are not broken. Remove it with ICA or regression, do not drop the channels |

There are also two metadata conflicts: the README says BioSemi, the JSON says Brain Products
(that is the file format, not the amplifier), and the files have no electrode positions, so the
montage must be added. And the README says the recording is unreferenced.

## Design 1: the agent writes its own code

[`eeg_agent.py`](../code/a7_2/eeg_agent.py) is the C2 loop with three tools: `list_files`,
`read_text` and `run_python`. This is the design of most "AI data analyst" products: the model
writes a script, runs it, reads the error, tries again.

The first run stopped at step 4 because the server's output limit (600 tokens) cut a tool call
in half. The agent harness now detects a cut-off call and tells the model, and the server runs
with a limit of 2,000. The second run ([`runs/run2_code_agent.log`](../code/a7_2/runs/run2_code_agent.log)):

| Step | What the model did | What happened |
|---|---|---|
| 1–3 | listed files, read the README and JSON | fine |
| 4 | wrote a full analysis script loading `..._eeg.fif` | no such file: it guessed a format |
| 5 | loaded the `.eeg` binary directly | MNE needs the `.vhdr` header |
| 6 | loaded the `.vhdr`, then used `raw.events` | no such attribute |
| 7–8 | called `mne.io.read_events` on the `.vmrk` | that function does not exist there |
| 9 | back to `raw.events` | same error as step 6 |
| 10–11 | indexed a 2-D array with three indices, called a PSD function that does not exist | crashed |

After 11 steps, 8 scripts, 53,205 input tokens, 7,640 output tokens and about 56 minutes, I
stopped it. Every script crashed before reaching the amplitude check, so the 10^6 unit trap was
never even tested. Notice the pattern: each fix was a plausible-sounding guess about an API, and
the model repeated an error it had already seen (step 9). A larger model makes fewer of these
mistakes, but the shape of the failure is the same: the agent spends its effort on file formats
and API names, which a human expert solved years ago.

## Design 2: the agent calls tested tools

[`eeg_tools_agent.py`](../code/a7_2/eeg_tools_agent.py) gives the same model the same task and
six tools that I wrote and tested against `truth.py`:

| Tool | Returns |
|---|---|
| `read_text(path)` | a text file from the dataset (README, JSON, `.vhdr`) |
| `recording_info()` | sampling rate, channels, durations, annotations, and the unit MNE reports |
| `amplitude_summary(l_freq, h_freq, reference)` | median, min and max SD, five highest and lowest channels |
| `spectrum_peaks(fmin, fmax)` | the largest peak, and dB above baseline at 60, 100 and 120 Hz |
| `channel_positions(channels)` | x, y, z of each channel (front of head is +y) |
| `preprocess_and_save(crop_s, l_freq, h_freq)` | crops, filters, re-references, saves; **needs approval** |

This is how research agents such as Biomni are built (A7.1): experts write and test the tools;
the model decides which to call and what the results mean.

The run, from [`run_tools.log`](../code/a7_2/run_tools.log):

| Step | Tool calls | Time |
|---|---|---|
| 1 | `recording_info`, `amplitude_summary(1, 40, average)`, `spectrum_peaks(50, 255)`, `spectrum_peaks(8, 13)` | 53 s |
| 2 | `channel_positions` for the 5 highest and 3 lowest channels | 20 s |
| 3 | `preprocess_and_save(177.563, 1, 40)`, approved | 20 s |
| 4 | the report | 926 s |
| Total | 7 tool calls, 6,795 tokens in, 941 out | 1,025 s |

Almost all the time is the model writing its report at 3–4 tokens per second on CPU. With an API
model the whole run takes under a minute.

## Scoring the report

`compare.py` reads the JSON block and checks it against `truth.json`
([`compare_tools_output.txt`](../code/a7_2/compare_tools_output.txt)):

| Item | Agent | Verdict |
|---|---|---|
| sampling rate, channels, durations, events, alpha | all exact | right |
| median SD | 6.66 µV (the tool did not crop first; truth after cropping is 6.35) | right |
| line noise | "60 Hz, significant" | **wrong**: 2.5 dB is not meaningful |
| abnormal channels | C19, C14, C27, C18, C28 | right channels, **wrong reason** |
| problems found: no events | yes | right |
| unit scale, unreferenced, BioSemi vs Brain Products, eye activity, crop | not mentioned | **missed** |

Read the report itself ([`agent_report.md`](../code/a7_2/out_tools/agent_report.md)) and three
things stand out.

1. **It looked at the right evidence and drew the wrong conclusion.** The tool told it the
   channel positions: y between 0.084 and 0.094, the front of the head. The report calls them
   "central and parietal regions" and blames "electrode contact issues". An agent that trusted
   this would drop nine good channels and keep the eye artefacts in all the others.
2. **It hid the unit problem instead of reporting it.** The tool said "unit: V (as MNE reports it)"
   and the value was 6.66. The report says "6.66 microvolts (converted from volts: 6.657 mV)",
   which is self-contradictory, and it never lists the mislabelled unit as a problem. The number
   ended up right only because the model assumed what a plausible value is.
3. **It never read the README.** `read_text` was available. The README holds the reference, the
   cropping rule and the amplifier, which is where three of the missed problems live.

## What this means for using agents on your data

- **Tools beat free code for small and medium models.** Design 2 finished in 4 steps where design 1
  failed in 11. With tools, the model's mistakes move from "cannot load the file" to
  interpretation, which is where you can catch them.
- **Interpretation is the weak point at every model size.** Put the facts the model needs into the
  tool output ("y > 0.07 is frontal; frontal + 1–4 Hz excess usually means eye activity"), or ask for
  the evidence and judge it yourself.
- **Make reading the documentation a required step.** Either a tool that always returns the README
  with `recording_info`, or a checklist in the brief that the report must answer item by item.
- **Write the ground truth before you look at the agent's answer.** Otherwise its confident report
  becomes your ground truth.
- **Keep approval on any tool that writes data.** Here `preprocess_and_save` asked before saving.

## Hands-on

```bash
cd A7-agents-for-scientists/code/a7_2
python get_data.py                 # about 160 MB from OpenNeuro
python truth.py                    # the ground truth, read it all
python ../../../D0-framework-setup/code/llm_server.py --port 8001 --max-new-tokens 2000   # in another terminal
python eeg_tools_agent.py          # design 2
cp out_tools/agent_report.md out/ && python compare.py
python eeg_agent.py --yes          # design 1, if you have an hour; Ctrl+C to stop
```

To use an API model instead, set `LLM_BASE_URL` and `LLM_MODEL` (any OpenAI-compatible endpoint).

## Exercises

1. Add one sentence to the `channel_positions` tool output that explains the y axis. Run again. Does
   the reason for the abnormal channels change?
2. Make `recording_info` return the first 1,000 characters of the README. How many of the missed
   problems does the agent now report?
3. Run design 1 with a stronger model through `LLM_BASE_URL`. Does it find the 10^6 unit problem, or
   does it multiply by 10^6 and report millions of microvolts?
4. Score both runs with `compare.py` and write the result as a two-row table, the way C8 taught.

## Read more

- Gramfort and colleagues. MEG and EEG data analysis with MNE-Python. Frontiers in Neuroscience 2013.
- Huang and colleagues. Biomni: a general-purpose biomedical AI agent. bioRxiv 2025.
- Pernet and colleagues. EEG-BIDS, an extension to the brain imaging data structure for EEG. Scientific Data 2019.

**Next:** [A7.3 · Systematic extraction from many papers](03-systematic-extraction.md)
