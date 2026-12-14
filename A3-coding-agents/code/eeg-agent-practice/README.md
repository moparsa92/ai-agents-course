# eeg-agent-practice

A small, real-looking research codebase for practising with coding agents.
It extracts the speech envelope from audio and prepares it for a TRF analysis
against EEG, the way many auditory neuroscience labs do.

```
src/speechenv/envelope.py   Hilbert envelope, low-pass filter, resampling
src/speechenv/lags.py       lagged design matrix for TRF models
tests/                      pytest tests
```

Run the tests:

```bash
pip install -e . pytest
pytest -q
```

One test fails on purpose. Course A3 asks a coding agent to find out why.
