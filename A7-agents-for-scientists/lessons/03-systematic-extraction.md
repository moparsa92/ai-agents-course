# A7.3 · Systematic extraction: methods and parameters from many papers into one table

## In plain words

Every review, meta-analysis and methods section starts with the same chore: read many papers and
fill in a table. How many participants? EEG or something else? Did they fit a forward model or a
decoder? An agent can fill that table in minutes. The question is how much of it you can trust,
and how to find the rows you can't, without reading everything yourself (which would defeat the
point).

This lesson runs a small model over 40 real abstracts about speech tracking with EEG, with two
differently worded briefs, then scores both against labels that a person wrote **before** seeing
any model output. The safeguards catch some errors. The most important finding is the set of
errors they don't catch.

![Extraction pipeline](../figures/extraction-pipeline.png)

## The data and the schema

[`get_papers.py`](../code/a7_3/get_papers.py) pulls 40 abstracts from OpenAlex for speech
envelope tracking with EEG and saves them as `papers.json` (keys P01–P40). The schema, in
[`extract.py`](../code/a7_3/extract.py):

| Field | Allowed values |
|---|---|
| `study_type` | `eeg_empirical` (new EEG data from participants), `other_modality` (intracranial or MEG only), `method` (the contribution is a method, model or software), `other` |
| `n` | participants with EEG, or null if not stated |
| `n_quote` | the exact sentence that gives n |
| `direction` | `forward` (TRF or encoding: stimulus to EEG), `backward` (decoder or reconstruction), `both`, `other` |
| `direction_quote` | the exact words that show the direction |

The quotes are the important design choice. They turn "trust me" into something code can check.

The person's labels are in [`gold.py`](../code/a7_3/gold.py): 26 empirical EEG studies, 12
method papers and 2 other-modality studies; 16 abstracts state a sample size; directions are 16
forward, 8 backward, 4 both and 12 other. Several are deliberate traps: P06 trains on up to 80
people and tests on 26 (no single N), P19 has 20 younger plus 22 older listeners (N = 42, a sum),
and P23 has "n = 10 per group" across four groups (N = 40).

## Two briefs

Brief A: "Read the abstract and fill in the fields. Use only what the abstract says; never guess."
Brief B: "You are the second, independent extractor. First find and copy the sentences that matter,
then decide each field from those sentences only. If participants are given in groups, add the
groups."

Both briefs went to Qwen3-4B, greedy decoding, one abstract at a time: 80 calls, about 35 minutes
per brief on CPU.

## The results

From [`score_output.txt`](../code/a7_3/score_output.txt):

| Safeguard | Result |
|---|---|
| Code checks: is every quote in the abstract? does N appear in its quote? | 8 papers flagged for each brief: 6 direction quotes not found word for word, 2 sample sizes that are sums (P19, P23) |
| Agreement between A and B | study type 36/40 (kappa 0.67), direction 36/40 (kappa 0.83), sample size 40/40 |
| Adjudication queue (disagreements plus failed checks) | 13 of 40 papers for a person to read |

| Field | Brief A | Brief B | Where A and B agree |
|---|---|---|---|
| Sample size | 39/40 | 39/40 | 39/40 right |
| Study type | 30/40 | 27/40 | 27/36 right |
| Direction | 25/40 | 24/40 | 23/36 right |

**Sample sizes are the strong point.** Both briefs got the sums (42 and 40) right and left P06 empty.
The one miss, P36, took "twelve types of trial" for twelve participants. The quote check could not
catch it: the quote was real and contained the number.

**Study type has a systematic bias.** Seven of the twelve method papers were labelled empirical EEG
studies: the AESPA method, envelope extraction for attention decoding, TRF-RSA, two deep-network
reconstruction papers, a binned multivariate TRF. They all describe EEG and an analysis, and the
model does not separate "we propose a method" from "we ran a study".

**Direction has another.** Eight of the twelve "other" papers (cross-correlation, classification, not
stated) were called forward models. When the abstract says "neural tracking", the model fills in a
TRF.

**The finding that matters: 17 papers were wrong in both runs, in the same way, and passed every
check.** None of them reached the adjudication queue. Two briefs on the same model are not two
independent reviewers. Their errors are correlated, so agreement between them measures consistency,
not correctness. In human systematic reviews, double extraction works because two people make
different mistakes. To get the same benefit here you need a genuinely different second extractor:
another model family, or a person on a random sample.

**And the person was wrong once.** I first labelled P30 "no study described" after reading its long
introduction. Both briefs returned 56, with the quote "Fifty-six children ... participated in this
study", and the code check confirmed that the quote was really in the abstract. The abstract is 7,800
characters long and the methods start two-thirds of the way through. The model was right and the
label was corrected. Two lessons follow: quotes make disagreements quick to settle, in either direction,
and a gold standard is also written by someone who gets tired.

The first version of the code check also had a bug: it recognised number words up to forty, so
"Fifty-six" failed the check even though the quote was correct. Test your checkers on the cases they
are meant to catch.

## How to use this on a real review

1. **Write the schema with quotes for every field you can.** A field with a quote can be checked
   by code; a field without one can only be trusted.
2. **Label 30 to 50 papers yourself first**, before running anything. Report accuracy per field
   with a confidence interval (C8: 30 of 40 is 60 % to 86 %).
3. **Use a different model for the second extractor**, or a person on a random 20 %.
4. **Read every paper in the adjudication queue, and a random sample of the rest.** The random
   sample is the only way to estimate the errors the queue misses.
5. **Decide which fields you will let the agent fill.** Here: sample size, yes, with a check.
   Study type and model direction, no, not with this model.
6. **Report it.** PRISMA-style reviews need the extraction method in the Methods; say which model,
   which brief, what accuracy on your labelled set, and who adjudicated.

## Hands-on

```bash
cd A7-agents-for-scientists/code/a7_3
python get_papers.py          # 40 abstracts from OpenAlex
python extract.py             # both briefs; resumes if interrupted
python score.py               # checks, agreement, accuracy, adjudication queue
```

To run the second extractor on a different model, point `URL` in `extract.py` at another
OpenAI-compatible server and save to a different file.

## Common mistakes

- **Treating agreement as accuracy.** Above: 17 shared errors, all invisible to the safeguards.
- **No quotes.** Without them every value is unverifiable.
- **Labelling after seeing the model's answers.** You will agree with it more than you should.
- **One accuracy number for the whole table.** Here it ranged from 98 % (sample size) to 63 %
  (direction). Report it per field.

## Exercises

1. Run brief B on a different model (any OpenAI-compatible endpoint). How many of the 17 shared errors
   are still shared?
2. Add a field `method_paper_quote`: the sentence that states the paper's main contribution. Does
   asking for it reduce the method-paper bias?
3. Draw a random 20 % sample of the papers not in the queue and count the errors in it. Use that to
   estimate the total number of hidden errors, with an interval.

## Read more

- Page and colleagues. The PRISMA 2020 statement. BMJ 2021.
- Cohen. A coefficient of agreement for nominal scales. Educational and Psychological Measurement 1960.
- OpenAlex API documentation (works, filters, abstracts as inverted indexes).

**Next:** [A7.4 · Checking a manuscript](04-checking-a-manuscript.md)
