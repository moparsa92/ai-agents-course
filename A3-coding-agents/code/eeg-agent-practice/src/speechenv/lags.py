"""Time-lagged design matrix for forward (encoding) TRF models."""
import numpy as np


def lag_matrix(x, fs, tmin_ms, tmax_ms):
    """Stack shifted copies of `x` so column k holds x delayed by lag k.

    A positive lag means the EEG follows the stimulus, which is what a forward
    TRF models. Returns (X, lags_ms).
    """
    x = np.asarray(x, dtype=float)
    lags = np.arange(int(np.floor(tmin_ms * fs / 1000)), int(np.ceil(tmax_ms * fs / 1000)) + 1)
    X = np.zeros((len(x), len(lags)))
    for k, lag in enumerate(lags):
        if lag >= 0:
            X[lag:, k] = x[: len(x) - lag]
        else:
            X[:lag, k] = x[-lag:]
    return X, lags * 1000.0 / fs
