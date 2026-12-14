# A5.6 The worked example: from a research question to a checked paragraph

## In plain words

This lesson runs one complete multi-agent workflow from start to finish, on a local model,
with no API key, and opens every hand-over so you can see what each agent received and
returned. The job is one that every PhD student does by hand:

> In EEG studies that relate brain responses to the continuous speech envelope (temporal
> response functions, envelope reconstruction or tracking), how many participants do
> studies test, and in which populations?

Five model agents, four code steps and you answer it: plan the searches, search, approve the
list, sort the papers, extract the sample sizes with a quote as evidence, check every quote,
compute the statistics, write a paragraph, and review the paragraph. We ran it twice. The
first run went wrong in instructive ways; the second run shows the fixes. Both runs are
saved in the course folder, so you can compare them line by line.

![The worked pipeline](../figures/pipeline.png)

## How it works inside

### Running it

```bash
cd A5-agent-workflows/code
python ../../D0-framework-setup/code/llm_server.py &    # Qwen3-4B-Instruct on your CPU, OpenAI-compatible
python paper_pipeline.py                                 # stops at the approval step and asks you
python paper_pipeline.py --yes                           # approves the paper list automatically
python paper_pipeline.py --yes --resume                  # reuses every step that already finished
```

To use a cloud model instead, set `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` to any
OpenAI-compatible endpoint. Nothing else changes, because every agent reaches the model
through one function, `llm()` in `workflow.py`.

### The agents and their briefs

Every model agent is a short brief plus a fixed return format. Reading the briefs is the
fastest way to understand the system; here they are in full, as the second run used them.

| Agent | Brief (abridged only where marked) | Returns |
|---|---|---|
| **Planner** | "You plan literature searches. Given a research question, write exactly 3 short search queries (4 to 7 words each) for a scholarly search engine. Cover different wordings researchers use. Every query must contain the word EEG and the word speech, so that off-topic fields are not found." | a JSON list of 3 strings |
| **Router** | "Answer three yes/no questions about the abstract": did the study record EEG or MEG; does it report data from its own human participants; were the stimuli speech or other sounds | a JSON object with three true/false values; **code** turns them into a label |
| **Extractor** | the number of participants (or null), the population from a fixed list ("use 'not stated' unless the abstract describes the participants"), the stimulus, and "the exact sentence fragment from the abstract that states the number of participants, copied character for character". "Never compute or guess." | one JSON object |
| **Writer** | "One paragraph (100 to 150 words)... Use ONLY the facts in the JSON you are given. Every number you write must appear in that JSON. Cite studies by their key in square brackets." | text |
| **Reviewer** | "List every claim in the paragraph that the facts do not support (wrong number, wrong population, overgeneralisation, a study that is not in the facts)." | `{"ok": ..., "problems": [...]}` |

And the code steps, which no model can talk round:

| Code step | What it does |
|---|---|
| **Searchers** | one call each to the OpenAlex API (`api.openalex.org/works`), filtered to journal articles with an abstract, 8 results per query, run in parallel; OpenAlex stores abstracts as an inverted index (word to positions), which the code turns back into text |
| **Router rule** | before the model sees a paper, drop it if neither title nor abstract contains EEG, MEG, electroencephalography or magnetoencephalography |
| **Checker** | the quote must occur in the abstract (ignoring case, spacing and curly quotes), and must contain the extracted number, as digits or as words ("Twenty" counts as 20); if not, the extractor gets one more try with the reason |
| **Analyst** | counts, median, minimum and maximum of the checked numbers; a figure; `table.csv` |
| **Reviewer (code part)** | every number in the paragraph must occur in the facts; every citation key must exist; at least one citation |

### Step by step, second run

**1 to 2: plan and search** (6 seconds). The planner wrote:

```json
["EEG speech envelope temporal response", "EEG speech envelope reconstruction participants", "EEG speech envelope tracking population"]
```

Three searchers ran at once and returned 24 results, 21 after removing duplicates.

**3: you.** The workflow printed the 21 titles and waited. This is the moment to remove a
paper you know is irrelevant, or to stop and fix the queries. With `--yes` the approval is
recorded in the trace as automatic, so nobody can later mistake it for a person's decision.

**4: routing** (2 minutes). The rule dropped two papers whose abstracts never mention EEG
or MEG; both are intracranial recordings from auditory cortex, which the question excludes.
The model answered the three questions for the other 19; 18 came out as empirical EEG
studies and one as a method paper without its own participants.

