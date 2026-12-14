# Course A4 · Browser and computer agents

Agents that use web pages and desktops the way you do: look, click, type, scroll. They
reach the data portals and forms that have no programming interface, and they are the
riskiest agents in this course, because they act inside a browser that is signed in as you
on pages written by strangers.

![How a browser agent sees and acts](figures/browser-agent-loop.png)

| Lesson | What you learn |
|---|---|
| [A4.1 Browser and computer agents](lessons/01-browser-agents.md) | the look, decide, act loop; screenshots versus the accessibility tree; OSWorld; a real OpenNeuro task, including the agreement an agent must not accept; a prompt-injection demo you can run; the main products; rules for safe use |
| [Test](test.md) | eight questions with an answer key |

```bash
python code/what_the_agent_reads.py code/injection_demo.html
```

**Before:** [Course A3 · Coding agents](../A3-coding-agents/README.md).
**Inside the machine:** Course C7 builds a computer-use agent; Course C9 covers agent
security.
