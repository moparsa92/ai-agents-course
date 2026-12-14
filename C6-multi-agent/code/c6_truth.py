"""Recompute the ground truth of c6_survey.py from OpenNeuro's public storage, with code only."""
import json, re, urllib.request
from c6_survey import DATASETS, S3, TRUTH

for ds in DATASETS:
    rows = urllib.request.urlopen(f"{S3}/{ds}/participants.tsv").read().decode().strip().splitlines()[1:]
    xml = urllib.request.urlopen(f"{S3}?list-type=2&max-keys=200&prefix={ds}/sub-").read().decode()
    first_json = next(k for k in re.findall(r"<Key>([^<]*)</Key>", xml) if k.endswith("_eeg.json"))
    j = json.loads(urllib.request.urlopen(f"{S3}/{first_json}").read())
    got = (len([r for r in rows if r.strip()]), j["SamplingFrequency"], j["EEGChannelCount"])
    print(ds, got, "matches TRUTH" if got == TRUTH[ds] else f"DIFFERS from TRUTH {TRUTH[ds]}", "|", first_json.split("/", 1)[1])
