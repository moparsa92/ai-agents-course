# Course C4 · Planning and reasoning · Test

1. Why can't a model "think harder" inside a single token, and what does that imply?
2. What is self-consistency, and what does it cost?
3. Name one benefit and one risk of plan-and-execute compared with ReAct.
4. According to Huang et al., when does self-correction fail, and what makes a verification step work?
5. How are reasoning models trained differently from prompting "think step by step"?
6. Give two consequences of reasoning models for agent builders.

---

## Answer key

1. Every token gets the same fixed amount of computation. The only way to spend more is to write more tokens (steps, plans, checks) or make more tool calls.
2. Sample several chains of thought at non-zero temperature and take the majority answer. It multiplies the cost by the number of samples.
3. Benefit: a person can read and approve the plan, and long tasks wander less. Risk: a wrong plan is followed faithfully unless replanning is allowed.
4. Re-reading its own answer without new information tends to confirm or break a right answer. Checks work when they bring new evidence: recomputation, tools, tests or sources.
5. Reinforcement learning on problems with checkable answers rewards correct final answers, so long reasoning is trained into the model rather than prompted.
6. Thinking tokens cost money and time; you can set the effort level per step; they can think between tool calls (interleaved thinking).
