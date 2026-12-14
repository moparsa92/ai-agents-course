# Lesson A3.4 · Codex, Gemini CLI and Grok Build, and what a sandbox really blocks

## In plain words

Lessons A3.2 and A3.3 showed two coding agents from the inside of a browser. This lesson
covers the other three you will meet in job descriptions and lab Slack channels: OpenAI's
**Codex**, Google's **Gemini CLI**, and **Grok Build**, the editor that was called Cursor
until SpaceX bought it. Two of them are open source, which lets us do something the
closed tools don't allow: look at their tool lists and run their sandbox ourselves.

**What you will learn:** how each of the three is installed and controlled; their approval
and sandbox settings, side by side; and, with a real run, exactly what a coding-agent
sandbox lets a command do and what it blocks.

## Codex

Codex comes in three forms: a terminal program (`codex`), editor extensions and a desktop
app, and **Codex cloud** inside ChatGPT. The terminal program is open source under the
Apache 2.0 licence and installs with npm:

```bash
npm install -g @openai/codex
codex            # interactive; sign in with your ChatGPT account the first time
codex exec "..." # one task, no questions, then exit (for scripts)
```

When I opened Codex cloud from a free ChatGPT account, the page loaded and then sent me
back to an ordinary chat, so the cloud version appears to need a paid plan. The terminal
program can be used with a ChatGPT sign-in or an API key.

Codex separates two settings that the other tools blend together:

| Setting | Values | Default |
|---|---|---|
| **Sandbox** (`--sandbox`): what a command *can* do | `read-only`; `workspace-write` (edit the project and temp folders; `.git` stays read-only); `danger-full-access` (no sandbox) | `workspace-write`, with the network off |
| **Approval** (`--ask-for-approval`): when it *asks* | `on-request` (asks only to go beyond the sandbox, for example to use the network); `never`; `granular` (choose categories) | `on-request` in the Auto preset |

The flag `--dangerously-bypass-approvals-and-sandbox` turns both off. Its own help text
calls it "EXTREMELY DANGEROUS" and meant only for machines that are sandboxed from
outside.

Codex reads `AGENTS.md` from the repository, the most widely shared rules-file name.

## Gemini CLI

Gemini CLI is Google's terminal agent, open source under Apache 2.0:

```bash
npm install -g @google/gemini-cli
gemini                 # sign in with a personal Google account the first time
gemini -p "..."        # one task, non-interactive
```

Its selling point is the free tier. Google's launch post offered personal accounts 60
model requests a minute and 1,000 a day at no charge, with a context window of a million
tokens. Check the current numbers before you plan a class around them; free tiers change.

Its approval modes are listed by `gemini --help`:

| Mode | What it does |
|---|---|
| `default` | asks before each action |
| `auto_edit` | approves file edits, asks for the rest |
| `yolo` (or `-y`) | approves everything |
| `plan` | read-only |

`--sandbox` runs its commands inside a container. It reads `GEMINI.md` from the project.

Because the code is open, you can see its tools. Searching the installed package for tool
names finds the same short list as every other coding agent: `read_file`,
`read_many_files`, `glob`, `search_file_content` / `grep_search`, `list_directory`,
`replace`, `write_file`, `run_shell_command`, `google_web_search`, `web_fetch`,
`write_todos` and `save_memory`. Compare it with the table in Lesson A3.1: the names
differ, the jobs are the same.

## Grok Build (formerly Cursor)

Cursor was the best-known AI code editor: a copy of VS Code with an agent built in.
SpaceX bought it, and it is now the **Grok Build** desktop app, with the old Grok Build
terminal program as its companion. Its documentation moved from cursor.com to
docs.grok.com while this course was being written. Reports at the time of the rename said
the editor, existing sessions and model choice stayed largely the same, and that OpenAI's
models were being withdrawn from it after the sale.

What carries over from Cursor, and what you should know:

* **Rules** live in `.cursor/rules/*.mdc` files in the project, with four ways to apply
  each one: *Always Apply*, *Apply Intelligently* (the agent decides from the rule's
  description), *Apply to Specific Files* (a glob pattern such as `**/*.py`) and *Apply
  Manually* (only when you @-mention it). It also reads `AGENTS.md`, including nested ones
  in subfolders, where the more specific file wins.