**5 to 6: extraction and checking** (4.5 minutes). For example, from the 2025 study on
speech reception thresholds:

```json
{"n_participants": 20,
 "population": "normal-hearing adults",
 "stimulus": "audiobook excerpts with varying background noise levels",
 "evidence": "Twenty young normal-hearing participants listened to audiobook excerpts with varying background noise levels while EEG was recorded."}
```

The checker found the quote in the abstract and found "Twenty" in it, so the row passed.
Seven of the 18 abstracts stated a sample size that survived the check; ten did not state
one at all (normal for methods-heavy and decoding papers, whose abstracts describe the
model, not the sample); one was rejected twice and left out (see below).

**7: analysis** (under a second). From `7_facts.json`:

```json
{"studies_included": 18, "studies_with_checked_n": 7, "median_n": 29, "min_n": 18, "max_n": 90,
 "populations": {"normal-hearing adults": 11, "not stated": 4, "children": 1, "hearing-impaired": 1}}
```

![Sample sizes, second run](../images/a5_run2_sample_sizes.png)

**8 to 9: writing and review** (1 minute). The writer's first paragraph passed the code
checks and the reviewer in round 1:

> Eighteen studies examined neural responses to the continuous speech envelope, with seven
> studies reporting participant numbers: 20 [W2], 18 [W3], 26 [W4], 36 [W10], 29 [W12], 85
> [W8], and 90 [W18]. The median number of participants was 29, with a minimum of 18 and a
> maximum of 90. ...

Every number in it is in the facts, and every key points to a checked row of `table.csv`
with its quote. It is accurate and clumsy: it repeats the population counts twice and says
"participants were drawn from ... not stated (4 studies)". The reviewer's brief was about
unsupported claims, not style, so it passed. That is the right order of priorities for a
scientific workflow, and it is why a person reads the result before using it.

**10: report.** `out/report.md` puts the paragraph, the statistics, the figure and the full
table together. The whole run took 16 minutes on four CPU cores, nearly all of it model time
(a cloud model would take well under a minute). The trace holds 45 model calls: 1 planner,
19 router, 19 extractor, 3 writer and 3 reviewer, about 25,500 input tokens and 3,000 output
tokens. The 3 writer and 3 reviewer calls come from the second run's three rounds; after the
reviewer bug described below was fixed, `--resume` re-ran only that stage and needed one
round.

### What went wrong in the first run, and how each problem was found

The first run used a looser planner brief, a one-word router, a smaller reviewer budget,
and an extractor that was not told to say "not stated". Its outputs are in `code/out_run1/`
and its code in `code/out_run1/paper_pipeline_v1.py`.

| What happened | How it showed up | Fix in the second run |
|---|---|---|
| The planner wrote "temporal response function sample size" and "envelope tracking study population", without "EEG" or "speech". OpenAlex duly returned papers on fMRI replicability, income convergence, natural-hazard maps, stellar envelopes, bird climate envelopes and postal envelope tracking. | you see it at the approval step (that is what the gate is for) | the planner brief now requires both words in every query |
| The one-word router called two fMRI papers and the bird-habitat paper "empirical" EEG studies. | the analyst's maximum was 1,400 participants, which came from an fMRI database; the figure shows one point far above the rest | a free code rule first (no EEG or MEG word, no entry), then three narrow yes/no questions, with the label computed in code |
| The extractor gave the bird paper the population "clinical (other)" and gave most papers with no sample size "normal-hearing adults". | reading `5_extractions.json` | "use 'not stated' unless the abstract describes the participants" |
| The run crashed in the review step with `AttributeError: 'str' object has no attribute 'get'`. | the traceback | see the next paragraph |

![Sample sizes, first run: the 1,400 is an fMRI study that the router let through](../images/a5_run1_sample_sizes.png)

The crash is worth a closer look, because the first fix was wrong. The reviewer's answer
was a string, not a dictionary. We first assumed the model had returned malformed JSON, so
we added code that turns any unexpected reviewer output into a "problem" instead of
crashing, and ran again. The second run then reported "accepted by reviewer: False, rounds:
3", and the trace showed why: each round's feedback began with *Unexpected reviewer output:
{"ok": true, "problems": []}*. The reviewer had approved the paragraph in round 1. The
real bug was in our code: the reviewer agent had been defined without `fmt="json"`, so its
JSON text was never parsed. The defensive code had turned a crash into a wrong but
plausible result, and only the trace revealed it. We fixed the definition and re-ran with
`--resume`: the search, routing and extraction were loaded from their saved files, only the
writer and reviewer ran (about a minute), and the paragraph was accepted in round 1.

