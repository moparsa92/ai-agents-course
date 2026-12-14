# Lesson A3.1 · How coding agents work, and which one to use

## In plain words

A coding agent is the agent loop from Course C2 pointed at a code repository. You give it
a task in words ("the test fails, fix it"). It searches the code, reads files, decides what
to change, edits the files, runs the tests, reads the output, and goes round again until
the tests pass or it gives up. At the end it hands you a **diff**: the exact lines it
changed.

For a scientist this is the most useful kind of agent there is. Most of the code in a lab
is analysis code: preprocessing scripts, statistics, figure code, a toolbox port from
MATLAB to Python. A coding agent can read a 2,000-line pipeline in seconds, find where a
filter is set up, write a test with a simulated signal, and fix a bug while you watch.
It can also introduce a bug that produces a plausible-looking figure. This course teaches
you to get the first and catch the second.

**What you will learn:** what happens inside a coding agent on every turn; why tests are
what makes it work; the three places an agent can run (your laptop, a cloud sandbox, your
editor) and what each one can touch; permission modes and why they exist; the project
rules file (AGENTS.md, CLAUDE.md, GEMINI.md); and a map of the main tools so you can pick
one.

## The diagram

![Inside a coding agent](../figures/coding-agent-loop.png)

Read it from left to right.

1. **What goes into the context.** Every turn, the model receives your task, a system
   prompt written by the company that makes the tool, the project rules file if your
   repository has one, the list of tools it may call, and everything it has seen so far
   in this session: every file it opened, every command it ran and its output. This is
   why long sessions get slow and expensive, and why the agent "forgets" things once the
   context is full and older parts are summarised (Lesson C3.1).
2. **The loop.** Search and read, plan, edit, run. The model chooses the next tool call
   each turn. Nothing forces this order: a good agent reads before it edits and runs the
   tests after it edits, and a bad session skips one of those.
3. **Where it runs.** On your laptop it works on your real files and runs commands in
   your real shell. In a cloud sandbox it gets a fresh copy of the repository in a
   throw-away virtual machine and can only hand back a branch.
4. **Who says yes.** A *permission mode* decides which actions run on their own and which
   stop and wait for you.
5. **The diff** is the output. The agent's summary of what it did is a claim. The diff and
   the test output are the evidence.
6. **You review.** Read every changed line before you merge.

## How it works inside

### The tools are few and simple

Open any coding agent's tool list and you find the same handful:

| Tool | What it does | Typical name |
|---|---|---|
| search | find text in the repository (like `grep`) | `grep`, `search`, `Grep` |
| find files | list files that match a pattern | `glob`, `find_files` |
| view | read a file, or part of one | `view`, `read_file`, `Read` |
| edit | replace a piece of text in a file, or write a new file | `str_replace`, `edit_file`, `Edit`, `Write` |
| run | run a shell command and return its output | `bash`, `shell`, `run_command` |
| web | search the web or fetch a page | `web_search`, `web_fetch` |

