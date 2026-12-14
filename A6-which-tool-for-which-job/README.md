# Course A6 · Which tool for which job

By now you have used chat assistants, research agents, coding agents, browser agents and
workflows, and checked every one against the source. This short course turns those
results into decisions: what each kind of tool is for, how to choose between products of
the same kind, and how to test tools on your own work so that the choice rests on evidence
rather than on a leaderboard or a post that tried four tools on three questions.

![Six questions that choose the kind of tool](figures/decision-path.png)

| Lesson | What you learn |
|---|---|
| [A6.1 The same task, every tool](lessons/01-same-task-every-tool.md) | the A1 and A2 results side by side; the six kinds of failure you saw, and the habit that prevents each |
| [A6.2 Choosing a tool by the job](lessons/02-choosing-by-job.md) | the decision path; a map of every kind of agent tool with the names you will hear; five criteria (data, checkability, repeatability, cost, autonomy); twelve situations from a lab |
| [A6.3 Testing tools on your own tasks](lessons/03-testing-tools-on-your-tasks.md) | a ten-step protocol; Wilson intervals and Fisher's exact test on the A1 scores; why you need about 30 items per tool |
| [Test](test.md) | ten questions with an answer key |

## Files

| File | What it is |
|---|---|
| `code/score_tools.py` | scores tools from a CSV, with 95% Wilson intervals and pairwise Fisher tests, and shows how many items a comparison needs |
| `code/a1_results.csv` | the twelve checked answers from Course A1 |
| `code/score_output.txt` | the script's output on those answers |
| `code/score_sheet_template.csv` | an empty score sheet to copy |
| `figures/` | made by `_tools/make_a6.py` |

```bash
cd code
python score_tools.py a1_results.csv        # standard library only, no installs
```

**Next:** [Course A7 · AI agents for scientists](../A7-agents-for-scientists/README.md)
