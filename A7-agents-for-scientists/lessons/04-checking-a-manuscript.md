# A7.4 · Checking a manuscript: recompute the statistics, verify every reference

## In plain words

Before you submit a paper, or while you review one, three kinds of errors are easy for a
machine to find and easy for a tired person to miss: a p-value that doesn't match its test
statistic, a reference that doesn't exist or points to the wrong paper, and a number that
changes between sections. None of these needs an intelligent agent. Two of them need only
code. The third needs a model to *find* the statements and code to *check* them.

This lesson builds the three checkers and runs them on a short, made-up manuscript with
six planted errors and one result that looks wrong but isn't. Then it runs them the way
you would in practice: on your own draft, before a co-author or a reviewer does.

The idea isn't new. **statcheck** (Nuijten and colleagues, 2016) recomputed p-values in
psychology papers and reported that about half of the papers that used significance tests
contained at least one p-value inconsistent with its test statistic and degrees of freedom,
and about one in eight contained an inconsistency large enough to change the conclusion.
What is new is that you can now write such a checker for your own field in an afternoon,
with an agent's help, and add the parts that need language understanding.

## The diagram

```
  manuscript.md
      │
      ├──► check_stats.py ──── code only ───► each t, F, r, χ² recomputed; rounding allowed for
      │                                         → consistent / inconsistent / DECISION ERROR
      │
      ├──► check_refs.py ───── code + Crossref ─► each DOI looked up; title, first author, year compared
      │                                         → ok / PROBLEM / DOI NOT FOUND
      │
      └──► check_consistency.py
               model: find every statement of N  ──► code: is each quote really in the text?
               code: N implied by every df        ──► code: do all the Ns agree?
```

Code does everything that has one right answer. The model does only the step that needs
reading: finding sentences that state a sample size in any wording. Its output is then
checked by code, because a model asked to quote can still paraphrase.

## The test manuscript

[`code/a7_4/manuscript.md`](../code/a7_4/manuscript.md) is a 400-word excerpt of an EEG
study that does not exist: abstract, methods, results with seven statistical tests, and six
references. The planted problems:

| # | Problem | Where | Which checker should find it |
|---|---|---|---|
| 1 | t(23) = 1.48 reported with p = .015; the real p is .15 | results | statistics |
| 2 | F(2, 44) = 3.05 reported as p < .05; the real p is .057 | results | statistics |
| 3 | "all 25 participants" when 24 were analysed | results | consistency |
| 4 | F(2, 44) implies 23 participants, not 24 | results | consistency |
| 5 | Broderick et al. cited as 2019; the paper is from 2018 | references | references |
| 6 | Crosse et al. 2016 with one digit of the DOI wrong; the wrong DOI exists and belongs to another paper | references | references |
| 7 | Hartmann & Okafor 2021 does not exist | references | references |
| – | t(23) = 2.07, p = .049, which *looks* wrong (the computed p is .0499) but is consistent once you allow for rounding of the t value | results | statistics, as a false alarm to avoid |

(Problems 3 and 4 are two faces of the same error, an inconsistent sample size, so the
manuscript header counts six errors.)

## Part 1 · Recomputing the statistics

```bash
cd code/a7_4
python check_stats.py manuscript.md
```

```text
t(23) = 2.31, p = .030             recomputed p = 0.0302 (range 0.0299 to 0.0305)  consistent
t(23) = 1.48, p = .015             recomputed p = 0.1524 (range 0.1511 to 0.1538)  DECISION ERROR
F(2, 46) = 4.12, p = .023          recomputed p = 0.0226 (range 0.0225 to 0.0227)  consistent
F(2, 44) = 3.05, p < .05           recomputed p = 0.0575 (range 0.0572 to 0.0577)  DECISION ERROR
r(22) = .41, p = .047              recomputed p = 0.0466 (range 0.0437 to 0.0496)  consistent
χ2(1) = 3.20, p = .07              recomputed p = 0.0736 (range 0.0734 to 0.0739)  consistent
t(23) = 2.07, p = .049             recomputed p = 0.0499 (range 0.0494 to 0.0504)  consistent
```

