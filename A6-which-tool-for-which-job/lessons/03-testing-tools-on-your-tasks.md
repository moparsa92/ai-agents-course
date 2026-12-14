# A6.3 · Testing tools on your own tasks

## In plain words

Benchmarks and leaderboards tell you how a model does on someone else's tasks. You need to
know how a tool does on *yours*. The good news is that you already know how to find out:
it is a small experiment, and you run experiments for a living. You choose items with
known answers, give every tool the same input, score the outputs blind against the source,
and report the result with its uncertainty. This lesson gives you the protocol, a script
that does the statistics, and the uncomfortable number that tells you how many items you
need.

## Start with the A1 numbers

Course A1 checked twelve answers: three dataset counts from each of four assistants. The
file `code/a1_results.csv` has one row per answer, scored 1 if it matched the EEG files and
0 if not. Run the script on it:

```bash
cd code
python score_tools.py a1_results.csv
```

This is the real output:

```text
tool         right   share   95% interval
ChatGPT      1 of 3     33%   6% to 79%
Claude       2 of 3     67%   21% to 94%
Gemini       2 of 3     67%   21% to 94%
Copilot      3 of 3    100%   44% to 100%
all tools    8 of 12    67%   39% to 86%

Pairs (Fisher's exact test, two-sided):
  ChatGPT vs Claude: 1/3 vs 2/3, p = 1.00
  ChatGPT vs Gemini: 1/3 vs 2/3, p = 1.00
  ChatGPT vs Copilot: 1/3 vs 3/3, p = 0.40
  Claude vs Gemini: 2/3 vs 2/3, p = 1.00
  Claude vs Copilot: 2/3 vs 3/3, p = 1.00
  Gemini vs Copilot: 2/3 vs 3/3, p = 1.00

Items per tool needed before 90% vs 60% correct is clearly different
    3 items each: p = 1.000
   10 items each: p = 0.303
   20 items each: p = 0.065
   30 items each: p = 0.015
   50 items each: p = 0.001
```

![The A1 scorecard with intervals](../figures/a1-scorecard.png)

Read it slowly. Copilot's 3 of 3 is consistent with a true accuracy anywhere from 44% to
100%. ChatGPT's 1 of 3 is consistent with anything from 6% to 79%. The best against the
worst gives p = 0.40. Three items can't tell four tools apart, and that is true of almost
every "I tried four AIs and here is the winner" post you will read.

The last block answers the planning question. Suppose one tool is really right 90% of the
time and another 60%, a difference you would certainly care about. With 10 items each you
would usually not see it (p = 0.30). With 30 items each you would (p = 0.015). **Plan for
about 30 checked items per tool** before you call one better than another, more if the
difference you care about is smaller.

### How the two statistics work

**The Wilson interval** is the interval for a proportion that behaves well with small
samples and with scores of 0% or 100%. The simple formula you may remember, p ± 1.96·√(p(1−p)/n),
gives an interval of zero width for 3 of 3, which is plainly wrong. Wilson's interval
pulls the centre towards 50% by an amount that shrinks as n grows, so 3 of 3 gives 44% to
100%, not 100% to 100%. The function in `score_tools.py` is ten lines and is the textbook
formula.

**Fisher's exact test** compares two proportions using the exact probability of every
possible 2 × 2 table with the same totals. With small counts it is the right test; a
chi-square test would need at least five expected counts in each cell. The script's
result for 1/3 against 3/3 (p = 0.40) matches `scipy.stats.fisher_exact`.

If the same items are given to both tools, the scores are *paired*, and McNemar's exact
test, which looks only at the items where the two tools disagree, is more powerful. With
30 or more items, use it. Course C8 covers evaluation statistics in depth, including
bootstrap intervals and how to compare many tools without fooling yourself.

## The protocol

| Step | What to do | Why |
|---|---|---|
| 1. Write the task as you really do it | the same wording, files and context you would use on a normal day | a tool that wins on a tidy version of the task may lose on yours |
| 2. Choose items with checkable answers | counts, values from a table, references, code that must pass a test | if you can't check an item, you can't score it |
| 3. Fix the answers before you run | write the correct answer for every item from the source | otherwise the tools' answers will shape what you call correct |
| 4. Same input for every tool | same prompt, same files, a new chat each time, memory and personalisation off | earlier chats and memories change the answer |
| 5. Record what you ran | product, plan, model name shown, mode (search on or off, thinking on or off) | the result belongs to that setting, not to the brand |
| 6. Run each item more than once | three runs per item if you can | most tools sample with some randomness; one run can be lucky |
| 7. Score blind | hide the tool names (a script can shuffle and relabel) before you score | you already have a favourite |
| 8. Score more than "right or wrong" | also: did it warn, did it say "I don't know", did it invent anything | a wrong answer with a warning costs less than a confident one |
| 9. Report with intervals | `score_tools.py` | a bare percentage overstates what you know |
| 10. Re-test when the tool changes | keep the items and the answers; rerun on the new version | models change without notice; your items are the stable part |

Steps 4 and 5 are where most comparisons go wrong. A chat app may silently route your
question to a different model (Gemini's "auto model selection" in A1.3 is one example), so
write down what the screen shows. And keep the score sheet without any date in the file
names or the report: what matters for repeating the test is the product, plan, model and
mode, which you have written down.

## A score sheet you can copy

`code/score_sheet_template.csv` has the four columns the script needs:

```text
tool,item,correct,note
ToolA,item 1 (what you asked; what the source says),1,
ToolA,item 2,0,
```

Use `note` for what the tool said and what the source said, so that someone else can check
your scoring. If you score more than right or wrong, add columns (for example `warned`,
`invented`) and copy the counting lines in the script for each.

## Weighing the result against the other criteria

A score is one input. Put it in a table with the criteria from A6.2 and decide:

| | Tool X | Tool Y |
|---|---|---|
| Correct, with 95% interval | 26 of 30 (70% to 95%) | 21 of 30 (52% to 83%) |
| Invented anything | 0 | 2 |
| Data may be used for training on our plan | no | yes, unless switched off |
| Shows its work in a checkable form | files and code | web citations |
| Repeatable (fixed model, saved trace) | yes, through the API | no, app only |
| Cost per month for the lab | higher | lower |

These numbers are made up to show the layout; the intervals are the real Wilson intervals
for those counts. In a table like this the decision is usually easy, and rarely decided by
accuracy alone.

## Common mistakes

| Mistake | Better |
|---|---|
| deciding from 3 to 5 examples | about 30 checked items per tool |
| asking the tool whether its answer is right | check against the source; A1.4 showed a self-check inventing a correction |
| using one tool's answer as the "truth" for another | answers come from the files, the paper or the database |
| comparing a free plan with a paid plan and calling it a comparison of companies | compare like with like, and say what you compared |
| keeping the score sheet but not the prompts | save the exact prompts and files, so the test can be rerun on the next version |

## Exercises

1. Choose ten items from your own work with answers you can check in under two minutes
   each. Write the answers first. Run two tools and score them with `score_tools.py`.
2. Using the script's last block as a guide, how many items would you need to tell 80% from
   70%? Change the two numbers in the loop and run it.
3. Re-score your ten items with a second column, `warned`. Does the ranking of the two
   tools change?

**Back to:** [Course A6 overview](../README.md) · **Test:** [A6 test](../test.md)
