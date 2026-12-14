"""A7.6: a monitor that runs on a schedule, finds what is new since the last run, filters it with code,
and asks a model to explain only what passed the filter.

Sources: OpenNeuro (every dataset is a folder in its public S3 bucket) and OpenAlex (new papers).
State: state.json remembers what was already seen, so each run reports only new items.

    python monitor.py --bootstrap 40     # first run: treat all but the newest 40 datasets as already seen
    python monitor.py                    # every later run (cron, Task Scheduler, GitHub Actions, n8n)
    python monitor.py --no-llm           # code steps only

Output: digest.md (what a person reads) and log.jsonl (one line per run: counts and timings).
"""
import argparse, json, re, time, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATE, DIGEST, LOG = HERE / "state.json", HERE / "digest.md", HERE / "log.jsonl"
CACHE = HERE / "cache.json"          # dataset descriptions already fetched: listing S3 is the slow part
S3 = "https://s3.amazonaws.com/openneuro.org"
KEYWORDS = re.compile(r"speech|auditory|listen|language|phonem|narrat|audiobook|story|stories|sentence|word", re.I)
MODALITIES = {"eeg", "meg", "ieeg"}
TOPIC = "(EEG OR MEG) AND speech"
LLM = "http://127.0.0.1:8001/v1/chat/completions"


def get(url, timeout=60):
    for attempt in range(4):
        try:
            return urllib.request.urlopen(url, timeout=timeout).read().decode("utf-8", "replace")
        except Exception:
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))


def list_prefixes(prefix=""):
    out, token = [], None
    while True:
        q = {"list-type": "2", "delimiter": "/", "max-keys": "1000", "prefix": prefix}
        if token:
            q["continuation-token"] = token
        t = get(f"{S3}?{urllib.parse.urlencode(q)}")
        out += re.findall(r"<Prefix>([^<]+)</Prefix>", t)
        m = re.search(r"<NextContinuationToken>([^<]+)<", t)
        if not m:
            return [p for p in out if p != prefix]
        token = m.group(1)


def describe_dataset(ds):
    """Name, modalities and the start of the README, read from the dataset's own files."""
    try:
        name = json.loads(get(f"{S3}/{ds}/dataset_description.json")).get("Name", "")
    except Exception:
        name = ""
    try:
        readme = get(f"{S3}/{ds}/README")[:1500]
    except Exception:
        readme = ""
    subs = [p for p in list_prefixes(f"{ds}/") if p.startswith(f"{ds}/sub-")]
    mods = set()
    if subs:
        for p in list_prefixes(subs[0]):
            leaf = p.rstrip("/").split("/")[-1]
            if leaf.startswith("ses-"):
                mods |= {q.rstrip("/").split("/")[-1] for q in list_prefixes(p)}
            else:
                mods.add(leaf)
    return {"id": ds, "name": name, "n_subjects": len(subs), "modalities": sorted(mods), "readme": readme}


def new_papers(seen):
    # run 1 used "search=" with "sort=publication_date:desc": sorting by date throws relevance away, and
    # the newest 'matches' were statistics papers. A filter keeps only papers whose title or abstract match.
    q = urllib.parse.urlencode({"sort": "publication_date:desc", "per_page": 15,
                                "filter": f"title_and_abstract.search:{TOPIC},has_abstract:true,type:article",
                                "select": "id,doi,title,publication_year,abstract_inverted_index"})
    out = []
    for w in json.loads(get(f"https://api.openalex.org/works?{q}"))["results"]:
        wid = w["id"].split("/")[-1]
        if wid in seen:
            continue
        words = sorted((p, word) for word, ps in (w["abstract_inverted_index"] or {}).items() for p in ps)
        out.append({"id": wid, "doi": w["doi"], "title": w["title"], "abstract": " ".join(x for _, x in words)})
    return out