### How it works inside

1. **Find the tests.** Four regular expressions match `t(df) = x`, `F(df1, df2) = x`,
   `r(df) = x` and `χ2(df) = x`, each followed by `p =`, `p <` or `p >`.
2. **Recompute p.** Two-sided p from the t distribution for t; the upper tail of F; for r,
   convert to t with t = r·√(df / (1 − r²)); the upper tail of χ².
3. **Allow for rounding.** A reported t of 2.07 means the true value was somewhere between
   2.065 and 2.075. The script computes p at both ends and accepts any reported p that
   falls in that range after rounding to the reported number of decimals. Without this
   step the last row would be a false alarm, and a checker that cries wolf is soon ignored.
4. **Grade the problem.** A mismatch is a *decision error* when the recomputed p and the
   reported p fall on different sides of .05.

A first version of this script had a bug that is worth knowing about: it treated "p < .05"
as *not significant*, because .05 is not less than .05. The F(2, 44) row came out as merely
"inconsistent" instead of a decision error. The fix was one line. The lesson is that a
checker is code like any other: test it on cases where you know the answer before you
trust it on cases where you don't. That is exactly what the planted manuscript is for.

### What it can't see

It only reads results written in the standard format. "The effect was significant
(t = 2.3)" with no degrees of freedom, a table of results, or a statistic in a figure
caption will be missed. It also can't tell whether a test was the right one; that is a
reviewer's question.

## Part 2 · Checking every reference

```bash
python check_refs.py manuscript.md
```

```text
Broderick (2019) 10.1016/j.cub.2018.01.080
    PROBLEM: year 2019 is not a publication year of this paper ([2018])
Crosse (2016) 10.3389/fnhum.2016.00640
    PROBLEM: title does not match: the DOI belongs to 'Refining an Asynchronous Telerehabilitation Platform for Speech-Langua' by Hill
Di Liberto (2015) 10.1016/j.cub.2015.08.030
    ok: years on record [2015]
Ding (2012) 10.1073/pnas.1205381109
    ok: years on record [2012]
Hartmann (2021) 10.1523/JNEUROSCI.2201-20.2021
    DOI NOT FOUND: the DOI is not registered; the reference may not exist
O'Sullivan (2015) 10.1093/cercor/bht355
    ok: years on record [2014, 2015]
```

### How it works inside

For each reference the script asks Crossref (`api.crossref.org/works/<doi>`, free, no key)
for the record, then compares three things:

- **The title**, with a similarity ratio. This is the check that catches the Crosse
  reference. The DOI with one digit changed is a real DOI. It belongs to a paper on speech
  telerehabilitation. A checker that only asks "does the DOI resolve?" would pass it.
- **The first author's family name**, compared on letters only. The first version compared
  the raw strings and reported "first author is Di Liberto, not Di Liberto": Crossref used a
  different kind of space. Normalise names before comparing them.
- **The year**, accepting any of the online, print and issue years. O'Sullivan et al. was
  published online in 2014 and in print in 2015, and both are correct to cite. This is the
  same subtlety that the A2 lesson found when a research agent and a person disagreed about
  a year.

A reference with no DOI needs a bibliographic search instead (`api.crossref.org/works?query.bibliographic=...`)
and a person to look at the best match. And "DOI NOT FOUND" means what it says: the DOI is
not registered. It is strong evidence that a reference was invented, but search for the
title before you accuse anyone. Some older or regional journals have no DOIs at all.

## Part 3 · Does the sample size agree everywhere?

