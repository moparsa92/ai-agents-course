"""Course C12: build a small, real lab database from five OpenNeuro EEG datasets.

Each dataset's participants.tsv uses its own columns and codes ("F" vs "female", "gender" vs "sex",
"R" vs "right", "n/a" for missing). Harmonising them is done HERE, in code that you can read and test,
before any agent sees the data. An agent that quietly "fixes" codes while answering is a source of
errors you will never find.

Tables
    datasets(dataset_id, title, n_participants, sampling_rate_hz, eeg_channels, task)
    participants(dataset_id, participant_id, age, sex, handedness)      sex: 'F'/'M'/NULL, handedness: 'R'/'L'/NULL

    python c12_build_db.py        -> data/lab.db
"""
import csv, sqlite3, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
S3 = "https://s3.amazonaws.com/openneuro.org"
DATASETS = {  # id: (OpenNeuro title, sampling rate, EEG channels, task); rate and channels from the first subject's _eeg.json (C6)
    "ds004408": ("EEG responses to continuous naturalistic speech", 512, 128, "listening"),
    "ds004279": ("Large Spanish EEG", 1000, 64, "listening and silent speech"),
    "ds006033": ("Synchronous EEG and fMRI dataset on inner speech", 5000, 64, "inner speech"),
    "ds008809": ("ChineseInnerSpeech_HI", 1000, 63, "inner speech"),
    "ds008895": ("An EEG Dataset of Overt and Covert Speech Recorded with Tripolar Concentric Ring Electrodes", 1000, 40,
                 "overt and inner speech"),
}
SEX = {"f": "F", "female": "F", "m": "M", "male": "M"}
HAND = {"r": "R", "right": "R", "l": "L", "left": "L"}


def fetch(ds):
    p = DATA / f"{ds}.tsv"
    if not p.exists():
        DATA.mkdir(exist_ok=True)
        urllib.request.urlretrieve(f"{S3}/{ds}/participants.tsv", p)
    return p


def rows(ds):
    with open(fetch(ds), encoding="utf-8-sig") as f:          # utf-8-sig drops the byte-order mark some files have
        for r in csv.DictReader(f, delimiter="\t"):
            age = r.get("age", "n/a")
            sex = (r.get("sex") or r.get("gender") or "").strip().lower()
            hand = (r.get("hand") or r.get("handedness") or "").strip().lower()
            yield (ds, r["participant_id"], None if age in ("", "n/a") else float(age), SEX.get(sex), HAND.get(hand))


def build(path=DATA / "lab.db"):
    path.unlink(missing_ok=True)
    db = sqlite3.connect(path)
    db.executescript("""
        CREATE TABLE datasets (dataset_id TEXT PRIMARY KEY, title TEXT, n_participants INTEGER,
                               sampling_rate_hz INTEGER, eeg_channels INTEGER, task TEXT);
        CREATE TABLE participants (dataset_id TEXT REFERENCES datasets(dataset_id), participant_id TEXT,
                                   age REAL, sex TEXT CHECK (sex IN ('F','M')), handedness TEXT CHECK (handedness IN ('R','L')),
                                   PRIMARY KEY (dataset_id, participant_id));""")
    for ds, (title, sr, ch, task) in DATASETS.items():
        people = list(rows(ds))
        db.execute("INSERT INTO datasets VALUES (?,?,?,?,?,?)", (ds, title, len(people), sr, ch, task))
        db.executemany("INSERT INTO participants VALUES (?,?,?,?,?)", people)
    db.commit()
    return db


if __name__ == "__main__":
    db = build()
    for ds, n, missing_age, f in db.execute("""SELECT d.dataset_id, COUNT(*), SUM(p.age IS NULL), SUM(p.sex = 'F')
                                               FROM datasets d JOIN participants p USING (dataset_id) GROUP BY 1"""):
        print(f"{ds}: {n} participants, {missing_age} without age, {f} female")
