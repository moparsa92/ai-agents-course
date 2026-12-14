"""A7.5: cut a 60-second, 16-channel piece of the A7.2 recording and its audio into eeg_segment.mat,
the input of the old MATLAB script and of its Python translation.

The EEG is stored in microvolts (A7.2 showed the files hold microvolts labelled as volts, so the
numbers MNE returns are used as they are), and the audio is resampled to 8 kHz mono to keep the file small."""
from pathlib import Path
import mne, numpy as np, soundfile as sf
from scipy.io import savemat
from scipy.signal import resample_poly

mne.set_log_level("ERROR")
HERE = Path(__file__).resolve().parent
D = HERE.parent / "a7_2" / "data" / "ds004408"
raw = mne.io.read_raw_brainvision(D / "sub-001/eeg/sub-001_task-listening_run-01_eeg.vhdr", preload=True)
picks = ["A1", "A3", "A5", "A19", "A21", "A23", "B4", "B11", "B22", "B26", "C11", "C21", "C23", "D7", "D19", "D23"]
raw.pick(picks).crop(0, 60, include_tmax=False)
eeg = raw.get_data()                         # these numbers are microvolts (see A7.2)
audio, fs_a = sf.read(D / "stimuli/audio01.wav")
audio = resample_poly(audio.mean(axis=1)[: 60 * fs_a], 80, 441)   # 44100 -> 8000 Hz
savemat(HERE / "eeg_segment.mat", {"eeg": eeg, "fs": 512.0, "audio": audio[:, None], "fs_audio": 8000.0,
                                   "chan_names": np.array(picks, dtype=object)})
print(eeg.shape, audio.shape)
