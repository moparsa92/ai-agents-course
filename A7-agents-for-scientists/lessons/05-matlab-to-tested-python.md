# A7.5 · From an old MATLAB script to tested Python

## In plain words

Every lab has them: MATLAB scripts written by a student who left years ago, run before
every paper, understood by nobody. Moving them to Python (MNE, NumPy, SciPy) makes them free
to run, easier to share, and testable. It is also a job that coding agents do well, *if*
you give them the one thing that turns a translation from "looks right" into "is right": a
test that compares the new code's output with the old code's output on the same data.

This lesson does the whole job on a real script and real data. It runs the original MATLAB
script (in GNU Octave, the free MATLAB-compatible program), writes the test before any
translation exists, lets an agent translate until the test passes, and then measures which
of the famous MATLAB-versus-Python differences actually change the result.

## The diagram

```
   legacy_trf_prep.m ──run in MATLAB or Octave──► matlab_out.mat   (the reference answer)
          │                                              │
          │ read by the agent                            │ read by the test
          ▼                                              ▼
   agent writes trf_prep.py ──► python_out.npz ──► test_equivalence.py ──► PASS / FAIL + numbers
          ▲                                                                   │
          └───────────────────────── the agent reads the failure ◄───────────┘
```

The test is written by a person and the agent may not change it. That is the rule that makes
the loop trustworthy: the agent can only win by producing the same numbers as the old script.

## The script

[`code/a7_5/legacy_trf_prep.m`](../code/a7_5/legacy_trf_prep.m) is a typical speech-tracking
preprocessing script, about 40 lines long, with no functions:

1. average reference;
2. band-pass 1 to 8 Hz with `butter(2, [1 8]/(fs/2))` and `filtfilt`;
3. downsample 512 Hz to 64 Hz with `resample`;
4. speech envelope: `abs(hilbert(audio))`, low-pass 8 Hz, resample to 64 Hz;
5. z-score everything;
6. cross-correlate the envelope with each channel at lags 0 to 400 ms, and take each
   channel's peak value and latency.

The input, [`eeg_segment.mat`](../code/a7_5/make_segment.py), is 60 seconds and 16 channels of
the recording from A7.2 (OpenNeuro ds004408, sub-001) and the matching audiobook audio at
8 kHz. Run the original:

```bash
cd code/a7_5
python make_segment.py                       # needs the A7.2 data
octave --no-gui legacy_trf_prep.m            # or run it in MATLAB
```

```text
channels 16, samples at 64 Hz 3840, best channel peak r = 0.091 at 359 ms
```

It took under a second. Octave is installed with `apt install octave octave-signal` on
Linux, or from octave.org on Windows and macOS.

## The test, written first

[`test_equivalence.py`](../code/a7_5/test_equivalence.py) runs `trf_prep.py`, loads its
`python_out.npz` and compares it with `matlab_out.mat`:

| Check | Tolerance | Why this tolerance |
|---|---|---|
| shape of the cross-correlation matrix | exact | a different number of lags means an indexing error |
| largest absolute difference in cross-correlation values | 0.01 | the values are about 0.1, so 0.01 is a tenth of the effect |
| peak latency per channel | identical | the latency is the result that goes into a paper |

Two checks, not one, on purpose. You will see below a translation error that passes the
first and fails the second.

Before letting any agent near it, test the test: a careful translation written by a person
([`reference_translation.py`](../code/a7_5/reference_translation.py)) passes it:

```text
xc: largest difference 0.0001 (allowed 0.01), correlation with MATLAB 1.00000
peak latency: 16 of 16 channels identical
PASS
```

A test that nothing can pass is as useless as one that everything passes.

## Which differences matter?

Every guide to moving from MATLAB to Python lists the same traps. Instead of trusting the
list, `which_differences_matter.py` puts each trap into the reference translation, one at a
time, and runs the test:

| Change from the correct translation | Largest xc difference | Latencies identical | Test |
|---|---|---|---|
| `std` dividing by N instead of N−1 | 0.0001 | 16 of 16 | PASS |
| SciPy's default `filtfilt` padding instead of MATLAB's | 0.0011 | 16 of 16 | PASS |
| FFT resampling instead of a polyphase filter | 0.0000 | 16 of 16 | PASS |
| `butter(4)` for the band-pass ("order 2 seems low") | 0.0095 | 12 of 16 | **FAIL** |
| peak index + 1 (forgetting Python counts from 0) | 0.0001 | 0 of 16 | **FAIL** |

