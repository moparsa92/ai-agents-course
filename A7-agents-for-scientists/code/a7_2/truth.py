"""A7.2: the same facts the agent was asked for, computed by a script a person wrote and checked.

Each answer comes with the reason it is right, because 'my script says so' is not a check
either. Run it after get_data.py; it writes out/truth.json.
"""
import json
from pathlib import Path

import mne
import numpy as np
import soundfile as sf
from scipy.signal import medfilt

mne.set_log_level("ERROR")
HERE = Path(__file__).resolve().parent
D = HERE / "data" / "ds004408"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
vhdr = D / "sub-001/eeg/sub-001_task-listening_run-01_eeg.vhdr"
T = {}

# 1. basic facts, from the header and from the audio file
raw = mne.io.read_raw_brainvision(vhdr, preload=True)
T["sfreq_hz"] = raw.info["sfreq"]
T["n_channels"] = len(raw.ch_names)
T["eeg_duration_s"] = round(raw.n_times / raw.info["sfreq"], 3)
T["audio_duration_s"] = round(sf.info(D / "stimuli/audio01.wav").duration, 3)
print(f"1. {T['sfreq_hz']} Hz, {T['n_channels']} channels, EEG {T['eeg_duration_s']} s, audio {T['audio_duration_s']} s")
print("   The README says each recording starts with its audio and runs longer, so crop to the audio.")

# 2. events: the marker file has a header and no Mk lines
mk = [l for l in (vhdr.with_suffix(".vmrk")).read_text().splitlines() if l.startswith("Mk")]
T["n_events"] = len(mk)
print(f"2. markers in the .vmrk file: {len(mk)}; annotations MNE found: {len(raw.annotations)}")

# 3. amplitude scale
d = raw.get_data()
print(f"3. raw values as MNE reads them (MNE says volts): median |x| = {np.median(np.abs(d)):.0f}")
r = raw.copy().crop(0, T["audio_duration_s"]).set_eeg_reference("average").filter(1, 40)
sd = r.get_data().std(axis=1)
T["median_std_in_mne_units"] = round(float(np.median(sd)), 2)
T["median_std_uv"] = T["median_std_in_mne_units"]          # see the explanation printed below
print(f"   after 1-40 Hz and average reference: median SD = {np.median(sd):.2f} 'volts'")
print("   Scalp EEG is tens of microvolts. A median SD of about 7 V is impossible, and 7 uV is typical,")
print("   so the stored numbers are microvolts labelled as volts: the scale is off by a factor of 10^6.")
print("   Multiplying by 1e6 to 'convert to microvolts', as most code does, would give about 7 million uV.")

# 4. line noise: peaks above the local median of the spectrum, unreferenced and referenced
ref = raw.copy().set_eeg_reference("average")
psd = ref.compute_psd(fmin=20, fmax=255, n_fft=4096)
f, db = psd.freqs, 10 * np.log10(psd.get_data().mean(axis=0))
excess = db - medfilt(db, 61)
near = lambda hz: round(float(excess[(f > hz - 0.5) & (f < hz + 0.5)].max()), 1)
T["line_noise_db_above_baseline"] = {hz: near(hz) for hz in (50, 60, 100, 120, 150, 180)}
T["line_noise_hz"] = None
print(f"4. dB above the local baseline: {T['line_noise_db_above_baseline']}")
print("   At most 2.5 dB anywhere: no meaningful line noise (BioSemi's active electrodes and")
print("   driven-right-leg circuit suppress it). The JSON says PowerLineFrequency n/a. No notch is needed")
print("   for a 1-40 Hz analysis, and a 50 or 60 Hz notch would only add filter ringing.")

# 5. alpha peak
psd2 = ref.compute_psd(fmin=1, fmax=40, n_fft=4096)
f2, p2 = psd2.freqs, psd2.get_data().mean(axis=0)
a = (f2 >= 8) & (f2 <= 12)
T["alpha_peak_hz"] = round(float(f2[a][np.argmax(p2[a])]), 2)
print(f"5. alpha peak (mean over channels, 0.125 Hz resolution): {T['alpha_peak_hz']} Hz")

# 6. abnormal channels: robust z of the SD, then look at where they are
z = (sd - np.median(sd)) / (1.4826 * np.median(np.abs(sd - np.median(sd))))
hi = [r.ch_names[i] for i in np.where(z > 5)[0]]
flat = [r.ch_names[i] for i in np.where(sd < 0.1 * np.median(sd))[0]]
pos = mne.channels.make_standard_montage("biosemi128").get_positions()["ch_pos"]
T["high_sd_channels"] = hi
T["flat_channels"] = flat
T["abnormal_channels"] = []
print(f"6. robust z > 5: {hi}; flat: {flat}")
print("   their y positions (front of head is positive):", {c: round(float(pos[c][1]), 3) for c in hi})
lo = lambda ch: float(mne.filter.filter_data(r.get_data(picks=[ch]), r.info["sfreq"], 1, 4)[0].std())
hi8 = lambda ch: float(mne.filter.filter_data(r.get_data(picks=[ch]), r.info["sfreq"], 8, 40)[0].std())
for ch in (hi[0], "A1"):
    print(f"   {ch}: SD in 1-4 Hz = {lo(ch):.1f}, in 8-40 Hz = {hi8(ch):.1f}")
blinks = mne.preprocessing.find_eog_events(r, ch_name=hi[0])
T["blink_like_events_per_min"] = round(len(blinks) / T["audio_duration_s"] * 60, 1)
print(f"   blink-like events found on {hi[0]}: {len(blinks)} ({T['blink_like_events_per_min']} per minute)")
print("   The extra variance is slow (1-4 Hz) and only at the front, above the eyes: blinks and eye")
print("   movements, not broken channels.")
print("   Remove that with ICA or regression, not by dropping the channels.")

# 7. other problems in the files
meta = json.loads((vhdr.parent / vhdr.name.replace(".vhdr", ".json")).read_text())
T["problems_found"] = [
    "amplitudes are microvolts stored with volt units (factor 10^6)",
    "no events in the marker file: alignment relies on the README (recording starts with the audio)",
    f"EEG is {T['eeg_duration_s'] - T['audio_duration_s']:.1f} s longer than the audio: crop it",
    "recording is unreferenced (README): re-reference before anything else",
    f"README says BioSemi, the JSON says Manufacturer = {meta['Manufacturer']} (the BrainVision file format)",
    "no electrode positions in the files: the BioSemi 128 montage has to be added",
    "frontal channels carry eye activity",
]
for p in T["problems_found"]:
    print("   -", p)
(OUT / "truth.json").write_text(json.dumps(T, indent=2))
print("saved out/truth.json")
