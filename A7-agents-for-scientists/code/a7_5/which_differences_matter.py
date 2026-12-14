"""A7.5: change one MATLAB-versus-Python detail at a time in the reference translation and run the test.

Shows which of the famous differences change the result for THIS script and which do not."""
import re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = (HERE / "reference_translation.py").read_text()
VARIANTS = {
    "std with ddof=0 (numpy default) instead of N-1": lambda s: s.replace("ddof=1", "ddof=0"),
    "scipy's default filtfilt padding instead of MATLAB's": lambda s: re.sub(r", padlen=3\*\(max\(len\(\w+\),len\(\w+\)\)-1\)", "", s),
    "FFT resampling (scipy.signal.resample) instead of a polyphase filter":
        lambda s: s.replace("resample_poly(eeg, 64, int(fs), axis=1)",
                            "__import__('scipy.signal').signal.resample(eeg, eeg.shape[1] * 64 // 512, axis=1)"),
    "butter(4) for the band-pass, reading MATLAB's butter(2) as 'order 2 is too low'":
        lambda s: s.replace("butter(2, np.array", "butter(4, np.array"),
    "peak index +1 (forgetting that Python counts from 0)": lambda s: s.replace("ipk/64*1000", "(ipk+1)/64*1000"),
}
for name, change in VARIANTS.items():
    (HERE / "trf_prep.py").write_text(change(base))
    out = subprocess.run([sys.executable, "test_equivalence.py"], cwd=HERE, capture_output=True, text=True).stdout
    print(f"{name}\n    " + out.strip().replace("\n", "\n    "))
(HERE / "trf_prep.py").unlink()
(HERE / "python_out.npz").unlink(missing_ok=True)
