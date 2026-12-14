"""Lesson C3.2: measure keyword, dense and hybrid search on real OpenNeuro READMEs.

Part A, known-item search: the query is a dataset's title, the target is its README with the
title removed. 1,548 queries, scored automatically.
Part B, researcher questions: five questions written the way a scientist would ask them, with
relevance labels made by hand (see QRELS below and the lesson for how they were made).
Part C, query rewriting: a local LLM rewrites each question into the vocabulary of README
authors, and the results of all rewrites are fused.
"""
import json, re, sys
import numpy as np
from openneuro_search import DATA, Index, download_corpus, load_docs

QRELS = {
    "EEG recorded while people listen to continuous natural speech such as audiobooks or podcasts":
        {"ds004408", "ds004718", "ds005345", "ds005408", "ds006434", "ds008065", "ds003516", "ds005340"},
    "MEG responses to spoken stories":
        {"ds006468", "ds004078", "ds007523", "ds007870"},
    "brain activity while people imagine speaking words without saying them out loud":
        {"ds003626", "ds005170", "ds005262", "ds006033", "ds006317", "ds006465", "ds008895", "ds008968", "ds004279",
         "ds008809", "ds007591", "ds004196",     # these three were missed by our first labels and found by the C3.3 agent
         "ds001525"},                            # fMRI, covert syllable repetition (the question does not say EEG)
    "EEG from patients with Parkinson's disease":
        {"ds002778", "ds003490", "ds003506", "ds003509", "ds004574", "ds004579", "ds004580", "ds004584",
         "ds007020", "ds007526", "ds008768", "ds008875", "ds003194", "ds003195", "ds007864", "ds007865"},
    "auditory attention: listeners attend to one of two competing talkers":
        {"ds003516", "ds003801", "ds004015", "ds004369", "ds006434"},
}


def known_item(docs):
    texts = [f"{re.sub(re.escape(d['name']), ' ', d['text'], flags=re.I)}" for d in docs]   # title removed
    ix = Index(docs, texts, cache="E_known_item.npy")
    print(f"\nPart A: known-item search, {len(docs)} queries, {len(ix.chunks)} chunks")
    for m in ["keyword", "dense", "hybrid"]:
        ranks = np.array([int((s > s[i]).sum()) for i, s in ((i, getattr(ix, m)(d["name"])) for i, d in enumerate(docs))])
        print(f"  {m:8s} found at rank 1: {np.mean(ranks < 1):.1%}   in top 5: {np.mean(ranks < 5):.1%}   "
              f"in top 20: {np.mean(ranks < 20):.1%}   MRR {np.mean(1 / (ranks + 1)):.3f}")


def hits_at_10(ix, scores, rel):
    top = [ix.docs[i]["id"] for i in np.argsort(-scores)[:10]]
    return sum(t in rel for t in top), min(10, len(rel)), top


def rewrite_queries(questions):
    """Ask a local LLM for four rewrites per question. Cached so the evaluation is repeatable."""
    path = DATA / "rewrites.json"
    if path.exists():
        return json.load(open(path))
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    name = "Qwen/Qwen3-4B-Instruct-2507"
    tok = AutoTokenizer.from_pretrained(name)
    model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.bfloat16).eval()
    out = {}
    for q in questions:
        msg = [{"role": "user", "content":
                "A neuroscientist is searching a repository of dataset README files for: " + q +
                "\nWrite 4 different short search queries that use the technical terms the authors of such a "
                "README would use (names of methods, paradigms, recording techniques). One per line, no numbering."}]
        ids = tok(tok.apply_chat_template(msg, add_generation_prompt=True, tokenize=False), return_tensors="pt").input_ids
        with torch.no_grad():
            gen = model.generate(ids, max_new_tokens=120, do_sample=False)
        text = tok.decode(gen[0, ids.shape[1]:], skip_special_tokens=True)
        out[q] = [l.strip(" -*•\t") for l in text.splitlines() if l.strip()][:4]
    json.dump(out, open(path, "w"), indent=1)
    return out


def researcher_questions(docs):
    ix = Index(docs)
    print(f"\nPart B: researcher questions, hits in the top 10 (out of min(10, number relevant))")
    rw = rewrite_queries(list(QRELS))
    total = {m: 0 for m in ["keyword", "dense", "hybrid", "rewrite+hybrid"]}
    denom = 0
    for q, rel in QRELS.items():
        row = []
        for m in ["keyword", "dense", "hybrid"]:
            h, d, _ = hits_at_10(ix, getattr(ix, m)(q), rel)
            total[m] += h; row.append(f"{m} {h}/{d}")
        fused = ix.rrf(*[ix.hybrid(x) for x in [q] + rw[q]])
        h, d, top = hits_at_10(ix, fused, rel)
        total["rewrite+hybrid"] += h; denom += d
        row.append(f"rewrite+hybrid {h}/{d}")
        print(f"  {q[:60]:60s} " + "  ".join(row))
    print("  TOTAL " + "  ".join(f"{m} {v}/{denom} ({v/denom:.0%})" for m, v in total.items()))
    print("\nThe rewrites the model wrote:")
    for q, r in rw.items():
        print(" ", q[:60], "->", r)


if __name__ == "__main__":
    download_corpus()
    docs = load_docs()
    if "--skip-a" not in sys.argv:
        known_item(docs)
    researcher_questions(docs)