The famous traps did not matter here. N versus N−1 vanishes in a z-score of 3,840 samples,
and the padding and resampling differences are a hundred times smaller than the tolerance.
The two that broke the result are a misunderstanding (MATLAB's `butter(n, [low high])`
designs a band-pass of order 2n, so `butter(2, ...)` is already order 4) and an off-by-one.
The filter-order error passes the value check (0.0095 < 0.01) and is caught only by the
latency check, which is why the test has two.

The general lesson: **which differences matter depends on the script and the data.** A
checklist can't tell you; a test can.

## The agent does the translation

[`translate_agent.py`](../code/a7_5/translate_agent.py) is the C2 harness with three tools:
`read_file` (only the MATLAB script, the test and the current translation),
`write_translation` (writes `trf_prep.py` and keeps every version in `out/attempts/`) and
`run_test`. The brief names the known traps and says: stop only when the test prints PASS.

```bash
python translate_agent.py            # local model from Course D0; or set LLM_BASE_URL for another server
```

What to look at when you run it:

1. **`out/attempts/`.** Open the versions in order. The first draft usually gets the shape of the
   code right and one of the traps wrong. Run `which_differences_matter.py` in your head on each
   draft: is the failure in the filter order, the zero- versus one-based index, or the resampling?
2. **The test output after each attempt.** The agent sees exactly what you see: which latencies
   differ and the largest difference in the cross-correlation. A small model often "fixes" a
   failure by changing the wrong line, so count how many attempts it needs and whether it ever
   edits the test (it has no tool that can, which is the point).
3. **The final file.** PASS means it agrees with Octave on this input within the tolerance you
   chose. It does not mean it agrees on every input. Run it on a second recording before you
   trust it.

Small local models are slow here (each attempt is a full file of code) and may need many
attempts. A stronger model behind `LLM_BASE_URL`, or a coding agent from A3 given the same three
files and the same rule ("stop only when `test_equivalence.py` prints PASS"), usually finishes in
a few attempts. The rule matters more than the model: without the test, every agent in this
course will tell you the translation is correct.

## Doing this with your own scripts

1. **Pick one script and one real input file.** Run it in MATLAB (or Octave) and save every
   output you care about to a `.mat` file. That file is your specification.
2. **Write the test before the translation.** Decide what must be identical (indices,
   latencies, counts) and what may differ slightly (filtered values), and by how much.
3. **Check the test with a known-good and a known-bad translation**, as above.
4. **Give the agent the script, the test and a rule: don't change the test.** A coding
   agent such as Claude Code or Codex (A3) will do this in a real repository; put the rule
   in `CLAUDE.md` or `AGENTS.md`.
5. **Read the final code.** Passing the test on one file doesn't prove it right for all
   files. Run it on two or three more recordings, including an odd one (a short run, a bad
   channel), before you retire the MATLAB version.
6. **Keep the test in the repository.** It now protects the Python code against future
   changes, which the MATLAB script never had.

For EEGLAB scripts, the MNE-Python equivalents are listed in MNE's documentation for
MATLAB users. Some EEGLAB functions have no exact equivalent (for example `pop_eegfiltnew`
designs its FIR filters differently from MNE's defaults), so expect to set filter
parameters explicitly and to accept small, measured differences.

## Common mistakes

| Mistake | Better |
|---|---|
| asking an agent to "translate and check it works" | give it a test with the old script's outputs; "works" means "same numbers" |
| letting the agent edit the test | forbid it in the brief and in the tool list |
| comparing only one summary number | compare values *and* the results you report (latencies, indices, counts) |
| trusting a checklist of MATLAB traps | put each trap in on purpose and measure it |
| retiring the MATLAB script after one passing file | test on several files, including odd ones |

## Exercises

1. Add a third check to the test: the channel with the highest peak must be the same. Does
   any row of the "which differences matter" table change?
2. Change the band-pass to 0.5 to 8 Hz in both versions. Does the `filtfilt` padding
   difference still pass? (Lower cut-offs make longer filter transients.)
3. Take one real script from your own lab. Write only the test, and run it against an empty
   `trf_prep.py`. That failing test is the most useful thing you can hand to a coding agent.

## Read more

- MNE-Python documentation: notes for users coming from MATLAB and EEGLAB.
- NumPy for MATLAB users (NumPy documentation).
- SciPy `signal.filtfilt` (the `padlen` argument) and MATLAB `filtfilt` documentation.

**Next:** [A7.6 · Agents that work while you sleep](06-scheduled-monitoring.md)
