# A5.2 The seven patterns for connecting agents

## In plain words

Almost every multi-agent system you will meet, from a Zapier automation to a company's
research platform, is put together from seven building blocks. Five were named by
Anthropic in *Building effective agents* (chain, routing, parallel, orchestrator-workers,
evaluator-optimizer). The other two, handoff and human in the loop, are how the OpenAI
Agents SDK, Microsoft Agent Framework, Google ADK and the no-code platforms let control
move between agents and people. Learn the seven and you can read any architecture diagram
and say what it is doing.

Each pattern below has a diagram, a plain description, the situations it suits, what it
costs, how it fails, and the few lines of Python that implement it. The code is from
[`code/workflow.py`](../code/workflow.py), which is short enough to read in one sitting
and which the worked example in A5.6 uses for every step.

## How it works inside

### 1 Chain (prompt chaining, pipeline)

![Chain](../figures/pattern-chain.png)

Fixed steps in a fixed order; each step's output is the next step's input. Between steps
you can put a **gate**: a check that stops the chain if the output is wrong.

```python
def chain(steps, x):
    for step in steps:
        x = step(x)
    return x
```

- **Use it when** the job splits cleanly into steps that are always the same: transcribe,
  then extract, then summarise; or extract numbers, then analyse, then write.
- **Why it works:** each model call does one small thing with a short, focused brief,
  which is more reliable than one giant prompt doing everything.
- **Cost:** one call per step, known in advance.
- **How it fails:** an early mistake flows downstream and gets more confident at every
  step. The gate is the cure.
- **In the tools:** a Zap in Zapier, a scenario in Make, nodes in a row in n8n,
  `SequentialAgent` in Google ADK, `Process.sequential` in CrewAI, edges in a LangGraph
  graph, the sequential orchestration in Microsoft Agent Framework.

### 2 Routing

![Routing](../figures/pattern-route.png)

A classifier (a small model call, or a rule) reads the input and sends it down one of
several paths. Only one path runs.

```python
def route(classify, routes, item, default=None):
    label = classify(item)
    handler = routes.get(label, default)
    return label, (handler(item) if handler else None)
```

- **Use it when** inputs come in kinds that need different handling: empirical studies
  versus reviews; a question about data versus a question about statistics; easy questions
  to a cheap model and hard ones to an expensive model.
- **Why it works:** each path gets a brief written for its kind of input, instead of one
  brief that tries to cover everything.
- **Cost:** one extra, short call per item (the classifier answers with one word).
- **How it fails:** misrouting. In the A5.6 run the router labelled some papers as
  empirical EEG studies when they were not about EEG at all; a router needs its own check
  (see A5.6).
- **In the tools:** Paths in Zapier, Router in Make, Switch and If in n8n,
  `add_conditional_edges` in LangGraph, `@router` in CrewAI Flows.

### 3 Parallel (map, then merge; also called sectioning or fan-out/fan-in)

![Parallel](../figures/pattern-parallel.png)

The same work on many inputs at the same time, or different checks on the same input at
the same time; code merges the results. A variant, **voting**, runs the same task several
times and takes the majority, which reduces random errors.

```python
def parallel_map(fn, items, workers=4):
    def safe(it):
        try:
            return fn(it)
        except Exception as e:      # one bad item must not sink the batch
            return {"error": f"{type(e).__name__}: {e}"}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(safe, items))
```

- **Use it when** you have many independent items (papers, subjects, files) or several
  independent checks (statistics, ethics, clarity reviewers for one manuscript).
- **Why it works:** wall-clock time drops to roughly that of the slowest item, and each
  call sees one item only.
- **Cost:** the same number of calls as doing them one by one; you pay in rate limits, not
  tokens. With a local model on one machine there is no speed-up at all, because the model
  answers one request at a time; parallelism pays off with a cloud API.
- **How it fails:** one failing item crashing everything (hence `safe`), hitting the
  provider's rate limit, and merges that hide disagreement (always keep each item's result).
- **In the tools:** Looping in Zapier, Iterator and Aggregator in Make, n8n's item
  processing and Split Out, `ParallelAgent` in ADK, the `Send` API in LangGraph,
  concurrent orchestration in Microsoft Agent Framework.