* **User Rules** apply to all your projects; **Team Rules** are set by an admin.
* The agent can use models from several companies, so the same editor can run very
  different models. Write down which one you used.

The lesson for a scientist: tools get bought, renamed and repriced. A project that keeps
its instructions in `AGENTS.md` and its checks in tests survives a change of tool with no
work at all.

## Hands-on: what a sandbox really blocks

Agents run commands that the model wrote. The sandbox is what stands between a wrong
command and your files. Codex lets you run any command inside its sandbox without a model
and without signing in, which makes it a good teaching tool.

[`code/sandbox_demo.sh`](../code/sandbox_demo.sh) runs the same three actions under two
profiles: write a file in the current folder, write a file in your home folder, and reach
a web site.

```bash
npm install -g @openai/codex
sh code/sandbox_demo.sh
```

The output on a Linux machine ([`sandbox_demo_output.txt`](../code/sandbox_demo_output.txt)):

```
== default profile (read-only)
sh: 1: cannot create inside.txt: Read-only file system
sh: 2: cannot create ~/outside.txt: Read-only file system
net-blocked
== :workspace profile
wrote-inside
sh: 2: cannot create ~/outside.txt: Read-only file system
net-blocked
```

Read it line by line:

* Under the **read-only** profile nothing can be written, not even in the project.
* Under the **workspace** profile the command can write inside the project folder, and
  still cannot touch your home folder or reach the network.

This is enforced by the operating system (on Linux, kernel features such as Landlock and
seccomp; on macOS, Seatbelt), not by the model's good behaviour. A model that "decides"
to delete your home folder simply gets "Read-only file system". This is why
`workspace-write` with the network off is a sensible default for analysis code: the agent
can fix your script and run your tests, and your raw data folder outside the project, your
SSH keys and the internet are out of reach.

## The five tools side by side

| | Claude Code | Codex | GitHub Copilot | Gemini CLI | Grok Build |
|---|---|---|---|---|---|
| Open source | no | yes (CLI) | no | yes | no |
| Rules file | `CLAUDE.md` | `AGENTS.md` | `.github/copilot-instructions.md`, `AGENTS.md` | `GEMINI.md` | `.cursor/rules`, `AGENTS.md` |
| Read-only mode | `plan` | `read-only` sandbox | Plan mode | `plan` | ask mode |
| Edits without asking | `acceptEdits` | `workspace-write` + `on-request` | Assisted | `auto_edit` | agent settings |
| Everything without asking | `bypassPermissions` | `--dangerously-bypass-approvals-and-sandbox` | Allow all | `yolo` | auto-run |
| Cloud version | yes (web) | yes (paid plan) | yes (cloud agent) | no | background agents |

The last column's names are from the Cursor era and may have changed with the rename; the
ideas have not.

## Common mistakes

* **Turning the sandbox off because a command failed.** Find out why it failed. Usually it
  needs the network for one `pip install`; allow that one command instead.
* **Assuming a free tier lasts.** Plan teaching on the free tier, but have a second tool
  ready.
* **Keeping instructions only in one tool's format.** Write `AGENTS.md`, and add a
  one-line `CLAUDE.md` or `GEMINI.md` that points to it if needed.

## Exercises

1. Run `sandbox_demo.sh`. Then add a fourth line that tries to read a file in your home
   folder. Is reading blocked? What does that tell you about putting secrets in your home
   folder?
2. Install Gemini CLI, sign in with a personal Google account, and give it the practice
   task from Lesson A3.2 in `plan` mode. Compare its plan with Copilot's.
3. Write one `AGENTS.md` for the practice repository that all five tools would read.

## Read more

* OpenAI Codex documentation, *Agent approvals and security* (sandbox modes and approval
  policies).
* Google, *Gemini CLI: your open-source AI agent*.
* Grok Build documentation, *Rules*.

**Next:** [Course A4 · Browser and computer agents](../../A4-browser-and-computer-agents/README.md)
