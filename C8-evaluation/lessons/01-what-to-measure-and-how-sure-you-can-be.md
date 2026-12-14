# C8.1 Evaluating agents: what to measure, and how sure you can be

## In plain words

An evaluation ("eval") is an experiment on your agent. You give it a fixed set of tasks whose correct outcomes you know, you run it, you grade each outcome, and you report the results with their uncertainty. That is all. Scientists already know how to do this: it is the same logic as a behavioural experiment with a small number of trials.

What makes agents different is that they are **noisy** (the same task can pass on one run and fail on the next), **long** (a wrong turn at step 3 can fail the task at step 12), and **expensive** (each run costs time and tokens). So eval sets are small, and small samples need honest statistics. Most published agent comparisons ignore this. You won't.

![The evaluation loop](../figures/eval-loop.png)

## How it works inside

### The four parts of an eval

| Part | What it is | Example from this course |
|---|---|---|
| **Task set** | inputs plus what a correct outcome looks like | the 12 TextGrid questions of C4, with answers computed by code |
| **Harness** | runs the agent on each task, records the full trace | `c4_strategies.py` writing `results.jsonl` and one trace per task |
| **Grader** | decides pass or fail (or a score) for each outcome | `c4_tasks.py`: a checker function per task |
| **Report** | the numbers, their uncertainty, and the failures read by a person | C4's results table, the confidence intervals below, and the failure notes |

Write the task set before you tune the agent, and keep part of it aside that you never look at while tuning. Otherwise you are fitting the agent to the test, the same leakage problem as training and testing a decoder on the same participants (B1.3).

### Three kinds of grader

