"""Broadband speech envelope, as used in most TRF studies.

Steps: analytic signal (Hilbert) -> magnitude -> low-pass -> resample to the
EEG rate. Low-passing before resampling avoids aliasing.
"""
import numpy as np
from scipy.signal import butter, hilbert, resample_poly, sosfiltfilt


def lowpass(x, cutoff_hz, fs, order=4):
    """Zero-phase Butterworth low-pass filter."""
    sos = butter(order, cutoff_hz / fs, btype="low", output="sos")
    return sosfiltfilt(sos, x)


def speech_envelope(audio, fs_audio, fs_out=128, cutoff_hz=8.0, compress=None):
    """Return the envelope of `audio`, low-passed at `cutoff_hz` and sampled at `fs_out`.

    compress: None, or an exponent such as 0.6 for power-law compression
    (a rough model of loudness growth in the auditory system).
    """
    audio = np.asarray(audio, dtype=float)
    env = np.abs(hilbert(audio))
    if compress is not None:
        env = env ** compress
    env = lowpass(env, cutoff_hz, fs_audio)
    g = np.gcd(int(fs_audio), int(fs_out))
    return resample_poly(env, int(fs_out) // g, int(fs_audio) // g)