def explain(item, kind):
    """The only model step: a short note on why a person might care, with a score from 0 to 3."""
    import httpx
    text = (f"Dataset {item['id']}: {item['name']}\nModalities: {item['modalities']}, subjects: {item['n_subjects']}\n"
            f"README start:\n{item['readme'][:1200]}") if kind == "dataset" else \
           f"Paper: {item['title']}\nAbstract: {item['abstract'][:1500]}"
    brief = ("You help a researcher who studies how the brain tracks speech with EEG. In two sentences, say what this "
             "item is and whether it is useful for that research. Then give a line 'score: N' where N is 0 (irrelevant) "
             "to 3 (directly useful). Use only the text given; do not guess numbers that are not in it.")
    r = httpx.post(LLM, json={"model": "local", "max_tokens": 160,
                              "messages": [{"role": "system", "content": brief}, {"role": "user", "content": text}]},
                   timeout=600).json()["choices"][0]["message"]["content"].strip()
    m = re.search(r"score:\s*(\d)", r, re.I)
    return r, int(m.group(1)) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bootstrap", type=int, default=0)
    ap.add_argument("--no-llm", action="store_true")
    ap.add_argument("--topic", choices=["keywords", "model"], default="model",
                    help="keywords: a regular expression decides the topic (run 1); model: every EEG/MEG/iEEG "
                         "dataset goes to the model, which scores it (run 2)")
    a = ap.parse_args()
    t0 = time.time()
    state = json.loads(STATE.read_text()) if STATE.exists() else {"datasets": [], "papers": []}

    all_ds = [p.rstrip("/") for p in list_prefixes() if re.fullmatch(r"ds\d+/", p)]
    if a.bootstrap:
        state["datasets"] = sorted(all_ds)[:-a.bootstrap]
    seen_ds = set(state["datasets"])
    new_ds = [d for d in sorted(all_ds) if d not in seen_ds]
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    for d in new_ds:
        if d not in cache:
            cache[d] = describe_dataset(d)
            CACHE.write_text(json.dumps(cache))
    described = [cache[d] for d in new_ds]
    right_modality = [d for d in described if MODALITIES & set(d["modalities"])]
    if a.topic == "keywords":
        passed = [d for d in right_modality if KEYWORDS.search(d["name"] + " " + d["readme"])]
    else:
        passed = right_modality

    papers = new_papers(set(state["papers"]))
    if a.bootstrap:                       # first run: keep only the 10 newest papers as "new"
        state["papers"] = [p["id"] for p in papers[10:]]
        papers = papers[:10]

    lines = [f"# Monitor digest\n", f"OpenNeuro: {len(all_ds)} datasets in total, {len(new_ds)} new since the last run, "
             f"{len(right_modality)} with EEG, MEG or iEEG; {len(passed)} sent to the topic step ({a.topic}).\n"]
    for d in passed:
        note, score = explain(d, "dataset") if not a.no_llm else ("(model step skipped)", None)
        d.update(note=note, score=score)
        if a.topic == "model" and (score or 0) < 2:
            continue
        lines.append(f"## {d['id']}: {d['name']}\n{', '.join(d['modalities'])}; {d['n_subjects']} subject folders; "
                     f"https://openneuro.org/datasets/{d['id']}\n\n{note}\n")
    lines.append(f"\nOpenAlex: {len(papers)} new papers for '{TOPIC}'. Items scored below 2 by the model are not listed.\n")
    for p in papers:
        note, score = explain(p, "paper") if not a.no_llm else ("(model step skipped)", None)
        p.update(note=note, score=score)
        if not a.no_llm and (score or 0) < 2:
            continue
        lines.append(f"### {p['title']}\n{p['doi']}\n\n{note}\n")
    DIGEST.write_text("\n".join(lines), encoding="utf-8")

    state["datasets"] = sorted(seen_ds | set(new_ds))
    state["papers"] = sorted(set(state["papers"]) | {p["id"] for p in papers})
    STATE.write_text(json.dumps(state))
    run = {"datasets_total": len(all_ds), "datasets_new": len(new_ds), "datasets_passed": len(passed),
           "papers_new": len(papers), "seconds": round(time.time() - t0, 1),
           "described": [{k: d[k] for k in ("id", "name", "modalities", "n_subjects")} for d in described],
           "scores": {x["id"]: x.get("score") for x in passed + papers}}
    with open(LOG, "a") as f:
        f.write(json.dumps(run) + "\n")
    print(json.dumps({k: v for k, v in run.items() if k != "described"}, indent=1))


if __name__ == "__main__":
    main()
