# Course A8 · Business agents at work

The agents most employees meet first come inside software the company already uses:
Microsoft 365 Copilot over mail and documents, Salesforce Agentforce over customer data,
Glean over everything a company has indexed. This course explains how they are built (the
same five parts in each), how they decide what to do, how they are priced, what companies
expect you to know about them, and the one risk every rollout meets: agents that find what
was shared too widely.

![Inside a business agent](figures/business-agent-parts.png)

| Lesson | What you learn |
|---|---|
| [A8 Business agents](lessons/01-business-agents.md) | Microsoft 365 Copilot (Researcher, Analyst, agent builder, Copilot Studio), Salesforce Agentforce (router, subagents, instructions, actions, filters, Agent Script, Trust Layer, pricing), Glean (permission-aware index, agents, MCP), other products, and a hands-on permission index |
| [Test](test.md) | eight questions with an answer key |

```bash
cd code
python permission_index.py      # scikit-learn only
```

**Next:** [Track B · How agents work inside](../B1-neural-networks/README.md)