### 4 Orchestrator-workers

![Orchestrator-workers](../figures/pattern-orchestrator.png)

A planner agent reads the goal and decides **at run time** what the subtasks are; workers
carry them out; code (or the planner) merges the results. The difference from parallel:
nobody knew the subtasks in advance.

```python
def orchestrate(planner, worker, merge, goal, workers=4):
    subtasks = planner(goal)                      # a model writes the plan
    results = parallel_map(worker, subtasks, workers)
    return subtasks, merge(results)
```

- **Use it when** the shape of the work depends on the input: which databases to search
  depends on the question; which files to change depends on the bug. Deep research
  products (A2) and coding agents' sub-agents (A3) work this way.
- **Why it works:** each worker gets a fresh, small context; the orchestrator only sees
  short results. It is a context-management technique more than an intelligence one
  (Course C6).
- **Cost:** high. Anthropic reported that its multi-agent research system used roughly
  fifteen times the tokens of a chat; it was worth it for broad questions only.
- **How it fails:** vague briefs to workers (duplicated or off-target work), a planner that
  splits a sequential job, and an orchestrator that rewrites the workers' numbers. In A5.6
  the planner wrote queries such as "envelope tracking study population", which brought in
  papers on bird climate envelopes and postal envelopes: a planner needs a narrow brief,
  and its output still needs filtering.
- **In the tools:** subagents in Claude Code and the Claude Agent SDK, agents-as-tools in
  the OpenAI Agents SDK and Strands, the AI Agent Tool in n8n, hierarchical process in
  CrewAI, supervisor graphs in LangGraph, Magentic orchestration in Microsoft Agent
  Framework.

### 5 Evaluator-optimizer (generator and critic)

![Evaluator-optimizer](../figures/pattern-evaluator.png)

One agent produces, another evaluates and sends feedback, the first revises. Always with a
maximum number of rounds.

```python
def evaluate_optimize(generate, evaluate, max_rounds=3):
    feedback = None
    for rnd in range(1, max_rounds + 1):
        draft = generate(feedback)
        ok, feedback = evaluate(draft)
        if ok:
            return draft, True, rnd
    return draft, False, max_rounds
```

- **Use it when** you can say clearly what "good" means: every number traceable to the
  table, every quote found in the source, the code passes the tests, the abstract is under
  250 words.
