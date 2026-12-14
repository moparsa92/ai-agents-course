# Test · Course A3 Coding agents

Answer without looking first. The key is at the bottom.

1. Name the four steps of a coding agent's loop and the tool that each one uses.
2. Why are tests called "the agent's eyes"?
3. In SWE-bench, what are FAIL_TO_PASS and PASS_TO_PASS tests, and why are both needed?
4. Copilot's Assisted setting stopped before `pip install pytest`. What was it worried about, and why did it ask instead of refusing?
5. Explain the practice bug: why did an 8 Hz low-pass filter reduce a 4 Hz modulation from 0.8 to 0.40?
6. Copilot and the course give two different fixes. Both pass the test. Which would you merge, and why?
7. What is the difference between Copilot's *mode* (Interactive, Plan, Autopilot) and its *tool permissions* (Always ask, Assisted, Allow all)?
8. Copilot refused to create a branch even after I answered "Yes, create the branch". Why is that the right behaviour, and how do you give real approval?
9. In the sandbox demo, what could a command do under the workspace profile, and what could it not do? What enforces this?
10. You need an agent to fix code that loads participant EEG data from `/data/raw`. Where should it run, in which mode, and what one rule would you put in `AGENTS.md`?

---

## Answer key

1. Search and read (grep, find files, view), plan (no tool, or a plan file), edit (a text-replacement edit tool), run (a shell tool that runs tests or scripts). The model chooses the next tool each turn and repeats until the check passes.
2. A language model cannot tell whether code works by reading it. Running the tests produces a pass or a fail that it can read in the next turn, so the test is the only way it "sees" the effect of an edit.
3. FAIL_TO_PASS tests failed before the real fix and pass after it, so they show the issue is fixed. PASS_TO_PASS tests passed before and must still pass, so they show nothing else broke. A patch counts only if both sets pass.
4. Installing a package runs code written by someone else, and the check cannot know which packages you trust. Asking keeps the decision with a human; in a throw-away cloud sandbox allowing it is reasonable, on your own laptop you should read the command first.
5. The code passed `cutoff_hz / fs` to `butter`, which expects a fraction of Nyquist (fs/2), so the real cutoff was 4 Hz. A Butterworth filter passes a signal at its cutoff at 1/√2 of its amplitude, and `sosfiltfilt` filters twice, giving 1/2: 0.8 × 0.5 = 0.40.
6. `butter(order, cutoff_hz, ..., fs=fs)`. It lets SciPy convert the units, the code reads in hertz, and it removes the hand-made conversion that caused the bug. Copilot's `cutoff_hz / (fs / 2)` is correct but easier to get wrong again.
7. Mode decides how often it stops to talk with you (step by step, plan first, or straight through). Permissions decide which actions it may take without your approval. They are independent dials.
8. A "yes" typed into a conversation can come from anywhere, including text an agent read on a web page, so the checker does not accept it as authorization. If an agent could talk itself into permission, it could be talked into anything. Give approval through the tool's own control, for example by switching tool permissions to Always ask and pressing Allow.
9. It could write inside the project folder. It could not write to the home folder and could not reach the network. The operating system enforces it (Landlock and seccomp on Linux, Seatbelt on macOS), not the model.
10. Locally or on a lab machine, never a cloud sandbox, because the data must not leave. Start in plan (read-only) mode, then allow edits only inside the code folder with the network off. Rule: "Never write to, move or delete anything in /data/raw; work on copies in /data/derived."
