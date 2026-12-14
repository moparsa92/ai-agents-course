"""A7.2, second design: the same task, but the agent gets a small library of tested EEG tools
instead of a Python prompt. This is how research agents such as Biomni are built (A7.1): the
people who know the field write and test the tools, and the model decides which to call and
what the results mean.

    python eeg_tools_agent.py          # trace in out_tools/trace.jsonl, report in out_tools/agent_report.md
"""
import json, os, sys, time
from pathlib import Path

import mne
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "C2-agent-loop" / "code"))
from mini_agent import Agent, tool                    # noqa: E402
from eeg_agent import OpenAICompatible, TASK          # noqa: E402  same task, word for word

mne.set_log_level("ERROR")
DATA = HERE / "data" / "ds004408"
OUT = HERE / "out_tools"
VHDR = DATA / "sub-001/eeg/sub-001_task-listening_run-01_eeg.vhdr"


def _raw():
    return mne.io.read_raw_brainvision(VHDR, preload=True)


@tool()
def read_text(path: str) -> str:
    """Read a text file of the dataset (README, *_eeg.json, *_channels.tsv, *.vhdr, *.vmrk), cut at 3000 characters.

    Args:
        path: a path relative to data/ds004408, for example README
    """
    p = (DATA / path).resolve()
    if not str(p).startswith(str(DATA)):
        return "Error: only files inside data/ds004408 can be read"
    return p.read_text(encoding="utf-8", errors="replace")[:3000]


@tool()
def recording_info() -> str:
    """Basic facts about the recording: sampling rate, channels, duration, events, and the audio length."""
    raw = _raw()
    audio = sf.info(DATA / "stimuli/audio01.wav")
    return json.dumps({"sfreq_hz": raw.info["sfreq"], "n_channels": len(raw.ch_names),
                       "first_channels": raw.ch_names[:4], "eeg_duration_s": round(raw.n_times / raw.info["sfreq"], 3),
                       "n_annotations": len(raw.annotations), "audio_duration_s": round(audio.duration, 3),
                       "unit_mne_reports": "V (volts)"})


@tool()
def amplitude_summary(l_freq: float, h_freq: float, reference: str) -> str:
    """Filter the recording and report the standard deviation of every channel, in the units MNE returns.

    Args:
        l_freq: high-pass edge in Hz
        h_freq: low-pass edge in Hz
        reference: 'average' or 'none'
    """
    raw = _raw()
    if reference == "average":
        raw.set_eeg_reference("average")
    raw.filter(l_freq, h_freq)
    sd = raw.get_data().std(axis=1)
    order = np.argsort(sd)
    return json.dumps({"unit": "V (as MNE reports it)", "median_sd": float(np.median(sd)),
                       "min_sd": float(sd.min()), "max_sd": float(sd.max()),
                       "five_highest": {raw.ch_names[i]: round(float(sd[i]), 3) for i in order[-5:][::-1]},
                       "five_lowest": {raw.ch_names[i]: round(float(sd[i]), 3) for i in order[:5]}})


@tool()
def spectrum_peaks(fmin: float, fmax: float) -> str:
    """Average power spectrum over channels (average reference). Reports the largest peak and the dB above
    the local baseline at 50, 60, 100 and 120 Hz when they are in range.

    Args:
        fmin: lowest frequency in Hz
        fmax: highest frequency in Hz (at most 255)
    """
    from scipy.signal import medfilt
    raw = _raw().set_eeg_reference("average")
    psd = raw.compute_psd(fmin=fmin, fmax=fmax, n_fft=4096)
    f, db = psd.freqs, 10 * np.log10(psd.get_data().mean(axis=0))
    excess = db - medfilt(db, 61)
    out = {"largest_peak_hz": round(float(f[np.argmax(db)]), 2)}
    for hz in (50, 60, 100, 120):
        if fmin < hz < fmax:
            out[f"db_above_baseline_at_{hz}_hz"] = round(float(excess[(f > hz - .5) & (f < hz + .5)].max()), 1)
    return json.dumps(out)


@tool()
def channel_positions(channels: str) -> str:
    """Positions of BioSemi-128 channels on the head (x: right, y: front, z: up, in metres).

    Args:
        channels: channel names separated by commas, for example C18,A1
    """
    pos = mne.channels.make_standard_montage("biosemi128").get_positions()["ch_pos"]
    return json.dumps({c.strip(): [round(float(v), 3) for v in pos[c.strip()]] for c in channels.split(",") if c.strip() in pos})


@tool(needs_approval=True)
def preprocess_and_save(crop_s: float, l_freq: float, h_freq: float) -> str:
    """Crop to the first crop_s seconds, average-reference, band-pass filter, and save out_tools/clean_raw.fif
    and a power spectrum figure out_tools/psd.png.

    Args:
        crop_s: seconds to keep from the start
        l_freq: high-pass edge in Hz
        h_freq: low-pass edge in Hz
    """
    import matplotlib
    matplotlib.use("Agg")
    raw = _raw().crop(0, crop_s).set_eeg_reference("average").filter(l_freq, h_freq)
    raw.save(OUT / "clean_raw.fif", overwrite=True)
    fig = raw.compute_psd(fmax=60).plot(show=False)
    fig.savefig(OUT / "psd.png", dpi=120)
    return f"saved: {raw.n_times / raw.info['sfreq']:.2f} s, {len(raw.ch_names)} channels, {l_freq}-{h_freq} Hz"


SYSTEM = """You are a careful EEG data analyst working for a neuroscientist. You have tested tools for this
recording. Call them, read their results, and think about whether each number makes physical sense.
Never invent a number: every number in your report must come from a tool result.
If something is unclear or the files contradict each other, say so in the report."""


def main():
    OUT.mkdir(exist_ok=True)
    trace = OUT / "trace.jsonl"
    trace.unlink(missing_ok=True)
    tools = [read_text, recording_info, amplitude_summary, spectrum_peaks, channel_positions, preprocess_and_save]
    task = TASK.replace("out/clean_raw.fif", "out_tools/clean_raw.fif").replace("out/psd.png", "out_tools/psd.png")
    agent = Agent(OpenAICompatible(os.environ.get("LLM_BASE_URL", "http://127.0.0.1:8001/v1")), tools, SYSTEM,
                  max_steps=14, approve=lambda n, a: True, trace_file=str(trace), warn_repeats=True)
    t0 = time.time()
    answer = agent.run(task)
    (OUT / "agent_report.md").write_text(answer, encoding="utf-8")
    print(f"\n===== final report ({time.time() - t0:.0f} s) =====\n{answer}")


if __name__ == "__main__":
    main()
