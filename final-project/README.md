# Final project · A speech-neuroscience research agent

You have used agents (Track A), seen how they work inside (B), built one from scratch (C),
rebuilt it in the frameworks companies use (D), deployed and connected it (E), and applied it
to speech and the brain (A7, S). The final project puts all of it into one piece of work you can
show an employer or a lab: a small research agent that does a real analysis, is measured
honestly, and is safe to hand to a colleague.

## The task

Build an agent that answers this question for any OpenNeuro dataset in which people listened to
continuous speech:

> *How strongly does this listener's EEG (or MEG) track the speech envelope, and which layer of a
> self-supervised speech model tracks it best?*

The agent must find the files, check the data, run the analysis and write a short report with
every number traceable to a tool call.

## What it must contain

| Part | Requirement | Where you learned it |
|---|---|---|
| Loop | Your own C2 loop, or one framework from Track D. Say why you chose it | C2, D |
| Tools | At least: `recording_info`, `amplitude_summary`, `preprocess_and_save`, `speech_tracking(features, band)`. Each tool is a tested Python function, not code the model writes on the fly | A7.2, S3 |
| Data checks | The agent must detect and report: unit scale, line noise, missing events, EEG longer than audio, frontal eye channels | A7.2 |
| Analysis | Envelope TRF plus the layer comparison from S2, with the reversed-audio control | S2 |
| Memory | A JSON file of what was already run, so a second question does not redo the preprocessing | C3 |
| Approval | Any tool that writes outside `out/` or deletes anything asks you first (`needs_approval=True`) | C2, C9 |
| Trace | A JSONL trace of every model step and tool call, with token counts | C2, C8 |
| Evaluation | A ground-truth file you made by hand for at least two recordings, and a script that scores the agent's report against it | C8, A7.2 |
| Safety | No raw participant data leaves your machine unless the dataset licence and your ethics approval allow it; state which model and where it ran | C9, A7.8 |
| Optional | Expose the agent as an MCP server or an A2A agent so another agent can call it | C5, E4 |

## How it is judged

| Criterion | Weight | What good looks like |
|---|---|---|
| Correctness | 35 % | Every number in the report matches the ground truth or your own independent run |
| Honest evaluation | 20 % | Reports failures, not only successes; says what one listener and a few minutes can and cannot show |
| Tool design | 15 % | Small, tested tools with clear errors; the model never has to guess a file format |
| Safety and data rules | 15 % | Approval gates, no keys in code, data-handling statement |
| Clarity | 15 % | A reader who did not build it can run it from the README in ten minutes |

## Deliverables

1. A repository with `README.md`, the agent, the tools, tests (`pytest`) and the evaluation script.
2. `report_example.md`: the agent's report on one recording, next to your ground truth.
3. `evaluation.md`: the scores over at least two recordings and two models (for example the D0 local
   model and one API model), with cost and time per run.
4. A one-page `limitations.md`.

## Suggested order

1. Copy `A7-agents-for-scientists/code/a7_2/eeg_tools_agent.py` and `truth.py`, and run them.
2. Turn `S-speech-and-the-brain/code/layer_encoding.py` into the `speech_tracking` tool: one function,
   one feature set per call, returning r per channel and the mean.
3. Write the ground truth for a second recording by hand before you run the agent on it.
4. Run, score, fix the tools (not the prompt) first, and run again.
5. Write the limitations page last, from what actually went wrong.

## What to say about it in an interview

- What the agent did that a script alone could not (choosing what to check, explaining anomalies),
  and what a script did better (every exact step).
- The failure you found by checking against ground truth, and how you changed the tool design.
- The cost and time per recording, and where it would run in a lab with patient data
  (local model, or a cloud with a data agreement, E1–E3).
