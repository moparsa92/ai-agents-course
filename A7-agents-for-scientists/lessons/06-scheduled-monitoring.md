# A7.6 · Agents that work while you sleep: scheduled monitoring

## In plain words

Some research work is the same every week: has anyone released a new EEG dataset with
speech stimuli, has a new paper come out on speech tracking? An agent that you have to
remember to ask does not help here. What helps is a small program that runs on a schedule,
remembers what it already showed you, uses plain code for every check that code can do, and
asks a model only the question code cannot answer: "is this relevant to my research, and why?"

This lesson builds that program, runs it on the real OpenNeuro archive and on OpenAlex, and
shows the two ways the first version failed.

![The monitor pipeline](../figures/monitor-pipeline.png)

## How it works inside

[`monitor.py`](../code/a7_6/monitor.py) has five parts.

| Part | What it does | Code or model |
|---|---|---|
| Sources | Lists every dataset in OpenNeuro's public S3 bucket (each dataset is a folder `ds00xxxx/`), and asks OpenAlex for the newest papers on the topic | code |
| State | `state.json` holds every dataset and paper ID already reported. A new run reports only what is not in it | code |
| Description | For each new dataset, reads `dataset_description.json`, the first 1,500 characters of the README and the folders of the first subject, which give the modalities (`eeg`, `meg`, `func` ...). Results go into `cache.json` because listing S3 is the slow part | code |
| Filters | Keeps datasets with EEG, MEG or iEEG. Version 1 also required a speech-related word | code |
| Model step | For each item that passed: two sentences on what it is and whether it is useful, then `score: 0` to `3` | model |
| Output | `digest.md` for you, `log.jsonl` with counts, scores and timing for every run | code |

The design rule is the one from C2 and A5: **an agent should not do what a deterministic step
can do.** Listing, comparing with state and checking modalities are exact in code and free. The
model is used for one judgement, with the text it must judge in front of it, and the brief says
"use only the text given".

## The first real run

```bash
python monitor.py --bootstrap 40 --topic keywords --no-llm
```

`--bootstrap 40` treats all but the newest 40 datasets as already seen, so the first digest is
not 2,578 items long. `--no-llm` runs only the code steps, which lets you check the filters
before paying for model calls.

| Measure | Run 1 |
|---|---|
| Datasets in OpenNeuro | 2,578 |
| New since the bootstrap | 40 |
| With EEG, MEG or iEEG | 21 |
| Also matched a speech keyword | 4 |
| New papers from OpenAlex | 10 |
| Time | 805 s, almost all of it listing S3 folders |

Then I read every one of the 40 descriptions by hand, which is the step people skip.

**Failure 1: the keyword filter was wrong in both directions.** All four datasets that passed
were irrelevant: resting-state EEG in children with dyslexia, a motion-artefact dataset, a
reading-aloud memory task and a Go/NoGo task. Each matched because a word like "language",
"word" or "sentence" appeared somewhere in the README. And the one dataset a speech researcher
would want, ds009126, an MEG dataset of people listening to a French audiobook, did not pass,
because its README contained nothing but references and its name had no keyword. 18 of the 40
datasets had no name at all in `dataset_description.json`.

**Failure 2: sorting a search by date throws relevance away.** The first OpenAlex query used a
free-text search for "EEG OR MEG responses to speech" sorted by publication date. The newest
"matches" were papers on working memory, visual attention and three statistics papers on change
points and Granger causality. A relevance-ranked search is sorted by how well papers match; once
you sort by date, any paper that matches one word counts.

## Version 2: what changed and why

| Problem | Change in `monitor.py` |
|---|---|
| Keywords pass noise and miss real hits | `--topic model` (now the default): every new EEG/MEG/iEEG dataset goes to the model, with its name, modalities, subject count and README start. Only items scored 2 or 3 reach the digest |
| Date sorting returns unrelated papers | OpenAlex `filter=title_and_abstract.search:(EEG OR MEG) AND speech`, plus `has_abstract:true` and `type:article`. The filter must match; the sort only orders what matched |
| Slow S3 listing | `cache.json`: a dataset is described once, ever |
| You cannot see what the model rejected | `log.jsonl` keeps every score, so you can read the 0s and 1s and check the model is not discarding things you want |

With 21 datasets a week the model step costs about 21 short calls, which is nothing with an API
model and a few minutes with the local model from D0. The point of the change is not that the
model is smarter than a keyword list. It is that the judgement is made on the actual text, and
every judgement is logged where you can audit it.

Run it yourself:

```bash
python monitor.py                 # uses state.json from the last run
python monitor.py --no-llm        # code steps only
```

Before you trust it, do what I did: read the full list of new items for two or three weeks and
check that every one you would want got a score of 2 or 3. If one is missed, look at its log
line and fix the brief, not the keyword list.

## Putting it on a schedule

All three files are in [`code/a7_6/schedule/`](../code/a7_6/schedule/).

| Where | File | Notes |
|---|---|---|
| Linux or macOS | `crontab.txt` | one line: every Monday at 07:00, appending output to `cron.log`. Your computer must be on |
| Windows | `windows_task.txt` | a `schtasks` command for Task Scheduler, with the same timing |
| GitHub Actions | `github_actions_monitor.yml` | runs in GitHub's cloud even when your laptop is off. It commits the new `state.json` and `digest.md` back to the repository so the next run remembers. There is no local model there, so either run `--no-llm` or call an API with the key stored as a repository secret, never in the file |
| n8n | the A5 workflow pattern | a Schedule node, an Execute Command node running `monitor.py`, then an email or Slack node with `digest.md` |

Cron times use the machine's clock; GitHub Actions uses UTC, so 07:00 UTC is midnight in
Arizona. Every scheduled job also needs a way to tell you it failed: the log file, or a
notification on a non-zero exit code. A monitor that silently stopped three months ago is worse
than none, because you believe nothing is happening.

## Common mistakes

- **No state file.** Every run reports everything again, and after two weeks nobody reads it.
- **Letting the model search the web on a schedule.** You lose the list of what was checked. List
  the sources in code; let the model only judge.
- **Trusting a filter you never read the misses of.** Run 1 looked fine from the digest alone. Only
  reading the 36 rejected items showed the missed dataset.
- **Keys in the workflow file.** Use repository secrets (E1–E3 cover the cloud equivalents).

## Exercises

1. Add a third source: new preprints on bioRxiv or PsyArXiv through OpenAlex's `type` and `source`
   filters. Check ten results by hand before you add it to the schedule.
2. Run the monitor with `--topic model` on the same 40 datasets. Did ds009126 get a 2 or 3? Which
   irrelevant datasets did the model score highly, and what in the README misled it?
3. Add a line to `log.jsonl` when a run fails, and make the cron job email you when it does.

## Read more

- OpenNeuro: datasets are mirrored in the public `openneuro.org` S3 bucket; each follows BIDS.
- OpenAlex API documentation: filters, `search` versus `title_and_abstract.search`, sorting.
- GitHub Actions: `on: schedule` and encrypted secrets.

**Next:** [A7.7 · Generating and criticising hypotheses with a team of agents](07-hypotheses-with-agent-teams.md)