- **Why it works:** checking is easier than producing. A code evaluator is perfectly
  reliable at the checks it can do; a model evaluator with a narrow brief ("list unsupported
  claims") catches things code cannot.
- **Cost:** one to `max_rounds` times the generation cost.
- **How it fails:** an evaluator that is never satisfied (hence the round limit), and an
  evaluator that shares the generator's blind spots. When both are the same model with
  similar prompts, they tend to agree with each other's mistakes; give the evaluator code
  checks or a different model where you can.
- **In the tools:** `LoopAgent` in ADK, a cycle in a LangGraph graph, a loop back to an
  earlier node in n8n, guardrails in the OpenAI Agents SDK (a check that can stop a run).

### 6 Handoff

![Handoff](../figures/pattern-handoff.png)

A triage agent reads the request and passes the **whole conversation** to a specialist,
who then owns it and answers the user directly. Compare orchestrator-workers: there the
orchestrator keeps control and receives results back; in a handoff, control moves.

```python
def handoff(triage, specialists, request):
    name = triage(request)
    if name not in specialists:
        return name, "No specialist for this; a person should take it."
    return name, specialists[name](request)
```

- **Use it when** you are building something people talk to (a lab help desk, a data
  steward bot) and different kinds of question need different expertise and different
  tools.
- **Cost:** low; one triage call, then the specialist works as a single agent.
- **How it fails:** ping-pong between specialists, and a specialist receiving a request it
  should have handed on. Give each one a way out: hand back to triage, or to a person.
- **In the tools:** `handoffs=[...]` in the OpenAI Agents SDK, `transfer_to_agent` in ADK,
  handoff orchestration in Microsoft Agent Framework, `handoff_to_user` and Swarm in
  Strands, `langgraph-swarm`.

### 7 Human in the loop

![Human in the loop](../figures/pattern-human.png)

The workflow stops and waits for a person to approve, edit or reject.

```python
def human_gate(summary, auto_yes=False):
    print("APPROVAL NEEDED\n" + summary)
    return True if auto_yes else input("Continue? [y/N] ").strip().lower() == "y"
```

- **Use it before** anything costly or hard to undo: sending an email to a participant,
  deleting data, spending money, submitting a form, posting, merging code. Also at points
  where your judgement is the point: which papers to include, which hypothesis to pursue.
- **How it fails:** approval fatigue (people click yes without reading). Ask rarely, and
  show what matters: the list of papers, the recipients, the diff.
- **In the tools:** "Require approval before running" per tool in Zapier's AI steps, n8n's
  wait-for-approval nodes, `interrupt()` in LangGraph, tool approval in Microsoft Agent
  Framework and the OpenAI Agents SDK, permission modes in Claude Code and Codex (A3).

### Combining them

Real systems nest the patterns. The worked example in A5.6 uses six of the seven:

| Step | Pattern |
|---|---|
| planner writes three queries, three searchers run them | orchestrator-workers, with parallel workers |
| you approve the paper list | human in the loop |
| each paper goes to "empirical", "review", "method" or "off-topic" | routing |
| the extractor runs on every empirical paper | parallel |
| the checker rejects an extraction and the extractor tries once more | evaluator-optimizer |
| extract, check, analyse, write, review, report | chain |

### A short history of the names

The ideas are old. Blackboard systems (HEARSAY-II, speech understanding in the 1970s)
had specialist "knowledge sources" writing to a shared board; multi-agent systems research
in the 1990s gave us agent communication languages (KQML, FIPA-ACL) and the contract net
protocol, an ancestor of orchestrator-workers. With LLMs the same designs came back: AutoGPT
and BabyAGI (2023) were early planner-executor loops; CAMEL and ChatDev role-played teams;
AutoGen made conversations between agents a programming model; LangGraph turned
workflows into explicit graphs; OpenAI's Swarm (2024) introduced lightweight handoffs that
became the Agents SDK; and in 2025 the field converged on MCP for tools and A2A for
agent-to-agent traffic (A5.5). Knowing this lineage helps in interviews: every new
framework is a new syntax for patterns that have names.

## Hands-on

```bash
cd A5-agent-workflows/code
python ../../D0-framework-setup/code/llm_server.py &     # a local model (D0), no key
python - <<'EOF'
from workflow import Agent, chain, route, evaluate_optimize
shorten = Agent("shortener", "Rewrite the text in at most 20 words. Return only the text.")
title = Agent("titler", "Write a 6-word title for the text. Return only the title.")
print(chain([shorten, title], "Cortical tracking of the speech envelope is reduced in noise, "
            "and the reduction correlates with speech intelligibility across listeners."))
EOF
```

Then change one thing at a time: add a gate between the two steps that rejects a summary
longer than 20 words, and wrap it in `evaluate_optimize` so the shortener gets the reason.

## Common mistakes

| Mistake | Better |
|---|---|
| Orchestrator-workers for a job whose steps are always the same | a chain: cheaper and testable |
| An evaluator loop with no round limit | always `max_rounds`, and report "not accepted" honestly |
| Same model and same prompt as generator and evaluator | code checks first; a different brief or model for the critic |
| Parallel calls without error handling | each item fails alone; keep the error in the results |
| A human gate on everything | gates before irreversible or judgement steps only |

## Exercises

1. For each pattern, name one task in your own research where it fits, and one where it
   would be the wrong choice.
2. Handoff and orchestrator-workers both involve one agent passing work to another. State
   the difference in one sentence.
3. Draw the architecture of a deep research product (A2) using only the seven patterns.

## Read more

- Anthropic, *Building effective agents* (patterns 1 to 5 and the workflow/agent line).
- OpenAI Agents SDK docs, *Handoffs* and *Agents as tools*.
- Microsoft Agent Framework docs, *Orchestrations* (sequential, concurrent, handoff, group
  chat, Magentic).
- Google ADK docs, *Workflow agents* (Sequential, Parallel, Loop).

**Next:** [A5.3 No-code workflows: Zapier, Make, n8n](03-no-code-workflows.md)
