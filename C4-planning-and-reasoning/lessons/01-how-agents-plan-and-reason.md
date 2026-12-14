# C4.1 How agents plan and reason

## In plain words

A model writes one token at a time, and each token is computed with the same fixed amount of arithmetic (Course B3). So a model cannot "think harder" about a hard question inside a single token. What it can do is **write more tokens before the answer**: intermediate steps, a plan, a check. Every technique in this course is a way of spending more tokens, and more tool calls, in a more useful order.

For an agent, *planning* means deciding which steps to take and in which order. *Reasoning* means working out the content of each step correctly. Both happen in text, and both can be organised by you, the harness designer, or left to the model.

![Four patterns](../figures/patterns.png)

## How it works inside

### Chain of thought: writing the steps down

Wei and colleagues showed in 2022 that large models answer multi-step questions (arithmetic word problems, logic puzzles) much better when the prompt shows worked examples with intermediate steps. Kojima and colleagues found that even the sentence "Let's think step by step" helps. Why it works follows directly from how a Transformer generates text: each written step becomes input for the next step, so the model can build a result in pieces instead of producing it in one token. The intermediate text is working memory.

Two refinements matter in practice:

- **Self-consistency** (Wang et al.): sample several chains of thought at a non-zero temperature and take the majority answer. Different paths make different mistakes; the common answer is more often right. It multiplies the cost by the number of samples.
- **Tree of Thoughts** (Yao et al.): explore several partial solutions, evaluate them, and expand the promising ones, like a search tree. Powerful for puzzles; rarely worth its cost for everyday agent work.

### ReAct: reasoning interleaved with actions

Yao and colleagues (2022) combined chain of thought with tool use: the model writes a *thought*, then an *action* (a tool call), then reads the *observation* (the result), and repeats. This is exactly the loop you built in Course C2. The plan is never written down as a whole; it exists step by step in the model's thoughts. ReAct adapts well to surprises, because every step is chosen after seeing the previous result. Its weaknesses you have seen in C2: wandering, repeating, stopping early, and never checking itself.

### Plan-and-execute

The alternative is to make the plan an explicit object. One call writes a numbered plan; the loop then follows it, step by step, sometimes with a separate cheaper model executing each step. Plan-and-Solve prompting (Wang et al., 2023) is the simplest version; LangGraph, the OpenAI Agents SDK and others ship planner–executor templates (Track D).

The benefits are practical. A person can read and approve the plan before anything runs (a real safety and cost control). Long tasks wander less. Plans can be stored, compared and reused. The cost is rigidity: a wrong plan is carried out faithfully, so good implementations allow **replanning** when a step's result doesn't fit.

### Reflection and verification

A third family adds a checking pass. *Reflexion* (Shinn et al.) lets an agent write a short critique of a failed attempt and try again with the critique in context. *Self-Refine* (Madaan et al.) loops generate → critique → revise. In production, the check is often a separate **verifier**: another call, sometimes another model, that receives the question and the proposed answer and judges it.

There is an important catch, documented by Huang and colleagues (*Large Language Models Cannot Self-Correct Reasoning Yet*, arXiv:2310.01798): a model asked to re-read its own answer without new information tends either to agree with itself or to "correct" a right answer into a wrong one. You saw this in Course A1.4, when Copilot's own verification invented a correction. Checks work when they bring **new evidence**: running code, recomputing in a different way, reading the source, running tests. A verifier with tools is useful; a verifier that only re-reads is mostly theatre.

### Reasoning models: thinking trained in

