import numpy as np
from speechenv import speech_envelope


def am_tone(fm, fs=16000, dur=4.0, fc=1000.0):
    t = np.arange(int(fs * dur)) / fs
    return (1 + 0.8 * np.sin(2 * np.pi * fm * t)) * np.sin(2 * np.pi * fc * t), fs


def modulation_depth(env, fs, fm):
    env = env[fs: -fs]  # drop filter edges
    spec = np.abs(np.fft.rfft(env - env.mean()))
    freqs = np.fft.rfftfreq(len(env), 1 / fs)
    return 2 * spec[np.argmin(abs(freqs - fm))] / len(env) / env.mean()


def test_output_rate():
    audio, fs = am_tone(4)
    env = speech_envelope(audio, fs, fs_out=128)
    assert len(env) == 4 * 128


def test_keeps_syllable_rate_modulation():
    # 4 Hz is the typical syllable rate; an 8 Hz low-pass must keep it almost intact
    audio, fs = am_tone(4)
    env = speech_envelope(audio, fs, fs_out=128, cutoff_hz=8.0)
    assert modulation_depth(env, 128, 4) > 0.75


def test_removes_fast_modulation():
    audio, fs = am_tone(30)
    env = speech_envelope(audio, fs, fs_out=128, cutoff_hz=8.0)
    assert modulation_depth(env, 128, 30) < 0.05
