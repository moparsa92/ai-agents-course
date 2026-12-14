# A6.1 · The same task, every tool

## In plain words

In Courses A1 and A2 you gave several tools the same job and checked every answer against
the source. This lesson puts those results side by side. Read it as a lesson about *how
tools fail*, not as a ranking, because four tools and three items each can't support a
ranking (Lesson A6.3 shows the arithmetic). What the tables do show clearly is that
each tool went wrong in its own way, and that the kind of mistake tells you how to use it.

## The task

> Find three open EEG datasets in which healthy adults listen to natural speech. For each,
> give the number of participants, the stimulus, and a link.

Every assistant searched the web, picked three datasets and wrote a table. I then opened
each dataset's own files on OpenNeuro (the subject folders, `participants.tsv`, the README
and the `_eeg.json` sidecars) and compared.

## The results, side by side

| | ChatGPT (A1.1) | Claude (A1.2) | Gemini (A1.3) | Copilot (A1.4) |
|---|---|---|---|---|
| Datasets chosen | ds004408, ds004718, ds005345 | ds004408, ds006434, ds004718 | ds004408, ds004718, ds006104 | ds004408, ds006104, ds008892 |
| Counts that match the EEG files | 1 of 3 | 2 of 3 | 2 of 3 | 3 of 3 |
| What it got wrong | ds004718: 52 (51 have EEG); ds005345: 25 (files show 26) | ds004718: 52, from counting folders; one subgroup of ds006434 copied from the README (25, files show 24) | ds004718: 52; one file path guessed wrongly in the follow-up | nothing in the counts |
| Problems it warned about | sources disagree on counts | several, in detail | none | none |
| Unsuitable data | not asked | excluded ds006104 because TMS was applied during the task | included ds006104 with no warning | included ds006104 with no warning; missed minors (15 and 17) and a README warning that the event mapping is provisional |
| How it shows its work | source pills | the list of files it opened, and code | its search steps | Citations plus a More list of pages it rejected |
| Self-check when asked | | | | invented a correction to a correct answer |

![The A1 scorecard with intervals](../figures/a1-scorecard.png)

### Three things the table teaches

**1. The README is not the data.** Three of the four tools said ds004718 has 52
participants. The README says 52. One subject (`sub-HK031`) has an MRI scan but no EEG,
so an EEG analysis has 51. A tool that reads only web pages will repeat the README every
time. Only a tool that lists the files can notice. Claude listed folders, which was one
step closer, and still counted the MRI-only subject. The lesson for you: when the number
matters, ask the tool to count the files that matter (`*_eeg.*`), not the folders.

**2. Right numbers are not the same as a right answer.** Copilot got every count right
and still handed you a TMS study, a dataset with two minors, and a dataset whose own README
says the trial mapping "must be confirmed with the data owner". For a study plan those
three facts matter more than the counts. Claude was the only tool to exclude the TMS
dataset, and it did so because it read the methods and applied a criterion that the prompt
never stated. You can't rely on that. Put the criteria in the prompt: *healthy adults, no
brain stimulation, no clinical groups, data you can use without asking anyone*.

**3. A self-check is not a check.** Asked to "verify the participant counts", Copilot
announced a correction to something that was already right. The same model reading the
same pages has the same blind spots, and it is under pressure to find *something*. Your
check against the files is the only one that counts.

## The research agents, side by side

Course A2 asked a harder question (studies of the temporal response function to
continuous speech, with N, channel count, peak latency and open data) and checked every
row against the papers.

| | ChatGPT deep research | Gemini deep research | Perplexity | NotebookLM (your own PDFs) |
|---|---|---|---|---|
| Plan shown before running | yes, editable | yes, editable | no | not needed |
| Time | 13 min | a few minutes | 20 s | seconds per question |
| Errors I found | at least 5 in 2 rows (a subgroup as the total, two latencies mixed up, a decoder called a TRF, a merged or invented row) | none in the rows I checked; 1 study I could not find | none; 1 thing missed | answers only from the PDFs, with the passage cited |
| Says when it doesn't know | rarely | yes | yes | yes, by design |

The pattern is the same as in A1. A fluent table can hide a merged row. The tool that
leaves a cell empty and says so is easier to trust than the one that fills every cell.
This was on free plans, on one question; paid plans run larger models for longer, and a
different question could reverse the order.

## The coding, browser and workflow tools

These were not given one shared task, because they do different jobs, but each lesson
measured something you can compare:

| Course | What was measured | What it showed |
|---|---|---|
| A3 coding agents | a real bug in a practice repository, fixed by an agent and checked with the tests | an agent with tests to run fixes the bug and proves it; without tests it writes plausible code you have to check line by line |
| A4 browser agents | a data-portal task and a prompt-injection page you can run yourself | the task works; the injected instruction on the page is the real risk, so start read-only and use a clean browser profile |
| A5 workflows | a five-agent literature pipeline, run twice, plus the same idea in n8n | code checks between the agents caught wrong numbers; the n8n version, without a reviewer, let a wrong total ("57 participants") through |

## What to take from all of it

| Failure you saw | Where you saw it | The habit that prevents it |
|---|---|---|
| repeating a README or abstract instead of the data | A1, three tools | ask for counts from the files; check one yourself |
| a subgroup reported as the total | A1 (Claude), A2 (ChatGPT) | ask "is this the whole sample or a subgroup?" |
| merged or invented rows | A2 (ChatGPT) | check every reference with a script (A2 hands-on) |
| ignoring criteria you didn't state | A1 (Gemini, Copilot) | write the exclusion criteria in the prompt |
| a confident self-correction that corrects nothing | A1 (Copilot) | never accept "I verified it" from the same model |
| a wrong total passing between agents | A5 (n8n) | a code check or a reviewer between steps |

None of these is specific to one company. All of them are properties of language models
that read text and write text. That is why the next lesson chooses tools by *job*, and the
one after that shows how to test tools on your own work.

## Exercises

1. Pick one dataset from the table. Open its folder on OpenNeuro and count the
   participants with EEG files yourself. How long did it take, compared with asking a tool?
2. Rewrite the A1 prompt with explicit criteria. Which of the four tools' answers would
   your new prompt have changed?
3. Find one claim in your own field that a tool could easily copy from an abstract but that
   the data contradicts. How would you phrase a prompt that forces a tool to look at the
   data?

**Next:** [A6.2 Choosing a tool by the job](02-choosing-by-job.md)
