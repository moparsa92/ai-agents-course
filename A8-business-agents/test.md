# Course A8 · Test

1. Name the five parts every business agent is built from.
2. Why do vendors describe the permission-aware index as the hardest part to build?
3. In Agentforce, what does the router use to choose a subagent, and what are subagents called in older documentation?
4. Why did Salesforce add Agent Script and deterministic filters, when instructions already describe what the agent should do?
5. A salary file shared with everyone appears in a Copilot answer to an intern. Is that a failure of Copilot? What is the fix?
6. Under Flex Credits, roughly what does one Agentforce action cost, and why does that matter for agent design?
7. How does Glean let an assistant such as Claude or ChatGPT search a company's index?
8. In `permission_index.py`, why must the permission filter run before the results reach the model?

---

## Answer key

1. Connectors; an index with permissions; the agent loop (route, retrieve, model, act, check); actions; guardrails and audit.
2. It must keep every source's permissions current for every user and every item, across hundreds of systems, and rank results well. If it is wrong, the agent leaks or misses information. The model part is comparatively easy to buy.
3. Only each subagent's name and classification description. They were called topics (and the router the topic selector).
4. Instructions are interpreted by the model, so outcomes vary. Anything that must always hold (authentication before account actions, fixed steps) belongs in deterministic logic.
5. No. Copilot respected the permission; the permission was wrong. Fix the file's sharing, and audit oversharing before rollout.
6. 20 credits at $500 per 100,000 credits is about $0.10 per action. Designs that call many actions per answer cost proportionally more, so the number of actions per task is a design constraint.
7. Through its MCP server: the assistant calls Glean's search tools, and Glean applies the user's permissions.
8. Whatever reaches the model can appear in its answer. Asking the model not to reveal something is not a control; filtering the retrieved items is.
