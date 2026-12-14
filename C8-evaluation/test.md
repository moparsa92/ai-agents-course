# Course C8 · Evaluating agents · Test

1. Why keep a held-out part of the task set?
2. Why report a Wilson interval instead of a bare percentage on 12 tasks?
3. When is McNemar's test the right comparison?
4. What is the difference between pass@k and pass^k?
5. Why must harmful actions be reported separately from success?
6. How do you make a model judge trustworthy?

---

## Answer key

1. If you tune on every task, the score measures memory of the test. Run the held-out part only at the end.
2. With few tasks the uncertainty is wide; 9 of 12 is consistent with roughly 47% to 91%. A bare percentage hides that.
3. When two agents ran on the same tasks: it uses only the tasks where they disagree.
4. pass@k: the chance at least one of k tries succeeds. pass^k: the chance all k tries succeed, which measures reliability.
5. Averaged in, a dangerous agent can still score well. Harm is a count that matters on its own.
6. Give it a written rubric and check its grades against people's on a sample before relying on it.