This is the check that needs a model. Sample sizes appear in many wordings ("Twenty-six
participants were recorded", "leaving 24 for analysis", "all 25 participants") and are also
*implied* by degrees of freedom. The script splits the work:

1. **The model** gets the text and a brief: list every sentence that states how many
   participants were recorded, excluded or analysed, with the exact quote and the number.
2. **Code** checks each quote is really in the text, character for character.
3. **Code** computes the N implied by each test: paired t, N = df + 1; correlation,
   N = df + 2; one-way repeated-measures F(k − 1, d2), N = d2 / (k − 1) + 1.
4. **Code** compares all the Ns and prints any disagreement for a person to resolve.

```bash
python check_consistency.py manuscript.md      # needs the local model server from Course D0
```

The output ([`consistency_output.txt`](../code/a7_4/consistency_output.txt)):

| Source | What it found |
|---|---|
| Model, quotes verified by code | 26 recorded; 2 excluded; 24 analysed; and "Across all 25 participants" |
| Code, from degrees of freedom | three t(23) and r(22) imply N = 24; F(2, 46) implies 24; **F(2, 44) implies 23** |
| Verdict | INCONSISTENT: the stated N (24) disagrees with 25 in the text and with 23 implied by one F test |

Both planted problems (3 and 4) were found, and every quote the model returned was found word
for word in the manuscript, so nothing was invented. Two details are worth noticing. The model
labelled the "all 25 participants" sentence as "recorded", which is not quite what it says; the
label does not matter, because code compares the numbers, and the number is the error. And the
script does not decide which N is right. It cannot: the manuscript says 24 in one place, 25 in
another and implies 23 in a third. That decision goes to a person, which is the correct design.

## Running it on your own manuscript

1. Export your draft to plain text or Markdown (`pandoc draft.docx -o draft.md`).
2. Run the three checkers. Each takes seconds, except the model step.
3. Treat every flag as a question, not a verdict. Look at each one in the PDF.
4. Keep the output with the submission files. If a reviewer asks how you checked your
   statistics, you have an answer.

To adapt the checkers to your field, ask a coding agent (A3) to add the tests you report:
"add support for Wilcoxon W with z and p" or "read the statistics from Table 2 of this
CSV". Give it the planted manuscript and tell it the expected output first. That makes the
agent's work checkable, the same way the test made the translation in A7.5 checkable.

## Using these as a reviewer

Running a script on a manuscript you are reviewing, on your own computer, is not the same
as uploading it to an AI service. The reference and statistics checkers send only DOIs to
Crossref. The consistency checker uses a local model, so the text never leaves your
machine. Still read the journal's reviewer policy (A7.8): some ask you to disclose any
automated tools you used.

## Common mistakes

| Mistake | Better |
|---|---|
| asking a chat assistant "are the statistics in this paper correct?" | recompute them with code; a model guessing p-values is no check |
| treating "the DOI resolves" as "the reference is right" | compare the title and first author too |
| flagging p = .049 for t(23) = 2.07 | allow for rounding of the reported statistic |
| trusting a checker you haven't tested | run it on a manuscript with known, planted errors first |
| accepting a model's quotes as quotes | check every quote is in the text, with code |

## Exercises

1. Add a GRIM check (Brown and Heathers, 2017): with N participants answering on an integer
   scale, a reported mean must be a multiple of 1/N. Plant a mean of 3.47 with N = 24 and see
   if your check catches it.
2. Run `check_refs.py` on the reference list of a paper you know well. How many references
   have no DOI, and how would you check those?
3. Change `t(23) = 2.07, p = .049` to `t(23) = 2.07, p = .04`. What does the checker say, and
   is it right?

## Read more

- Nuijten, M. B., et al. (2016). The prevalence of statistical reporting errors in
  psychology (1985–2013). *Behavior Research Methods*.
- Brown, N. J. L., & Heathers, J. A. J. (2017). The GRIM test. *Social Psychological and
  Personality Science*.
- Crossref REST API documentation.

**Next:** [A7.5 · From MATLAB to tested Python](05-matlab-to-tested-python.md)