Two more bugs of the same kind were caught by reading outputs, not by any check. The table
and the facts numbered the studies in two different ways, so `[W8]` in the paragraph pointed
to a different row of `table.csv`; now one function, `key_of`, assigns every key. And the
legend of the figure was drawn on top of the data, where it looked like an extra study.

The lesson: in a multi-agent workflow, most failures are in the connections, not in the
models. Keep every hand-over in a file, keep a trace, and read them.

### What the checks do not catch

The checker proves that a quote is real and contains the number. It does not prove that the
number means what the question needs:

- **26 [W4]** is from a deep-learning decoding paper: "evaluated on a holdout dataset of 26
  subjects". The model was trained on more people; 26 is the held-out test set.
- **85 [W8]** and **90 [W18]** come from studies that evaluate methods on existing
  datasets. They are real numbers, but probably not new, independent samples, and the same
  public dataset may sit behind several rows.
- **One valid number was lost.** The extractor quoted "EEG data from 24 participants
  listening to continuous speech", but the abstract says "electroencephalography (EEG) data
  from 24 participants listening to continuous speech". The checker rightly refused a quote
  that is not character for character, twice, so the study was left out. Strict checks trade
  some recall for trust; you choose the balance, and you say which you chose.
- **Abstracts are not papers.** Ten of eighteen abstracts gave no sample size. A serious
  review would fetch full texts (open-access PDFs from OpenAlex or Unpaywall) and extract
  from the methods section, with the same quote-and-check design.
- **Search is not a systematic review.** Three queries and 8 results each are a sketch. A
  publishable review needs a registered protocol, several databases, and two human screeners
  (Course A7.3 builds this out).

So the paragraph is a reliable summary *of these abstracts*, with every number traceable,
and the right sentence to put above it in a lab meeting is: "first pass, abstracts only,
seven of eighteen stated N; median 29, range 18 to 90; two of those numbers are probably
reused datasets".

### Patterns used

| Step | Pattern from A5.2 |
|---|---|
| planner and three searchers | orchestrator-workers, workers in parallel |
| approval of the paper list | human in the loop |
| rule, then model questions, then label | routing (with a code gate before the model) |
| extractor on every paper | parallel |
| extractor and checker; writer and reviewer | evaluator-optimizer, bounded at 2 and 3 rounds |
| the whole sequence | chain, with every hand-over saved (checkpointing, `--resume`) |

## Hands-on

1. Run the pipeline without `--yes`. At the approval step, read the list and decide whether
   you would continue.
2. Open `out/trace.jsonl` and find the extractor call for one paper. Compare its `input`,
   its `raw` text and its parsed `output`.
3. Change the question to your own topic (`--question "..."`) and the router's three
   questions to fit it.
4. Loosen the checker so that a quote may differ in brackets and abbreviations but must
   still contain the number and at least eight consecutive words of the abstract. Run with
   `--resume` after deleting `5_extractions.json`. Did the 24-participant study come back?
   Did anything wrong come in with it?
5. Swap the local model for a cloud model and compare the time and the extractions.

## Common mistakes

| Mistake | Better |
|---|---|
| Catching every exception so the run "never fails" | fail loudly on a bug; turn only expected, understood problems into feedback |
| Trusting the final paragraph because it passed review | read the table and the quotes; the reviewer only checks what its brief names |
| Numbering or naming things in two places | one function for keys and identifiers |
| Re-running everything after a late failure | save each step; resume from the last good one |
| Reporting a sketch as a systematic review | state what was searched, how, and what was left out |

## Exercises

1. Which single change in the second run did most to remove the 1,400-participant outlier,
   and why could the gate in step 3 also have removed it?
2. The defensive code turned a crash into a wrong result. Write the rule you would follow
   to decide when to catch an exception in a workflow and when to let it crash.
3. Design the full-text version: which steps change, which new agent or tool is needed, and
   where would you put the checks?

## Read more

- OpenAlex API documentation (works, filters, abstracts as inverted indexes).
- Course A7.3 (systematic extraction from papers), Course C8 (evaluating agents), Course C3
  (retrieval).

**Back to:** [Course A5 overview](../README.md) · **Test:** [A5 test](../test.md)