Everything clever comes from the model choosing well among these, and from the harness
around it: how it shows the model a long file, how it recovers from a failed edit, when it
compacts the context. You will see these exact tools in the Copilot screenshots in
Lesson A3.2 ("Search test_keeps_syllable_rate_modulation", "View .../envelope.py", "Run
failing test before the fix").

### The edit is a text replacement

Coding agents rarely rewrite a whole file. The usual edit tool takes three things: a file
path, the exact old text, and the new text. The harness checks that the old text appears
exactly once, replaces it and saves the file. If the old text doesn't match (a wrong
space, an outdated copy in the model's memory), the edit fails and the model has to read
the file again. This design keeps edits small and makes the diff easy to review.

### Tests are the agent's eyes

A language model cannot tell whether code works by looking at it. It predicts text that
looks like working code. Running the tests turns "looks right" into a pass or a fail that
the model can read in the next turn. This is the most important idea in this course:

> **An agent can only be as reliable as the check it runs.**

The main benchmark for coding agents, **SWE-bench**, is built on this idea. Each task is a
real GitHub issue from one of 12 open-source Python projects. The agent gets the issue
text and the code but not the tests. Its patch counts as a fix only if two sets of the
project's own tests pass: the tests that the real fix made pass (FAIL_TO_PASS) and the
tests that passed before and must still pass (PASS_TO_PASS). When OpenAI and a team of
93 software developers checked the original tasks by hand, they found that 38.3% had
underspecified problem statements and 61.1% had unit tests that could reject a correct
fix. They kept 500 clean tasks as **SWE-bench Verified**. Two lessons for scientists
follow from that work: a vague task gets a vague fix, and a bad test can fail a good
answer or pass a bad one.

For a lab this means: before you give analysis code to an agent, write one small test with
a known answer. A simulated signal with a known frequency, a known latency or a known
correlation is ideal. The practice repository for this course does exactly this: an
amplitude-modulated tone at 4 Hz must keep its modulation depth after an 8 Hz low-pass
filter.

### The project rules file

Every coding agent looks for a plain markdown file in the repository and adds it to the
context of every session:

| Tool | File it reads |
|---|---|
| Claude Code | `CLAUDE.md` |
| Codex | `AGENTS.md` |
| Gemini CLI | `GEMINI.md` |
| GitHub Copilot | `.github/copilot-instructions.md`, and `AGENTS.md` |
| Grok Build (formerly Cursor) | rules in `.cursor/rules/*.mdc`, and `AGENTS.md` |

Write in it what a new lab member would need on day one: how to run the tests, which
Python environment to use, "never modify files in `data/raw/`", "we use MNE, not EEGLAB",
"sampling rates are in Hz, times in seconds". Keep it short; every line is paid for in
every turn.

### Permission modes

Because an agent runs commands, someone must decide what it may do without asking. Every
tool has the same three levels, under different names:

| Level | GitHub Copilot | Claude Code | Codex |
|---|---|---|---|
| Ask for everything risky | Always ask | `default` (Manual) | `untrusted` is retired; use `on-request` with a `read-only` sandbox |
| Ask only when a check flags it | Assisted (an LLM safety check) | `auto` (a classifier model reviews each action) | `on-request` with the `workspace-write` sandbox |
| Never ask | Allow all | `bypassPermissions` (for isolated containers only) | `never`, or `danger-full-access` |

Claude Code also has `plan` mode, where the agent may only read and propose, and
`acceptEdits`, where file edits inside the project run without asking but other commands
still ask. Copilot has a separate **mode** menu (Interactive, Plan, Autopilot) that
decides how often the agent stops to talk to you, which is a different question from what
it is allowed to do.

In Lesson A3.2 Copilot's Assisted check stopped before `pip install pytest` with the
warning "Installing pytest admits external executable content without specific
authorization". Installing a well-known package in a throw-away sandbox is harmless, but
the check cannot know that you trust pytest, so it asks. That pause is the system working.

### Where it runs

| Where | Tools | What it can touch | Good for |
|---|---|---|---|
| Your terminal | Claude Code, Codex CLI, Gemini CLI, Copilot CLI, Grok Build terminal | your files, your shell, your network, your credentials | real work on your own machine, data that must not leave it |
| Your editor | Grok Build (formerly Cursor), VS Code with Copilot, Claude Code and Codex extensions | the open project | small edits while you read the code |
| A cloud sandbox | Copilot cloud agent, Codex cloud, Claude Code on the web | a fresh copy of one GitHub repository | well-defined tasks you want done in the background, several in parallel |

GitHub documents its cloud agent's limits clearly: it works in an "ephemeral development
environment, powered by GitHub Actions", changes only the one repository you chose, works
on one branch at a time, produces one pull request per task, and each session stops after
at most 59 minutes. Cloud sandboxes are the safest place to let an agent run commands,
because the worst it can do is make a bad branch. They are the wrong place for private
patient data, because the repository is copied to someone else's computer.

## Which tool for which job

| Tool | Made by | Where it runs | Price to start | Best at |
|---|---|---|---|---|
| **Claude Code** | Anthropic | terminal, editor, desktop app, web | paid Claude plan or API key | long, careful work in a real repository; strong at reading large codebases |
| **Codex** | OpenAI | terminal (open source), editor, desktop app, cloud | ChatGPT plan; my free account was sent back to chat when I opened Codex cloud | parallel cloud tasks; a strict sandbox by default |
| **GitHub Copilot** | GitHub (Microsoft) | editor, terminal, GitHub.com cloud agent | free tier for chat; GitHub lists the cloud agent for paid plans | working inside GitHub: issues, pull requests, reviews |
| **Gemini CLI** | Google | terminal, open source (Apache 2.0) | free with a personal Google account | trying an agent for free; very long context |
| **Grok Build** (formerly Cursor) | SpaceX / xAI, after it bought Cursor | desktop editor and terminal | check the current plans: they changed with the sale | an editor built around agents; choose among several model makers |

Two notes before you pick. First, the brand matters less than the model underneath and
the check you give it: the same model behaves very differently with and without a test to
run. Second, these products change every few months. Cursor, the best-known AI editor, was
bought and renamed Grok Build while this course was being written, and its documentation
now lives on a new site. Learn the ideas in this lesson, and expect the buttons to move.

## Hands-on: the practice repository

Course A3 uses one small repository for every tool:
[`code/eeg-agent-practice`](../code/eeg-agent-practice/). It is a package that extracts
the speech envelope from audio for TRF analysis (Hilbert transform, low-pass filter,
resampling) and builds a lagged design matrix. One test fails on purpose.

```bash
cd code/eeg-agent-practice
pip install -e . pytest
pytest -q
```

You should see `1 failed, 4 passed`. The failing test reports a modulation depth of 0.40
where it expects more than 0.75. Before you hand it to an agent, try for ten minutes
yourself. The answer is in Lesson A3.2.

`TASKS.md` in the same folder has three tasks to give each agent: the bug, a new feature
(a ridge-regression TRF fit with a test that recovers a known kernel), and an explanation
for a new lab member.

## Common mistakes

* **No test, no check.** Asking an agent to "clean up the preprocessing" with no test means
  nobody, including the agent, knows whether the output changed.
* **Accepting the summary.** "All tests pass" in the agent's message is not the same as
  seeing the test output. Look for it.
* **Letting it edit the test.** An agent under pressure may "fix" a failing test by
  loosening the assertion. Say "do not change the test" in the task, and check the diff
  for changes under `tests/`.
* **One huge task.** "Port our EEGLAB pipeline to MNE" is ten tasks. Give them one at a
  time, each with its own check.
* **Bypass mode on your laptop.** "Never ask" belongs in a container or a cloud sandbox,
  never on the machine that holds your data and your SSH keys.
* **Secrets in the repository.** An agent reads everything it can see, including `.env`
  files. Keep keys out of the repository and out of the agent's working folder.

## Exercises

1. Run the practice tests yourself and find the bug before reading Lesson A3.2. Write
   down how long it took.
2. Write a three-line `AGENTS.md` for a repository you use, then compare it with the one a
   colleague would write.
3. For each row of the permission table, think of one action in your own work that
   should never run without your yes.
4. Read the SWE-bench Verified announcement and explain to a colleague why 61.1% of the
   original tests were flagged.

## Read more

* OpenAI, *Introducing SWE-bench Verified* (the task construction and the annotation
  study).
* GitHub Docs, *Overview of Copilot cloud agent* (environment, limits, what it can do).
* Claude Code docs, *Permission modes*; OpenAI Codex docs, *Agent approvals and security*.
* Course C2 of this course: you built this loop yourself, with a 4B model, and saw
  exactly where it fails.

**Next:** [Lesson A3.2 · GitHub Copilot fixes a real bug](02-github-copilot.md)
