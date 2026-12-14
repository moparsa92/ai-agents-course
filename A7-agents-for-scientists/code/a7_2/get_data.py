"""Download one recording of OpenNeuro ds004408 (sub-001, run 01) and its audio, about 82 MB."""
import urllib.request
from pathlib import Path

BASE = "https://s3.amazonaws.com/openneuro.org/ds004408/"
FILES = ["README", "dataset_description.json", "participants.tsv",
         "stimuli/audio01.wav", "stimuli/audio01.TextGrid"] + \
        [f"sub-001/eeg/sub-001_task-listening_run-01_{s}" for s in
         ("eeg.vhdr", "eeg.vmrk", "eeg.eeg", "eeg.json", "channels.tsv")]
root = Path(__file__).resolve().parent / "data" / "ds004408"
for f in FILES:
    dest = root / f
    if dest.exists():
        continue
    dest.parent.mkdir(parents=True, exist_ok=True)
    print("downloading", f)
    urllib.request.urlretrieve(BASE + f, dest)
print("done:", root)
