# C2.3 Making the loop reliable: six runs, one change at a time

## In plain words

In C2.2 a small model got one answer in four right, and said the rest with full confidence. The tempting fix is a better prompt. In this lesson we try that and several other fixes, **one change per run**, and measure every run against the same known answers. Some fixes helped, one made things worse, and the biggest jump came from somewhere most people don't look first: the tools.

People who build agents for a living call this work *harness engineering* or *context engineering*. It is most of the job. The model is the part you can't change; the loop, the tools, what goes into the context and how results are shown to the model are all yours.

![Six runs](../figures/six-runs.png)

*Every number in this chart comes from the trace files in `code/`. Same five files, same three questions, greedy decoding (no randomness), so each run is repeatable on the same software.*

## The six runs

### Run 1: the baseline

Qwen2.5-3B-Instruct, three general tools (`list_dir`, `read_text`, `run_python`), a careful system prompt. One of five numbers right. C2.2 named six causes: counting what it saw instead of what exists, counting the wrong tier, using the EEG recording length for the audio, guessing paths, repeating calls, and never using `run_python`.

### Run 2: warnings in the results, stricter prompt

`run_bids_agent_v2.py` changes three things a harness designer controls, and nothing that gives the answer away:

- `read_text` now adds a loud line when the view is partial: *"PARTIAL VIEW: the file has 129 lines and you are seeing 10. Do not count things from this view; use run_python to count over the whole file."*
- The loop warns on a repeated call (`Agent(warn_repeats=True)`): *"Note: you already made this exact call earlier…"*
- The system prompt says to count only with code, to say which tier or column was counted, and to check that each number describes the thing asked about.

**Result: nothing right.** But look at *how* it failed. The model obeyed "count with code" immediately, and wrote code against a file format it had never looked at:

```text
sampling_rate_index = header.index('SamplingRate')
ValueError: 'SamplingRate' is not in list
...
sampling_rate = eeg_data['sampling_rate']
KeyError: 'sampling_rate'
```