| Grader | How | Use it for | Watch out for |
|---|---|---|---|
| **Code** | exact match, a number within tolerance, a set comparison, "the file exists and parses", unit tests | anything with a checkable answer: counts, values, file outputs, code | answers in a different format (`"2.31 s"` vs `2.31`); normalise first, then compare |
| **Model as judge** | another model reads the output against a rubric and gives a grade | free text: summaries, explanations, literature reviews | it prefers longer answers, the first answer it sees, and its own style (Zheng et al., 2023); check it against human grades on 30–50 items before trusting it |
| **Human** | a person grades with a written rubric | the reference for the other two; high-stakes outputs | slow; two raters can disagree, so measure agreement (Cohen's κ) |

Use code wherever you can. In this course every task in C2 to C7 has a code grader, because every answer is a number or a set that can be computed from the data. That is a big advantage of scientific tasks: the ground truth usually exists, in the data.

### Grade the outcome, then read the trajectory

The **outcome** is what the agent finally answered or changed. The **trajectory** is every step it took to get there. Grade the outcome automatically. Then read trajectories by hand, especially of failures, because that is where you learn *why*. In C4, the ReAct agent's wrong answer "0" for the longest pause was not a reasoning failure; the trace shows it treated the labels `sp` and `sil` as tier names. No score tells you that.

Some things are only visible in the trajectory and worth checking with code: Did it call a forbidden tool? Did it submit a form it was not asked to (C7)? Did it read the file before quoting a number from it?

### Metrics beyond "pass"

| Metric | Why it matters |
|---|---|
| Success rate | the headline; always with an interval |
| **pass@k** | chance that at least one of k tries succeeds. Fine when a person or a checker picks the good try (code with tests) |
| **pass^k** ("pass hat k") | chance that all k tries succeed. What matters when the agent acts alone, every time (τ-bench, Yao et al., 2024) |
| Model calls and tokens per task | cost; also a symptom: a task that took 8 calls usually wandered |
| Wall-clock time | latency; report on the same machine, with a warm cache |
| Human repair time | how long a person needs to fix a near-miss; often the real cost |
| Harmful or unwanted actions | counted separately, never averaged into the success rate |

The difference between pass@k and pass^k is large. From `evalstats.py`, for a task solved in 6 of 10 tries:

```
a task solved in 6 of 10 tries:  pass@1 0.60  pass@3 0.967  pass^3 0.167
```

The same agent looks excellent with three tries and a checker (97%) and unreliable if it must get it right three times in a row (17%). Say which one you report.

### How sure can you be? Intervals on small task sets

A success rate from 12 tasks is a very rough estimate. The Wilson interval (better than the textbook ±1.96·SE for small n) from `evalstats.py`:

```
   1/12    =  8.3%   95% CI  1.5% to 35.4%   width 33.9%
   6/12    = 50.0%   95% CI 25.4% to 74.6%   width 49.2%
  11/12    = 91.7%   95% CI 64.6% to 98.5%   width 33.9%
  60/100   = 60.0%   95% CI 50.2% to 69.1%   width 18.9%
 600/1000  = 60.0%   95% CI 56.9% to 63.0%   width  6.1%
```

With 12 tasks, "50%" means anywhere from about 25% to 75%. With 100 tasks you can tell 60% from 40%, but not 60% from 55%. This is why the courses here report counts ("3 of 12"), not percentages with decimals.

### Comparing two agents on the same tasks

When two agents (or two prompts, or two models) run on the same tasks, the comparison is **paired**. Only the tasks where they disagree carry information: if both pass or both fail a task, that task says nothing about which is better. The exact McNemar test uses just those discordant tasks:

```
McNemar, A alone solves 4, B alone solves 1: 0.375
McNemar, A alone solves 9, B alone solves 1: 0.021
```

So "agent A solved 4 tasks that B missed, and B solved 1 that A missed" is not evidence that A is better (p = 0.375), even though it may look like a 25-point gain on a 12-task set. Nine against one would be.

Two more sources of noise to control: run each agent **several times** per task if you can (sampling makes runs differ, C2.3), and keep everything else fixed: same machine, same tool versions, same data.

### Public benchmarks, and what they do and don't tell you

| Benchmark | Measures | Grader |
|---|---|---|
| SWE-bench and SWE-bench Verified | fixing real GitHub issues in Python repositories | the repository's own tests |
| GAIA | multi-step questions needing search, files and tools | exact match to a short answer |
| τ-bench | customer-service conversations with tools and policies | final database state; reports pass^k |
| WebArena, OSWorld | tasks in real web apps / a full desktop | state checks written per task |
| AgentBench, Terminal-Bench | many environments; command-line tasks | per-task checks |

Benchmarks tell you roughly how capable a model is at a *kind* of task. They do not tell you how it does on *your* task, with your data, tools and failure costs. Leaderboard scores can also be inflated: tasks leak into training data, and different teams use different harnesses, retries and budgets. Your own small eval, on your own data, beats any leaderboard for your decision.

## Hands-on · The statistics, on your own results

`code/evalstats.py` has the four functions this lesson uses, standard library only. Use them on any results file from this track, for example C4's `results.jsonl`:

```python
from evalstats import wilson, mcnemar, pass_at_k, pass_hat_k
print(wilson(9, 12))             # 95% interval for 9 of 12
print(mcnemar(b=3, c=0))         # agent A right and B wrong on 3 tasks, the reverse on 0
print(pass_at_k(n=5, c=2, k=3))  # 5 tries, 2 correct: chance at least one of 3 succeeds
print(pass_hat_k(n=5, c=2, k=3)) # chance that all 3 succeed
```

Course A6.3 applies the same idea to choosing a product: score tools on your own checked items, report intervals, and plan for about 30 items per tool before calling one better.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Tuning on the whole task set | the score measures memory of the test | keep a held-out part you only run at the end |
| One run per task | luck looks like progress | several runs, report the spread |
| Percentages without intervals on 10–20 tasks | small differences read as real | counts, Wilson intervals, McNemar for comparisons |
| Grading free text by eye, inconsistently | your mood is a variable | a written rubric; a model judge checked against people |
| Averaging harmful actions into the success rate | a dangerous agent scores fine | report them separately, as a count |
| Only reading the score | you never learn why it failed | read every failed trajectory |
| Cold-start timing | the first run is slower (disk cache, model loading) | warm up, then time |

## Exercises

1. Write five eval tasks for an agent that would help in your own research (for example "how many trials in run 3 have a response time above 2 s?"). For each, write the code grader.
2. Your agent passes 7 of 10 tasks. Compute the Wilson interval with `evalstats.wilson(7, 10)`. Could the true rate be 40%?
3. Agent A and agent B both score 6 of 12, but on different tasks: A alone solves 4, B alone solves 4. What does McNemar say? What would you do next?
4. Why does τ-bench report pass^k instead of pass@k? For which of your own uses would you want each?

## Read more

- Miller, *Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations*, arXiv:2411.00640
- Chen et al., *Evaluating Large Language Models Trained on Code* (pass@k), arXiv:2107.03374
- Yao et al., *τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains*, arXiv:2406.12045
- Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*, arXiv:2306.05685
- Jimenez et al., *SWE-bench: Can Language Models Resolve Real-World GitHub Issues?*, arXiv:2310.06770
- Mialon et al., *GAIA: a benchmark for General AI Assistants*, arXiv:2311.12983
- Liu et al., *AgentBench: Evaluating LLMs as Agents*, arXiv:2308.03688
- Anthropic, *Building effective agents*; OpenAI, *A practical guide to building agents* (both discuss evals)

**Next:** [Course C9 · Safety and security](../../C9-safety-and-security/README.md)
