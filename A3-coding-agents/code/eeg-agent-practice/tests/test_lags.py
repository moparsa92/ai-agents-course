import numpy as np
from speechenv import lag_matrix


def test_impulse_moves_forward():
    x = np.zeros(20); x[5] = 1
    X, lags_ms = lag_matrix(x, fs=100, tmin_ms=0, tmax_ms=30)
    assert list(lags_ms) == [0, 10, 20, 30]
    assert X[5, 0] == 1 and X[8, 3] == 1


def test_negative_lags():
    x = np.arange(10.0)
    X, lags_ms = lag_matrix(x, fs=100, tmin_ms=-20, tmax_ms=0)
    assert lags_ms[0] == -20
    assert X[0, 0] == 2  # x two samples ahead
