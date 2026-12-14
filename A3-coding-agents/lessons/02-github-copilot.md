# Lesson A3.2 · GitHub Copilot fixes a real bug

*The screens below come from a personal GitHub account in Chrome on Windows. My photo and
user name are hidden.*

## In plain words

GitHub Copilot started as autocomplete in the code editor. It is now a full coding agent
that can run in GitHub's cloud: you open github.com/copilot, choose a repository, describe
a task, and Copilot copies the repository into a throw-away virtual machine, reads the
code, runs the tests, edits files and offers you a pull request. You can close the browser
while it works.

In this lesson Copilot gets the practice repository from Lesson A3.1, with one failing
test, and the task: *find the cause and fix it, do not change the test*. We watch every
step and then check its work.

**What you will learn:** every control on the Copilot agent screen (modes, tool
permissions, models, environments, attachments); how to read an agent session as it
happens; what a permission prompt looks like and how to decide; and how to review the diff
before you accept it.

## Step 1 · The screen

![Copilot home](../images/a3_copilot_01_home.png)

1. **Home, Automations, Spaces, Customize.** *Automations* runs agent tasks on a schedule
   or on an event (a new issue, for example). *Spaces* are folders of files and notes that
   you can attach to a session as background. *Customize* holds your personal instructions.
2. A new account sees "your Copilot license is on its way". The free licence took a few
   minutes to arrive; the agent started working before the banner disappeared.
3. **The prompt box**, with the mode menu, the model menu and the send button.
4. A two-step tour points at the two choices that matter most: **Chat or a repository**,
   and **where Copilot runs**.

## Step 2 · Where it runs

![Environment picker](../images/a3_copilot_02_environment.png)

