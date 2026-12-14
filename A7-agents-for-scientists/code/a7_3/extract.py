"""A7.3: systematic extraction from 40 abstracts, done twice by two independent extractors,
checked by code, compared with each other, and scored against a person's labels.

    python get_papers.py          # 40 abstracts from OpenAlex -> papers.json (already included)
    python extract.py             # two extraction passes with the local model (about 40 minutes on a laptop CPU)
    python score.py               # agreement, accuracy against gold.py, and the adjudication queue

Nothing here is specific to EEG except the schema: change SCHEMA and the briefs for your own field.
"""
import json, re, sys, time
from pathlib import Path

import httpx

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
URL = "http://127.0.0.1:8001/v1/chat/completions"

SCHEMA = """Return only a JSON object with these keys:
"study_type": one of "eeg_empirical" (new EEG data recorded from participants is analysed),
              "other_modality" (intracranial or MEG recordings only, no scalp EEG),
              "method" (the main contribution is a new method, model or software),
              "other" (no study is described);
"n": the number of participants with EEG, as an integer, or null if the abstract does not state it;
"n_quote": the exact sentence from the abstract that gives n, copied word for word, or null;
"direction": one of "forward" (temporal response function or encoding model: predicts EEG from the stimulus),
             "backward" (decoder or envelope reconstruction: predicts the stimulus from EEG, including deep networks),
             "both", "other" (cross-correlation, classification, or not stated);
"direction_quote": the exact words from the abstract that show the direction, or null."""

BRIEF_A = """You extract data from scientific abstracts for a systematic review.
Read the abstract and fill in the fields. Use only what the abstract says; never guess.
""" + SCHEMA

BRIEF_B = """You are the second, independent extractor in a systematic review. Work in this order:
first find and copy the sentences that matter, then decide each field from those sentences only.
If participants are given in groups, add the groups. If the abstract gives no number, n is null.
""" + SCHEMA


def ask(brief, paper, http):
    body = {"model": "local", "max_tokens": 350,
            "messages": [{"role": "system", "content": brief},
                         {"role": "user", "content": f"Title: {paper['title']}\n\nAbstract: {paper['abstract']}"}]}
    t0 = time.time()
    text = http.post(URL, json=body).json()["choices"][0]["message"]["content"]
    m = re.search(r"\{.*\}", text, re.S)
    try:
        out = json.loads(m.group(0)) if m else {}
    except json.JSONDecodeError:
        out = {}
    out["_raw"], out["_seconds"] = text, round(time.time() - t0, 1)
    return out


def main():
    papers = json.loads((HERE / "papers.json").read_text())
    OUT.mkdir(exist_ok=True)
    http = httpx.Client(timeout=600)
    for name, brief in (("A", BRIEF_A), ("B", BRIEF_B)):
        path = OUT / f"extract_{name}.json"
        done = json.loads(path.read_text()) if path.exists() else {}     # resume after an interruption
        for p in papers:
            if p["key"] in done:
                continue
            done[p["key"]] = ask(brief, p, http)
            path.write_text(json.dumps(done, indent=1))
            r = done[p["key"]]
            print(f"{name} {p['key']}  {r.get('study_type')!s:<15} n={r.get('n')!s:<5} {r.get('direction')!s:<9} {r['_seconds']} s",
                  flush=True)


if __name__ == "__main__":
    main()
