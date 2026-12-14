# Course A3 · Coding agents

A coding agent reads your repository, edits files, runs the tests and hands you a diff.
For a lab, this is the most useful kind of agent: most of our code is analysis code, and an
agent can read a whole pipeline, write a test with a simulated signal and fix a bug in
minutes. It can also produce a plausible bug. This course teaches you to get the first
and catch the second.

![Inside a coding agent](figures/coding-agent-loop.png)

| Lesson | What you learn | Tools |
|---|---|---|
| [A3.1 How coding agents work](lessons/01-how-coding-agents-work.md) | the loop, the six tools, why tests are the agent's eyes, SWE-bench, rules files, permission modes, where agents run | all |
| [A3.2 GitHub Copilot fixes a real bug](lessons/02-github-copilot.md) | a full cloud-agent run on a real bug, every control explained, reviewing the diff, a safety check that refused a branch | GitHub Copilot |
| [A3.3 Claude Code](lessons/03-claude-code.md) | where it runs, model and effort, the six permission modes, CLAUDE.md | Claude Code |
| [A3.4 Codex, Gemini CLI and Grok Build](lessons/04-codex-gemini-grok-build.md) | approval and sandbox settings side by side, and a real run of a sandbox to see what it blocks | Codex, Gemini CLI, Grok Build (formerly Cursor) |
| [Test](test.md) | ten questions with an answer key | |

**The practice repository.** [`code/eeg-agent-practice`](code/eeg-agent-practice/) is a
small speech-envelope package for TRF analysis with one failing test. Every lesson uses
it. The bug is a real one that turns up in EEG pipelines: a filter cutoff silently halved.

```bash
cd code/eeg-agent-practice
pip install -e . pytest
python -m pytest -q        # 1 failed, 4 passed
```

**Before:** [Course A2 · Research agents](../A2-research-agents/README.md).
**Inside the machine:** Course C2 builds this loop from scratch, and Course C7 builds a
coding agent with a sandbox.