Since 2024 a new kind of model has become standard: **reasoning models** (OpenAI's o-series and later GPT models with reasoning, Claude with extended and adaptive thinking, Gemini thinking models, DeepSeek-R1, Qwen3 thinking models). Before each visible reply they write a long stretch of reasoning tokens, which the provider may hide, summarise, or show.

The difference from "let's think step by step" is how they were trained (Courses B4 and B6). After the usual pretraining and instruction tuning, these models get **reinforcement learning on problems with checkable answers**: maths with known results, code with unit tests, puzzles with verifiers. The model is rewarded when its final answer is right, whatever the reasoning looked like. Over many updates it learns habits that lead to right answers: breaking problems down, trying alternatives, checking intermediate results, backtracking. DeepSeek's R1 report (arXiv:2501.12948) describes this openly, including the observation that longer reasoning and self-checking emerged during training without being demonstrated.

Three consequences for agent builders:

1. **Reasoning costs tokens.** Thinking tokens are billed as output tokens and take time to generate. A step that took 3 seconds can take 30.
2. **You control the depth.** Every provider has a setting: Anthropic's `thinking` with an `effort` level in `output_config`, OpenAI's `reasoning={"effort": ...}`, Gemini's thinking budget or level. Lower effort for routine steps, higher for hard ones. Check the current documentation, as names and defaults change between model versions.
3. **Interleaved thinking.** Current reasoning models can think between tool calls, not just before the first one. The model reads a result, reasons about it, then decides the next call. This is ReAct with the "thought" made much longer and trained rather than prompted.

### The idea underneath: test-time compute

All four patterns spend extra computation *when the question is asked* rather than during training. This is often called **test-time compute** (or inference-time scaling). OpenAI's o1 report and later studies (for example Snell et al., arXiv:2408.03314) found that on hard problems, spending more compute at answer time can buy as much accuracy as a much larger model. But the gain depends on the problem. For a question with one quick, checkable step, extra thinking adds cost and little else. The hands-on below lets you measure this trade-off on twelve real questions.

## Which pattern when?

| Situation | Start with | Why |
|---|---|---|
| Short task, a few tool calls | ReAct | simplest; most of what C2 built |
| Long task, or a person must approve the steps | plan-and-execute with replanning | the plan is visible and reviewable |
| Answers that can be checked by computation or tests | ReAct + a tool-using verifier | the check brings new evidence |
| Hard reasoning inside a step (maths, logic, tricky code) | a reasoning model at higher effort | trained for it; pay only where needed |
| Many parallel subtasks | an orchestrator with sub-agents (Course C6) | each sub-agent keeps a small context |

## Hands-on · Four strategies, twelve questions

`code/c4_strategies.py` runs the same model on twelve questions about the ds004408 stimulus and EEG file (`code/c4_tasks.py`; every expected answer is computed from the files by code) with four strategies: `react` (the C2 loop), `plan` (a written plan first, then the loop), `verify` (react, then a second agent with a fresh context recomputes the answer) and `thinking` (react with a reasoning model).

```bash
cd code
python c4_strategies.py react          # then plan, verify, thinking; --tasks 1,4,7 to pick tasks
```

Each run appends one line per task to `results.jsonl`: correct or not, model calls, tokens and seconds. Make a table of correct answers, tokens and time per strategy, and compare strategies with the statistics from Course C8 (Wilson intervals; McNemar's test for paired results). With twelve tasks, expect wide intervals. The point is to see *where* each strategy spends its tokens and *which* questions it changes, not to crown a winner.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Asking the model to "double-check" without tools | it agrees with itself, or breaks a right answer | verify with code, sources or tests |
| Maximum reasoning effort everywhere | slow and expensive, often no more accurate | measure per task type; raise effort where it pays |
| A plan nobody reads | the overhead of planning without the review benefit | show plans to people at the steps that matter |
| No replanning | the agent follows a plan the data have already disproved | let a step's result trigger a new plan |
| Reading hidden reasoning as an explanation | the visible summary may not reflect what drove the answer | judge by results and tool evidence, not by the reasoning text |

## Exercises

1. Explain in your own words why writing steps helps a model that does a fixed amount of computation per token.
2. You have a budget of 5 model calls per question. Compare self-consistency (5 samples, majority vote) with ReAct + one verifier pass. Which suits a counting question about a data file better, and why?
3. Look up the reasoning-effort setting for one provider you use. What are its levels, what is its default, and how are thinking tokens billed?
4. Read the abstract of Huang et al. (arXiv:2310.01798). What condition makes self-correction work in their experiments?

## Read more

- Wei et al., *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models*, arXiv:2201.11903
- Kojima et al., *Large Language Models are Zero-Shot Reasoners*, arXiv:2205.11916
- Wang et al., *Self-Consistency Improves Chain of Thought Reasoning in Language Models*, arXiv:2203.11171
- Yao et al., *ReAct: Synergizing Reasoning and Acting in Language Models*, arXiv:2210.03629
- Yao et al., *Tree of Thoughts: Deliberate Problem Solving with Large Language Models*, arXiv:2305.10601
- Wang et al., *Plan-and-Solve Prompting*, arXiv:2305.04091
- Shinn et al., *Reflexion: Language Agents with Verbal Reinforcement Learning*, arXiv:2303.11366
- Madaan et al., *Self-Refine: Iterative Refinement with Self-Feedback*, arXiv:2303.17651
- Huang et al., *Large Language Models Cannot Self-Correct Reasoning Yet*, arXiv:2310.01798
- DeepSeek-AI, *DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning*, arXiv:2501.12948
- Snell et al., *Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters*, arXiv:2408.03314

**Next:** [Course C5 · Connecting tools with MCP](../../C5-mcp/README.md)
