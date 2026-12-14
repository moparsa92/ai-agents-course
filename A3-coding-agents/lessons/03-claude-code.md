# Lesson A3.3 · Claude Code

*Screens from a personal Claude Pro account in Chrome on Windows. My name, private
projects and the usage reset time are hidden.*

## In plain words

Claude Code is Anthropic's coding agent. It started as a program you run in a terminal and
now also lives in a desktop app, in editor extensions and on the web at claude.ai/code. It
is the same agent everywhere: the Claude model, the tools from Lesson A3.1 (Read, Grep,
Glob, Edit, Write, Bash, web search and fetch), the project file `CLAUDE.md`, and the
permission modes. What changes is where the code lives and where the commands run.

This course was itself built with Claude Code on the web, so every lesson you are reading
is an example of its output, reviewed by a person.

**What you will learn:** the controls on the web version (repository, where it runs,
model, effort); what each permission mode allows; how `CLAUDE.md` steers it; and how to
run the practice task yourself.

## Step 1 · The screen

![Claude Code home](../images/a3_claude_01_home.png)

1. **New, Search, Projects, Artifacts, Plugins.** *Projects* keep long-running work and
   their files together; *Plugins* add skills, tools and commands.
2. **The usage banner.** Claude plans have a weekly limit, and an agent uses it much faster
   than chat because every turn resends the whole session (Lesson A3.1). The banner
   warned me that I was close, so I did the practice run on GitHub Copilot instead (Lesson
   A3.2) and only toured the controls here. Watch this banner before you start a long
   task.
3. **The task box.** Describe the task as you would to a colleague. The **+** attaches
   files and images.
4. **Choose repository.**
5. **Choose environment**: where the agent runs.
6. **Model and effort.**

## Step 2 · Choosing what it works on

![Start from scratch or a repository](../images/a3_claude_02_start_from.png)

1. **Start from scratch** gives the agent an empty workspace (good for a new script or a
   one-off analysis). **Repositories** lists the GitHub repositories you connected.
   **Environments** are saved setups: which network hosts the sandbox may reach, which
   tools a setup script installs, which secrets it gets.

## Step 3 · Where it runs

![Runs on](../images/a3_claude_05_runs_on.png)

1. Three places:
   * **Cloud**: Anthropic's sandbox, a fresh container with a copy of the repository.
   * **Local**: opens the desktop app, which runs the agent on your own computer and
     your own files.
   * **Other machines**: a machine you have connected, such as a lab workstation.

For analysis of real participant data, **Local** or a lab machine is usually the right
answer, because the data never leaves the building. For code that has no data in it, the
cloud is safer: whatever the agent does, it does to a copy.

## Step 4 · Model and effort

![Model menu](../images/a3_claude_03_models.png)

1. **The model.** Opus is the strongest everyday model, Sonnet is faster and cheaper,
   Haiku is the smallest and fastest. A model marked "Requires usage credits" is billed
   separately from the plan.
2. **Effort**: how much the model thinks before it acts.
3. **Fast mode** runs the same model faster, at a higher price.

![Effort](../images/a3_claude_04_effort.png)

1. **Low, Medium (recommended), High, Extra, Max.** The menu itself explains the trade:
   "Higher effort means more thorough responses, but takes longer and uses your limits
   faster". Max is marked "3.5× or more usage". For a one-line bug, Low or Medium is
   enough; for porting a pipeline, High.
2. **Ultracode**, for big coding tasks: "Claude plans and runs the workflow", splitting
   the work across several agents.

## Permission modes

Claude Code asks before it does anything risky, and the permission mode decides what
"risky" means. These are the modes in Anthropic's documentation:

| Mode | Runs without asking | Use it for |
|---|---|---|
| `default` (Manual) | reading files | your first sessions; anything near real data |
| `acceptEdits` | reading, and editing files inside the project (plus `mkdir`, `mv`, `cp` and similar) | routine work once you trust the task |
| `plan` | reading only; it proposes and waits | "look at this pipeline and tell me what you would change" |
| `auto` | everything, but a separate classifier model checks each action first | long tasks you don't want to babysit |
| `dontAsk` | only tools you pre-approved; everything else is refused | scripts and scheduled jobs |
| `bypassPermissions` | almost everything | isolated containers and virtual machines only |

Two details matter for scientists. First, **deny rules win in every mode**: a rule such as
"never edit `data/raw/`" in the settings file holds even in bypass mode. Second, auto
mode's classifier blocks by default things like downloading and running code
(`curl | bash`), force-pushing, production deploys and sending sensitive data to outside
addresses, and it falls back to asking you after 3 blocks in a row.

In the terminal, `Shift+Tab` cycles through the modes, and `claude --permission-mode plan`
starts in one. On the web the mode is a menu under the task box.

## CLAUDE.md

Put a `CLAUDE.md` file at the top of the repository, and Claude Code reads it at the start
of every session. For the practice repository it could be:

```markdown
# speechenv

- Python package in src/speechenv; tests in tests/.
- Run tests with: pip install -e . pytest && python -m pytest -q
- Frequencies are in Hz and times in seconds everywhere.
- Never change a test to make it pass. If a test looks wrong, say so and stop.
- Use scipy.signal with the fs= argument instead of normalising by hand.
```

The fourth line closes the cheat from Lesson A3.1. The last line would have pushed Claude
straight to the more readable fix discussed in Lesson A3.2.

## Hands-on

On your own computer, with Claude Code installed and a Claude plan:

```bash
git clone <your copy of the practice repository>
cd eeg-agent-practice
claude --permission-mode plan
```

Then type the same task as in Lesson A3.2:

> pytest fails in test_keeps_syllable_rate_modulation. Find the cause and fix it. Do not
> change the test. Run the tests before and after your fix and show me the output.

In plan mode it will read the code and describe the fix without touching anything. Read
the plan, then press `Shift+Tab` to switch to `acceptEdits` and let it go ahead. Check
three things at the end: the before and after test output, the diff (`git diff`), and
that nothing under `tests/` changed.

## Common mistakes

* **Starting a long task near the usage limit.** The session stops halfway, and the next
  one starts without the context. Check the banner first.
* **Max effort for small tasks.** It costs several times more and is rarely better on a
  one-line fix.
* **Bypass mode on your laptop.** It belongs in a container.
* **A CLAUDE.md of 300 lines.** It is read every turn. Keep the rules that change
  behaviour; move the rest to a README.

## Exercises

1. Write a `CLAUDE.md` for one of your own repositories with at most ten lines. Which
   line would stop the most likely mistake?
2. Run the practice task twice, once in `plan` mode and once in `acceptEdits`. Which one
   did you trust more, and why?
3. Add a deny rule that blocks edits to `tests/` and give Claude the practice task. What
   does it do when the obvious cheat is blocked?

## Read more

* Claude Code documentation, *Permission modes* and *Memory (CLAUDE.md)*.
* Course D5 of this course: the Claude Agent SDK, which is Claude Code as a Python
  library that you can build your own agents on.

**Next:** [Lesson A3.4 · Codex, Gemini CLI and Grok Build](04-codex-gemini-grok-build.md)
