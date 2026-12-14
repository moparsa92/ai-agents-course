### Quality Check Report

1. **Recording Metadata**:
   - Sampling rate: 512 Hz
   - Number of channels: 128
   - EEG duration: 196.0 seconds
   - Audio duration: 177.563 seconds
   - Events/markers: 0 (no annotations or events found)

2. **Amplitude Scale**:
   - After a 1–40 Hz band-pass filter and average reference, the median standard deviation across channels is **6.66 microvolts** (converted from volts: 6.657 mV). This is plausible for scalp EEG, as typical amplitudes range from 1–100 µV, with median values around 5–20 µV.

3. **Power-Line Noise**:
   - A significant peak is observed at **60 Hz** (2.5 dB above baseline), indicating the presence of 60 Hz power-line noise. This is common in North American recordings and is likely due to environmental electrical interference.

4. **Alpha Peak**:
   - The alpha peak (8–12 Hz) is centered at **9.75 Hz**, which is within the normal range for alpha activity (8–12 Hz), suggesting healthy baseline oscillatory activity.

5. **Abnormal Channels**:
   - Channels **C19, C14, C27, C18, C28** have unusually high amplitudes (above 14.9 µV), with C19 and C14 reaching 15.56 µV and 15.26 µV, respectively. These are located in the central and parietal regions (positions near the vertex and midline). While high amplitudes can occur due to proximity to sources or artifacts, the consistency of high values across multiple central channels suggests possible electrode contact issues or local noise pickup. Channel D23 (low amplitude) is also notable, possibly indicating a poor contact or misplacement.

6. **Preprocessing**:
   - The data has been successfully cropped to match the audio duration (177.563 seconds), filtered to 1–40 Hz, and averaged referenced. The cleaned data is saved as `out_tools/clean_raw.fif`, and a power spectrum plot is saved as `out_tools/psd.png`.

---

{
  "sfreq_hz": 512.0,
  "n_channels": 128,
  "eeg_duration_s": 196.0,
  "audio_duration_s": 177.563,
  "n_events": 0,
  "median_std_uv": 6.66,
  "line_noise_hz": 60.0,
  "alpha_peak_hz": 9.75,
  "abnormal_channels": [
    "C19",
    "C14",
    "C27",
    "C18",
    "C28"
  ],
  "problems_found": [
    "No events or markers in the recording",
    "60 Hz power-line noise present",
    "High-amplitude channels in central regions (C19, C14, C27, C18, C28) may indicate electrode issues or local artifacts"
  ]
}