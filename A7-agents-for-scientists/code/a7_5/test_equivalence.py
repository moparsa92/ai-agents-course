"""A7.5: the test that decides whether the Python translation is right.

Written by a person, before any translation, from the MATLAB output alone. It runs trf_prep.py,
loads its result and compares it with what the MATLAB/Octave script produced on the same input.

    python test_equivalence.py          # exit code 0 = equivalent within tolerance
"""
import subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
TOL_XC = 0.01        # cross-correlation values are about 0.1; 0.01 is 10% of the effect


def main():
    p = subprocess.run([sys.executable, "trf_prep.py"], cwd=HERE, capture_output=True, text=True, timeout=300)
    if p.returncode != 0:
        print("trf_prep.py crashed:\n" + p.stderr[-1500:])
        return 1
    ref = loadmat(HERE / "matlab_out.mat")
    try:
        got = np.load(HERE / "python_out.npz")
    except FileNotFoundError:
        print("trf_prep.py did not write python_out.npz with arrays xc, peak, peak_lat_ms")
        return 1
    fails = 0
    xr, xp = ref["xc"], got["xc"]
    if xr.shape != xp.shape:
        print(f"FAIL shape of xc: MATLAB {xr.shape}, Python {xp.shape}")
        return 1
    d = np.abs(xr - xp).max()
    r = np.corrcoef(xr.ravel(), xp.ravel())[0, 1]
    print(f"xc: largest difference {d:.4f} (allowed {TOL_XC}), correlation with MATLAB {r:.5f}")
    fails += d > TOL_XC
    lat_r, lat_p = ref["peak_lat_ms"].ravel(), np.asarray(got["peak_lat_ms"]).ravel()
    same = np.isclose(lat_r, lat_p).sum()
    print(f"peak latency: {same} of {len(lat_r)} channels identical")
    fails += same != len(lat_r)
    print("PASS" if fails == 0 else "FAIL")
    return int(fails > 0)


if __name__ == "__main__":
    sys.exit(main())
