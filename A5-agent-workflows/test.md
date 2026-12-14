# Course A5 test · Agent workflows

Twelve questions. Answer them without looking, then check the key at the end.

1. Every connection between two agents carries three things. Name them.
2. What is the difference between a workflow and an agent, in the sense used in this course?
   Give one task suited to each.
3. Five steps are each correct 95% of the time, with independent errors. About how often is
   the whole chain correct, and what does that imply for design?
4. Orchestrator-workers and parallel both run several workers at once. What is the
   difference?
5. Handoff and agent-as-tool both involve one agent passing work to another. What is the
   difference, and which one would you use when the caller must combine the result with
   other results?
6. Why must every evaluator-optimizer loop have a maximum number of rounds, and what should
   the workflow report when the limit is reached?
7. In the worked example, the writer is given `7_facts.json` and nothing else. Why?
8. In the first run of the worked example, the router labelled two fMRI papers and a paper
   on bird habitats as empirical EEG studies.
   Name two changes that fixed this, and why each works.
9. The checker in the worked example is code, not a model. What exactly does it check, and
   why is code better than a second model for this check?
10. Your department forbids sending participant data to new cloud vendors. Which no-code
    platform would you choose, and how would you run the model?
11. When would you use A2A rather than MCP to connect to another team's agent?
12. A webhook-triggered workflow that emails participants is retried after a timeout and
    runs twice. What property should the workflow have, and how do you give it that
    property?

---

## Answer key

1. The **brief** (what the receiving agent is asked to do: its system prompt and message),
   the **payload** (the data handed over) and the **return format** (the fixed shape of
   what comes back).
2. In a workflow your code or canvas decides the order of steps and models fill them in;
   in an agent the model decides the next step at run time. A weekly paper-screening job is
   a workflow; "find out why this dataset's sampling rate differs from its documentation"
   suits an agent.
3. 0.95⁵ ≈ 0.77, so about three runs in four. Errors multiply down a chain, so put checks
   between steps (code where possible) rather than only at the end.
4. In parallel, the items or subtasks are known in advance (one per paper). In
   orchestrator-workers, a planner agent decides at run time what the subtasks are.
5. In a handoff, control moves: the specialist takes over the conversation and answers. As
   a tool, the called agent returns a result to the caller, which keeps control and carries
   on. To combine results, use agent-as-tool (or orchestrator-workers).
6. Because the evaluator may never be satisfied, which would loop forever and spend tokens
   or money. At the limit the workflow should return the last draft and say plainly that it
   was not accepted, with the open problems, rather than pretending it passed.
7. Each agent gets only what its step needs. Without the abstracts and the rejected
   extractions, the writer cannot slip in numbers that were never checked; with less
   context, it also invents less.
8. A code rule that drops any paper whose title and abstract never mention EEG or MEG
   (free, and impossible to argue with); and replacing the one-word label with three narrow
   yes/no questions (EEG or MEG recorded? own participants? speech or sound stimuli?) whose
   answers are turned into a label by code. Small models answer narrow factual questions
   more reliably than they apply a multi-part definition. Tightening the planner's brief
   (every query must contain "EEG" and "speech") also removed most off-topic papers before
   they reached the router.
9. That the quoted evidence occurs word for word in the abstract, and that it contains the
   extracted number (as digits or as words). Code cannot be persuaded, costs nothing, and
   gives the same answer every time; a second model can share the first model's mistakes.
10. Self-hosted n8n (Community Edition) on a lab or university server, with a local model
    (for example through Ollama or the D0 server), so nothing leaves your own hardware; or
    Copilot Studio if the department already has Microsoft 365 and that is an approved
    vendor.
11. When the other side is an autonomous agent that plans its own steps, may take a long
    time, may need more information from you (`input-required`), and is owned by another
    team or vendor. MCP suits deterministic tools and data that do exactly what they are
    asked and return.
12. It should be **idempotent**: running it twice has the same effect as running it once.
    Give each request a unique task ID and have the workflow record which IDs it has
    completed, skipping any it has already done; put the irreversible step (the email)
    behind that check.
