"""A7.7: a small team of agents that proposes, criticises and ranks hypotheses, in the style of
Google's AI co-scientist (generate -> reflect -> tournament), followed by a check no agent can do
for you: has this already been tested? (a literature count from OpenAlex).

    python hypotheses.py                 # local model; about 20 model calls
Outputs in out/: hypotheses.json, critiques.json, matches.json, ranking.md
"""
import itertools, json, re, time, urllib.parse, urllib.request
from pathlib import Path
import httpx

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
LLM = "http://127.0.0.1:8001/v1/chat/completions"

QUESTION = """Several EEG studies report that older adults with normal hearing show STRONGER cortical tracking
of the speech envelope (larger temporal response functions, higher reconstruction accuracy) than younger
adults, even though older adults understand speech in noise less well. Why?"""

GENERATOR = """You are a cognitive neuroscientist. Propose exactly 4 distinct, testable hypotheses that could explain
the finding. For each give: a one-sentence hypothesis, the mechanism, and one experiment with EEG that would
distinguish it from the others. Return only JSON: a list of objects with keys "id" (H1..H4), "hypothesis",
"mechanism", "test"."""

CRITIC = """You are a sceptical reviewer. For the hypothesis below, give its strongest weakness, one known finding
or confound that could explain the data without it, and a score from 1 to 5 for how testable it is with EEG.
Return only JSON with keys "weakness", "alternative", "testability"."""

JUDGE = """You judge a debate between two hypotheses for the same finding. Prefer the hypothesis that is more
specific, more testable with EEG, and less easily explained away by the critique. Answer with only "A" or "B"
on the first line, then one sentence of reason."""


def chat(system, user, max_tokens=700):
    r = httpx.post(LLM, json={"model": "local", "max_tokens": max_tokens,
                              "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]},
                   timeout=900)
    return r.json()["choices"][0]["message"]["content"]


def as_json(text, opener):
    m = re.search(r"\[.*\]" if opener == "[" else r"\{.*\}", text, re.S)
    return json.loads(m.group(0))


def elo(matches, ids, k=32):
    r = {i: 1000.0 for i in ids}
    for a, b, winner in matches:
        ea = 1 / (1 + 10 ** ((r[b] - r[a]) / 400))
        sa = 1.0 if winner == a else 0.0
        r[a] += k * (sa - ea)
        r[b] += k * ((1 - sa) - (1 - ea))
    return r


def literature_check(query):
    """How many papers match, and the three most cited: a first pass at 'has this been tested already?'."""
    q = urllib.parse.urlencode({"filter": f"title_and_abstract.search:{query}", "per_page": 3, "sort": "cited_by_count:desc",
                                "select": "title,publication_year,cited_by_count"})
    j = json.load(urllib.request.urlopen(f"https://api.openalex.org/works?{q}", timeout=60))
    return j["meta"]["count"], [(w["title"], w["publication_year"]) for w in j["results"]]


QUERY = """Write a literature search query (3 to 6 words, plain keywords joined by spaces, no quotes or operators)
that would find EEG studies already testing this hypothesis. Answer with the query only."""


def main():
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    hyps = as_json(chat(GENERATOR, QUESTION, 1200), "[")
    (OUT / "hypotheses.json").write_text(json.dumps(hyps, indent=1))
    print(f"generated {len(hyps)} hypotheses ({time.time() - t0:.0f} s)")

    crit = {}
    for h in hyps:
        crit[h["id"]] = as_json(chat(CRITIC, f"Finding: {QUESTION}\n\nHypothesis: {h['hypothesis']}\nMechanism: {h['mechanism']}", 300), "{")
        print(h["id"], "testability", crit[h["id"]].get("testability"))
    (OUT / "critiques.json").write_text(json.dumps(crit, indent=1))

    matches = []
    ids = [h["id"] for h in hyps]
    by_id = {h["id"]: h for h in hyps}
    for a, b in itertools.combinations(ids, 2):
        text = "\n".join([f"Finding: {QUESTION}",
                          f"A: {by_id[a]['hypothesis']} Critique: {crit[a].get('weakness')}",
                          f"B: {by_id[b]['hypothesis']} Critique: {crit[b].get('weakness')}"])
        ans = chat(JUDGE, text, 80).strip()
        winner = a if ans.upper().startswith("A") else b
        # the same match with the order swapped: a judge that prefers whatever comes first is not judging
        text_swapped = text.replace(f"A: {by_id[a]['hypothesis']}", "@@").replace(f"B: {by_id[b]['hypothesis']}", f"A: {by_id[b]['hypothesis']}").replace("@@", f"B: {by_id[a]['hypothesis']}")
        text_swapped = text_swapped.replace(f"Critique: {crit[a].get('weakness')}", "##").replace(f"Critique: {crit[b].get('weakness')}", f"Critique: {crit[a].get('weakness')}").replace("##", f"Critique: {crit[b].get('weakness')}")
        ans2 = chat(JUDGE, text_swapped, 80).strip()
        winner2 = b if ans2.upper().startswith("A") else a
        matches.append({"a": a, "b": b, "winner": winner, "winner_swapped": winner2, "consistent": winner == winner2,
                        "reason": ans, "reason_swapped": ans2})
        print(f"{a} vs {b}: {winner} / swapped: {winner2}")
    (OUT / "matches.json").write_text(json.dumps(matches, indent=1))

    consistent = [(m["a"], m["b"], m["winner"]) for m in matches if m["consistent"]]
    ratings = elo(consistent, ids)
    lines = ["# Ranked hypotheses\n", f"{len(consistent)} of {len(matches)} matches gave the same winner with the order swapped; "
             "only those count.\n", "| rank | id | Elo | testability | hypothesis |", "|---|---|---|---|---|"]
    for rank, i in enumerate(sorted(ids, key=lambda x: -ratings[x]), 1):
        lines.append(f"| {rank} | {i} | {ratings[i]:.0f} | {crit[i].get('testability')} | {by_id[i]['hypothesis']} |")
    (OUT / "ranking.md").write_text("\n".join(lines) + "\n")
    lines += ["", "## Has it been tested already? (OpenAlex, title and abstract)", "",
              "| id | query the model wrote | papers | most cited |", "|---|---|---|---|"]
    for i in ids:
        query = re.sub(r"[^\w\s-]", " ", chat(QUERY, by_id[i]["hypothesis"], 30)).strip()
        try:
            n, top = literature_check(query)
            lines.append(f"| {i} | {query} | {n} | {top[0][0] if top else ''} |")
        except Exception as e:
            lines.append(f"| {i} | {query} | error: {e} | |")
    (OUT / "ranking.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