Then it went looking for a folder called `sub-001/sounds` (it doesn't exist), and asked for it four times. The repeat warning arrived each time; the model ignored it each time. It ended by saying, correctly, that it could not determine the answers.

Two lessons. First, **a prompt rule changes behaviour in ways you didn't plan**. "Never count by eye" pushed the model to skip looking at the files at all. Second, the failure became *honest*. No wrong numbers, just "not determined". For a research assistant, an honest "I don't know" is far better than 600 words per minute, and that is a real improvement even though the score went down.

### Run 3: give it a map

Coding agents don't start blind. Claude Code, Cursor and the others put a short picture of the workspace into the context before the first step. `run_bids_agent_v3.py` does the same: the list of files with their sizes goes in front of the task (five lines here, no file contents).

**Result: still nothing right, in three calls instead of ten.** The model wrote its scripts in the first step, before seeing any file content: one forgot `import os`, two were tool calls with broken JSON (`arguments:` without quotes), which our harness reported as "unknown tool None", an unhelpful message we then fixed (see *Fixing our own harness* below). It finally counted the *columns* of `channels.tsv` (7) and reported 7 channels and, from nowhere, 7 words.

At this point the problem is clear. The harness is fine. **The 3B model is below the level this task needs.** No amount of prompting fixes that, and you need to recognise this point when you reach it instead of tuning prompts for another week.

### Run 4: a stronger model, same harness

Same script as run 3, with `Qwen/Qwen3-4B-Instruct-2507`, a newer model of similar size (about 8 GB in bf16, still on a CPU):

```bash
python run_bids_agent_v3.py Qwen/Qwen3-4B-Instruct-2507
```

**Two of five right, in four calls.** It read the TextGrid header, read the *whole* `channels.tsv` (129 lines in one call), took the duration from the TextGrid (177.54 s, the right recording this time), and wrote a short script that pulled the last `intervals: size` number out of the TextGrid: 654, the size of the words tier. Then:

- it counted channels by eye from the 129 lines and said **64** ("32 in A, 32 in B, and 32 in C", which isn't even 64);
- it took **654** as the word count, so it fell into the `sp`/`sil` trap;
- it did the division in its head: 654 / 177.54 × 60 is 221.0, and it wrote **223.3**.

A better model navigates far better. It still counts by eye, still misses domain knowledge, and still can't do arithmetic reliably in text.

### Run 5: move the exact work into tools

`run_bids_agent_v4.py` adds two small tools. Neither knows anything about this question; both would help with any BIDS table or any Praat TextGrid:

```text
table_summary("sub-001/eeg/sub-001_task-listening_run-01_channels.tsv")
128 data rows (the header line is not counted)
columns: ['name', 'type', 'units', 'description', 'sampling_frequency', 'status', 'status_description']
type: 'EEG' x128
sampling_frequency: '512.0' x128
status: 'good' x123, 'bad' x5
...

textgrid_summary("stimuli/audio01.TextGrid")
total duration: 177.54 s
tier 'phones': 1882 intervals; pause/silence labels: {'sil': 2, '': 71}; non-pause intervals: 1809; time in non-pause intervals: 137.11 s
tier 'words': 654 intervals; pause/silence labels: {'sil': 2, 'sp': 71}; non-pause intervals: 581; time in non-pause intervals: 137.11 s
```

**Three of five right, in two model calls and 2,309 tokens** (run 1 used 25,296). Channels 128 and words 581 are both right, and the model explained that it counted "non-pause intervals in the 'words' tier".

Then a new mistake, and it's ours. Our tool reported "time in non-pause intervals: 137.11 s". The model divided by that and got articulation rate (words per second of actual speaking), not speech rate. And it did the arithmetic in its head again: 581 / 137.11 × 60 is 254.2; it wrote 248.3. The tool gave an honest, correct number that answered a different question, and the model took it. **Every number a tool returns is an invitation to use it.**

### Run 6: say what you mean

The question said "speech rate in words per minute". Phoneticians separate *speech rate* (pauses included) from *articulation rate* (pauses excluded); the question did not. So run 6 adds one sentence to the task (`--define`): *"Speech rate here means the number of words divided by the total duration of the audio, pauses included (not articulation rate). Do the arithmetic with run_python."*

**Result: the duration is now right (177.54 s) and the arithmetic is done in code (221.02, exactly right for the numbers it used). But the word count went back to 654.** Same model, same tools, same greedy decoding; a few more words in the input sent the model down a slightly different path, and it skipped the "non-pause" column it had used in run 5.

This is the most important result in the course so far. **One run tells you almost nothing.** Run 5 looked like a fix for word counting. Run 6 shows it was partly luck of the path. To know whether a change helps you need many tasks, several runs each, and a score (Course C8, *Evaluating agents*). Engineers who tune agents by looking at one run at a time spend weeks fixing things that were never broken and breaking things that worked.

## What actually moved the score

| Change | Effect here | General rule |
|---|---|---|
| Stricter system prompt | failures became honest; no right answers gained | prompts steer style and caution well, capability poorly |
| Partial-view warning in the tool result | not enough on its own for a 3B model | put critical facts *in the result*, where the model is looking |
| Repeat warning | ignored by the 3B model | detecting loops in code is still worth it: you can stop the run instead of warning |
| File map up front | far fewer steps (10 → 3) | give the agent the cheap context it would otherwise explore for |
| Stronger model | 0 → 2 right | below a capability threshold, nothing else works |
| Exact, domain-aware tools | 2 → 3 right; 25k → 2k tokens | **move anything that must be exact out of the model and into code** |
| Defining the terms | fixed duration and arithmetic, and the score still moved sideways | ambiguity in the task is the user's bug, not the model's; and measure over many runs |

## Fixing our own harness

The runs also found bugs in *our* code, which is normal and the reason to read traces:

1. **Leaked paths.** Run 1's first error message contained the full absolute path of the machine it ran on. Tools now raise `FileNotFoundError("'sub-001/run-1' is not a folder in the dataset")`.
2. **Broken JSON reported as "unknown tool None".** True but useless. The loop now says: *"your tool call is not valid JSON, so nothing was run: … Write it again as {"name": "<tool>", "arguments": {...}} with every key in double quotes."* (This fix arrived after run 3, so runs 4 to 6 used it.)
3. **Tool results that invite misuse.** `textgrid_summary` reports speaking time because it is genuinely useful for other questions (articulation rate is a real measure in speech research). We kept it, and fixed the ambiguity in the task instead. Sometimes the right fix is in the tool, sometimes in the question.

## What a large model does with the same harness

Every script takes `claude` as an argument and then uses Claude through the Anthropic API instead of the local model (it needs `ANTHROPIC_API_KEY` in your environment or a `.env` file, see Course C1):

```bash
python run_bids_agent.py claude          # run 1 harness
python run_bids_agent_v4.py claude       # run 5 harness
```

Run both and compare them against the ground truth table in C2.2 yourself. Expect a large model to navigate the files without trouble and to notice the `sp` markers more often than a 4B model does. Do not expect it to be right every time, and do not take one good run as proof. The lessons of this page (exact work in tools, clear task definitions, many runs, a known answer) apply unchanged. They matter *more* with large models, because their mistakes are rarer and harder to spot.

## Hands-on

```bash
cd C2-agent-loop/code
python run_bids_agent.py                                         # run 1
python run_bids_agent_v2.py                                      # run 2
python run_bids_agent_v3.py                                      # run 3
python run_bids_agent_v3.py Qwen/Qwen3-4B-Instruct-2507          # run 4
python run_bids_agent_v4.py Qwen/Qwen3-4B-Instruct-2507          # run 5
python run_bids_agent_v4.py Qwen/Qwen3-4B-Instruct-2507 --define # run 6
```

Each writes its own trace file. On a 4-core laptop CPU the 3B runs take 2 to 9 minutes and the 4B runs 1 to 7 minutes.

Then write a scorer. It should read a trace's final answer, pull out the five numbers with a regular expression, and compare them with the truth. Run it on all six traces and check that it reproduces the chart above. You now have the smallest possible evaluation harness, and Course C8 grows it into a real one.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Changing several things at once | you can't tell which change helped | one change per run, like any experiment |
| Judging from one run | luck looks like progress (run 5 vs run 6) | several runs per setting, many tasks |
| Prompting around a capability gap | weeks of tuning, no gain | try a stronger model early, to learn where the ceiling is |
| Letting the model do arithmetic | small, confident errors (223.3, 248.3) | a calculator or `run_python`; check the code it ran |
| Tools that return raw files | the model counts by eye and pays for every line | tools that return the summary the task needs |
| Undefined terms in the task | the agent picks a reasonable but different meaning | define units, measures and exclusions in the task |

## Exercises

1. Run run 5 and run 6 three more times each with `do_sample=True, temperature=0.7` in `LocalQwen.generate`. How often is each answer right? Is run 6 better or worse than run 5 *on average*?
2. Rename `textgrid_summary`'s "time in non-pause intervals" to "articulation time (pauses excluded; not the audio duration)". Run run 5 again. Did the speech-rate answer change?
3. Replace the repeat *warning* with a repeat *stop*: after the third identical call, end the run with a clear message. Which runs would have ended earlier?
4. Add a fourth question to the task: "How many EEG channels are marked bad?" (Truth: 5.) Which tools does the model need?
5. Design a `verify_answer` step: after the model's final answer, call the model once more with the answer, the trace and the instruction "check each number against the tool results above; list any number that is not supported". Does it catch run 4's 64 channels?

## Read more

- Anthropic, *Building effective agents* and *Writing effective tools for agents*: anthropic.com/engineering
- Anthropic, *Effective context engineering for AI agents*: anthropic.com/engineering
- Schick et al., *Toolformer*, arXiv:2302.04761, on why models should hand exact work to tools
- Gao et al., *PAL: Program-aided Language Models*, arXiv:2211.10435, on letting code do the arithmetic
- Kapoor et al., *AI Agents That Matter*, arXiv:2407.01502, on noisy agent evaluations and the cost of runs
- Goldman-Eisler, *Psycholinguistics: Experiments in Spontaneous Speech* (1968), the classic source on speech rate versus articulation rate and pausing

**Next:** [Test for Course C2](../test.md), then Course C3 *Memory and retrieval*.