1. **Cloud** runs the agent in GitHub's own virtual machine, built on GitHub Actions.
   **Remote** opens a submenu for running elsewhere (I didn't use it). **Actions**
   (greyed out here) says "Upgrade to use Actions", so it needs a paid plan. For a first test, Cloud is the safe choice: the agent works on a copy, and the
   worst it can do is make a bad branch.

## Step 3 · Mode and permissions

![Mode menu](../images/a3_copilot_03_mode.png)

1. Three **modes** decide how often Copilot stops to talk to you:
   * **Interactive**: step-by-step collaboration; it checks in often.
   * **Plan**: it writes a plan first and waits until you say go.
   * **Autopilot**: end-to-end, without interruptions.
2. **Tool permissions** is a separate setting: what it may *do* without asking.

![Tool permissions](../images/a3_copilot_04_permissions.png)

1. **Always ask**: every tool request needs your approval.
2. **Assisted** (the default): a second language model checks each request and approves the
   safe ones; you are asked about the rest.
3. **Allow all**: every tool, path and URL request runs without asking.

Mode and permissions are two different dials. Plan mode with Allow all would still plan
first, then run anything. Autopilot with Always ask would never chat with you but would
stop at every command. For scientific code that you will publish results from, start with
**Plan + Assisted**.

![Models](../images/a3_copilot_05_models.png)

1. On the free plan the only model is **Copilot Fusion**, which picks a model for you.
   Paid plans let you choose a specific model. When you report results from an agent,
   write down which model did the work; with "Fusion" you cannot, which is a real
   limitation for reproducible methods.

![Attach menu](../images/a3_copilot_06_attach.png)

1. **Files and folders** from a repository, or **Upload from computer** (a data sample, a
   figure, an error log).
2. **Repository** and **Space** add wider context.

## Step 4 · Giving it the task

![Repository picker](../images/a3_copilot_07_repo_picker.png)

1. **Chat** answers questions across all your repositories but cannot change code.
2. **Work in a repository** starts an agent session on one repository. I chose the private
   practice repository.

![The task](../images/a3_copilot_08_prompt.png)

1. The task, in full: *pytest fails in test_keeps_syllable_rate_modulation. Find the cause
   and fix it. Do not change the test. Run the tests before and after your fix and show me
   the output.* Every sentence has a job. The first names the evidence. "Do not change the
   test" closes the easiest cheat. "Before and after" makes it prove the fix instead of
   claiming it.
2. **Plan** mode.
3. The repository and branch: `eeg-agent-practice › main`.

![Session started](../images/a3_copilot_09_session_started.png)

1. A cloud session starts and the virtual machine connects.
2. The session is listed under the repository in the sidebar, so you can leave and come
   back.
3. **Continue in...** offers to carry on the same session in another tool, for example
   if you want to take over on your own machine.

## Step 5 · Watching the loop

![Permission prompt](../images/a3_copilot_10_permission_prompt.png)

1. Its first message is a plan: find the failing test and the code behind it, then run the
   test before changing anything.
2. **Check repository state and 7 other tool calls**: the loop is folded. Open it (below).
3. After reading the code it already has a hypothesis: *"the cutoff normalization may be
   halving the requested cutoff"*. That is the bug.
4. It wants to run `python -m pip install pytest`, and the **Assisted** check stopped it:
   *"Installing pytest admits external executable content without specific
   authorization."*
5. **Allow** or **Deny**. Installing pytest from the Python package index in a throw-away
   sandbox is harmless, so I allowed it. Notice what the check got right: installing any
   package runs someone else's code, and the check cannot know which packages you trust.
   On your own laptop this is exactly the moment to read the command before you click.

![Tool calls](../images/a3_copilot_11_tool_calls.png)

1. The tool calls, in order: check the repository state, **search** for the test name,
   **find files**, **view** `envelope.py`, **view** the test, **view** `pyproject.toml`.
   This is the search-and-read part of the loop from Lesson A3.1, and it took a few
   seconds.
2. **Run failing test before the fix**, then **Run baseline through Python's pytest
   module**. It runs the test *before* changing anything, which is what a careful human
   does: first reproduce the bug.

## Step 6 · The result

![Task complete](../images/a3_copilot_12_task_complete.png)

1. **Task complete**, with a one-line summary: it fixed `lowpass` to normalise the cutoff
   against the Nyquist frequency, and changed no test files.
2. **The evidence.** Before: `FAILED ... assert 0.4003910819443027 > 0.75`. After: the
   focused test passes, and the full suite reports `5 passed`. Copilot also ran
   `git diff --check`, which looks for whitespace errors.
3. The **plan file** it kept for itself, `.copilot/session-state/...`: the diagnosis
   ("The low-pass filter passes `cutoff_hz / fs` to SciPy, whose normalized cutoff is
   relative to Nyquist. This makes the actual cutoff half the requested value and
   attenuates the 4 Hz modulation"), a to-do list and notes. This is the agent's working
   memory, written to a file so it survives a long session (Lesson C3.3).
4. **Changes +1 −1**, **Plan** and **Create pull request**.
5. The mode now shows **Autopilot**: once the plan was approved, the rest ran without
   stopping to chat.

![The diff](../images/a3_copilot_13_diff.png)

1. The old line: `butter(order, cutoff_hz / fs, ...)`.
2. The new line: `butter(order, cutoff_hz / (fs / 2), ...)`.
3. One file changed, one line.

### Checking the fix yourself

The diagnosis is right, and you should be able to explain why. `scipy.signal.butter`
expects the cutoff as a fraction of the **Nyquist frequency** (half the sampling rate)
unless you pass `fs=`. The old code divided by the full sampling rate, so an 8 Hz request
became a 4 Hz filter. The test signal is modulated at 4 Hz, which then sat exactly at the
cutoff. A Butterworth filter passes a signal at its cutoff at 1/√2 of its amplitude, and
`sosfiltfilt` applies the filter twice (forward and backward), so the amplitude is halved:
0.8 × 0.5 = 0.40. That is the 0.4004 in the failing test. With the fix, the modulation
depth comes back as 0.798.

There is a second correct fix, and it is the one I would merge:

```python
sos = butter(order, cutoff_hz, btype="low", output="sos", fs=fs)
```

Passing `fs=fs` lets SciPy do the conversion, and the code now reads in hertz, the unit a
scientist thinks in. Copilot's fix is correct but keeps the hand-made conversion that
caused the bug. This is the kind of judgement an agent does not make for you: both
versions pass the test, only one is easier for the next student to read. Reply in the
session with *"use the fs= argument of butter instead"*, and the loop runs again.

The bug itself is worth remembering. The same mistake (normalising by `fs` instead of
`fs/2`) shows up in real EEG pipelines, where it quietly halves every filter cutoff. The
data still look plausible, which is why only a test with a known answer catches it.

## Step 7 · The pull request

![Branch question](../images/a3_copilot_14_branch_question.png)

1. I pressed **Create pull request**. Copilot verified that its working copy was on the
   latest `main` before branching.
2. Its earlier attempt to switch branches had been denied by the safety check, so it
   asked in plain words before retrying: *may I create `fix/lowpass-cutoff-normalization`
   and continue the draft PR?*
3. Yes, No, or a typed answer.

![Branch denied](../images/a3_copilot_15_branch_denied.png)

1. I answered **Yes, create the branch and continue**.
2. The safety check refused anyway: *"Assisted approval reason: Earlier denial stands; no
   later human request authorizes branch creation."* My answer to the agent's question
   did not count as permission, because it came through the conversation, which the
   checker treats with suspicion: text in a conversation can be written by anyone,
   including a web page the agent read. Only a real approval control counts.
3. A second, built-in agent (**Autopilot Completion Review**) then checked the session
   before it ended. Agents checking agents is now normal in these products.

So the pull request was not created, and the fix stayed in the session. To finish the job,
change **Tool permissions** to **Always ask** (Step 3), so that every action comes to you
as an Allow/Deny prompt, and press **Create pull request** again. Or copy the one-line
change yourself.

This looks like a failure, and as a user it is annoying. As a design it is right. An
agent that could talk itself into permission ("the user said yes earlier") is exactly the
agent you should not trust with your repository. The two lessons for you: when a check
blocks an action, approve it through the tool's own control, not by typing "yes" in the
chat; and expect the safest setting to cost you a few clicks.

## Common mistakes

* **Clicking Allow without reading the command.** In a cloud sandbox the risk is small; on
  your laptop it is not. Read every command that a safety check stopped.
* **Trusting the summary.** "Task complete" is a claim. The before and after test output,
  and the diff, are the evidence. All three were on screen here; when one is missing, ask
  for it.
* **Merging the first correct fix.** Two fixes passed the same test. Choose the one a
  person can read.
* **Using "Fusion" for a methods section.** If you cannot say which model wrote the code,
  say which tool and plan you used, and keep the session log.
* **Giving it private data.** A cloud agent copies the repository to GitHub's machines.
  Keep participant data out of the repository (Lesson A7.8).

## Exercises

1. Fork or copy the practice repository and give Copilot the same task in **Interactive**
   mode. Count how many times it stops to ask you something.
2. Give it task 2 from `TASKS.md` (a ridge TRF fit with a test that recovers a known
   kernel). Check whether its test would fail if the fit were wrong: change one line of
   the fit on purpose and run the test.
3. Ask Copilot to explain `lag_matrix` (task 3). Compare its answer with what the tests in
   `tests/test_lags.py` actually check.

## Read more

* GitHub Docs, *Overview of Copilot cloud agent*: the environment, the 59-minute session
  limit, one repository and one branch per task.
* GitHub changelog: the cloud agent reads `AGENTS.md` as well as
  `.github/copilot-instructions.md`.
* SciPy documentation for `scipy.signal.butter`: the `Wn` and `fs` arguments.

**Next:** [Lesson A3.3 · Claude Code](03-claude-code.md)
