# Practice tasks for coding agents

Give each task to the agent exactly as written, in a fresh session.

1. **Bug.** `pytest` fails in `test_keeps_syllable_rate_modulation`. Find the cause and
   fix it. Do not change the test.
2. **Feature.** Add `fit_trf(X, y, alpha)` to a new module `src/speechenv/trf.py`. It
   fits a ridge regression from a lag matrix to one EEG channel and returns the weights.
   Add a test that recovers a known kernel from simulated data.
3. **Explain.** Explain to a new lab member what `lag_matrix` returns, with a worked
   example for fs = 100 Hz and lags from -20 to 30 ms.
