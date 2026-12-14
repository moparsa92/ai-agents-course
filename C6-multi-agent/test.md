# Course C6 · Multi-agent systems · Test

1. In code, what is a sub-agent?
2. Give two kinds of task that suit an orchestrator with workers, and one that does not.
3. Why should workers return a line or a small JSON object instead of prose?
4. What is the main advantage of context isolation?
5. What goes wrong when the orchestrator rewrites the workers' numbers, and how do you prevent it?
6. Why does every worker need its own budget?

---

## Answer key

1. A tool whose function starts another agent run with its own context, brief and tools.
2. Suits: independent, parallel subtasks (one dataset each); breadth searches. Does not suit: sequential tasks where each step needs the previous result.
3. The orchestrator's context stays small, and the results can be checked and merged by code.
4. Each worker sees only what it needs, so its context stays short and focused; errors and long tool outputs don't pile up in one context.
5. It can change values it has no evidence for. Tell it to copy results unchanged, or merge them in code.
6. One stuck worker could otherwise burn the whole run's steps and tokens.
