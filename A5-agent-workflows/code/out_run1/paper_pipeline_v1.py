"""paper_pipeline.py: five model agents, four code steps and one person that answer one research question from the literature.

Question (default): in EEG studies that relate brain responses to the speech envelope, how many
participants do studies test, and in which populations?

    1  Planner      (LLM)  question -> 3 search queries                       orchestrate
    2  Searchers    (code) one OpenAlex search per query, in parallel        parallel_map
    3  You          (human) approve the paper list                           human_gate
    4  Router       (LLM)  empirical study / review / method / off-topic     route
    5  Extractor    (LLM)  participants, population, stimulus, evidence      parallel_map
    6  Checker      (code) is the evidence really in the abstract? one retry  evaluate_optimize
    7  Analyst      (code) table, statistics, figure
    8  Writer       (LLM)  a short paragraph from the table only             evaluate_optimize
    9  Reviewer     (code + LLM) every number and citation checked; feedback to the writer
   10  Report       (code) report.md with table, figure, paragraph and provenance

Run:
    python ../../D0-framework-setup/code/llm_server.py &      # or set LLM_BASE_URL to any OpenAI-compatible API
    python paper_pipeline.py --yes                             # --yes approves the paper list automatically
Outputs go to out/: one file per stage (so a crashed run can be inspected or resumed) and trace.jsonl.
"""
from __future__ import annotations
import argparse, csv, json, re, statistics, time
from collections import Counter
from pathlib import Path

import httpx

from workflow import Agent, Trace, evaluate_optimize, human_gate, orchestrate, parallel_map, route

OUT = Path(__file__).resolve().parent / "out"
QUESTION = ("In EEG studies that relate brain responses to the continuous speech envelope "
            "(temporal response functions, envelope reconstruction or tracking), how many participants "
            "do studies test, and in which populations?")

# ============================================================================ the briefs
PLANNER = Agent("planner", max_tokens=120, fmt="json", brief=(
    "You plan literature searches. Given a research question, write exactly 3 short search queries "
    "(4 to 7 words each) for a scholarly search engine. Cover different wordings researchers use. "
    'Return only a JSON list of 3 strings, for example ["a b c d", "e f g h", "i j k l"].'))

ROUTER = Agent("router", max_tokens=10, brief=(
    "You sort scientific abstracts. Read the abstract and answer with exactly one word:\n"
    "empirical - a study that recorded EEG or MEG from human participants\n"
    "review - a review, tutorial or perspective with no new participants\n"
    "method - a toolbox, algorithm or simulation without a new participant sample\n"
    "offtopic - anything else\n"
    "Answer with the single word only."))

EXTRACTOR = Agent("extractor", max_tokens=160, fmt="json", brief=(
    "You extract facts from one abstract of an EEG study. Return one JSON object with these keys:\n"
    '  "n_participants": the number of participants as an integer, or null if the abstract does not state it\n'
    '  "population": one of "normal-hearing adults", "older adults", "hearing-impaired", "children", '
    '"clinical (other)", "mixed", "not stated"\n'
    '  "stimulus": a few words, for example "audiobook", "sentences in noise", "podcast", "not stated"\n'
    '  "evidence": the exact sentence fragment from the abstract that states the number of participants, '
    "copied character for character, or null\n"
    "Never compute or guess. If the abstract gives several groups, report the total and population \"mixed\". "
    "Return only the JSON object."))

WRITER = Agent("writer", max_tokens=320, brief=(
    "You write one paragraph (100 to 150 words) for a methods-review section. Use ONLY the facts in the "
    "JSON you are given. Every number you write must appear in that JSON. Cite studies by their key in "
    "square brackets, for example [W3]. Do not mention any study that is not in the JSON. "
    "Plain, careful scientific English; no headings, no bullet points."))

REVIEWER = Agent("reviewer", max_tokens=200, brief=(
    "You review one paragraph against the facts it was written from. List every claim in the paragraph "
    "that the facts do not support (wrong number, wrong population, overgeneralisation, a study that is "
    'not in the facts). Return a JSON object {"ok": true or false, "problems": ["...", ...]}. '
    "If everything is supported, return {\"ok\": true, \"problems\": []}."))


# ============================================================================ code steps (tools)
def openalex(query: str, per_page: int = 8) -> list[dict]:
    """One OpenAlex search: journal articles with an abstract, best matches first."""
    r = httpx.get("https://api.openalex.org/works", timeout=60, params={
        "search": query, "per_page": per_page, "filter": "has_abstract:true,type:article",
        "select": "id,doi,title,publication_year,cited_by_count,abstract_inverted_index"})
    r.raise_for_status()
    papers = []
    for w in r.json()["results"]:
        pos = {p: word for word, ps in (w["abstract_inverted_index"] or {}).items() for p in ps}
        papers.append({"id": w["id"].rsplit("/", 1)[-1], "doi": w.get("doi"), "title": w["title"],
                       "year": w["publication_year"], "cited_by": w["cited_by_count"],
                       "abstract": " ".join(pos[i] for i in sorted(pos)), "query": query})
    return papers


def merge_unique(result_lists: list) -> list[dict]:
    """Merge the searchers' lists, drop duplicates (same OpenAlex id) and failed searches."""
    seen, merged = set(), []
    for res in result_lists:
        if isinstance(res, dict) and "error" in res:
            continue
        for p in res:
            if p["id"] not in seen:
                seen.add(p["id"])
                merged.append(p)
    return merged


UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                    "fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * i for i, w in enumerate("_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()) if w != "_"}


def numbers_in(text: str) -> set[int]:
    """All whole numbers in a text, written as digits or as words ("Twenty-four" -> 24)."""
    found = {int(x) for x in re.findall(r"\b\d+\b", text.replace(",", ""))}
    words = re.findall(r"[a-z]+", text.lower().replace("-", " "))
    for i, w in enumerate(words):
        if w in TENS:
            nxt = words[i + 1] if i + 1 < len(words) else ""
            found.add(TENS[w] + (UNITS[nxt] if nxt in UNITS and UNITS[nxt] < 10 else 0))
            found.add(TENS[w])
        elif w in UNITS:
            found.add(UNITS[w])
    return found


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[‘’“”]", "'", s or "")).strip().lower()


def check_extraction(paper: dict, ex: dict) -> tuple[bool, str]:
    """The Checker. Code, not a model: it cannot be talked into agreeing."""
    if not isinstance(ex, dict) or "n_participants" not in ex:
        return False, "Return one JSON object with the keys n_participants, population, stimulus, evidence."
    n, ev = ex.get("n_participants"), ex.get("evidence")
    if n is None:
        return True, "no number reported"
    if not isinstance(n, int):
        return False, "n_participants must be an integer or null."
    if not ev or norm(ev) not in norm(paper["abstract"]):
        return False, ("Your evidence is not an exact copy of text in the abstract. Copy the fragment "
                       "character for character, or set n_participants and evidence to null.")
    if n not in numbers_in(ev):
        return False, f"Your evidence does not contain the number {n}. Quote the fragment that states it."
    return True, "evidence found in abstract and contains the number"


def extract_with_check(paper: dict, trace: Trace) -> dict:
    """Extractor + Checker as a small evaluate-optimize loop: one retry with the checker's feedback."""
    msg = f"Abstract:\n{paper['abstract']}"
    state = {}

    def generate(feedback):
        m = msg if not feedback else f"{msg}\n\nYour previous answer was rejected: {feedback}\nTry again."
        try:
            state["ex"] = EXTRACTOR(m, trace)
        except ValueError as e:
            state["ex"] = {"parse_error": str(e)}
        return state["ex"]

    def evaluate(ex):
        ok, why = check_extraction(paper, ex)
        trace.log("checker", "check", paper=paper["id"], ok=ok, why=why)
        return ok, why

    ex, ok, rounds = evaluate_optimize(generate, evaluate, max_rounds=2)
    return {**paper, **(ex if isinstance(ex, dict) else {}), "checked": ok, "rounds": rounds}


def analyse(rows: list[dict]) -> dict:
    """The Analyst: plain statistics, so every number in the report can be recomputed."""
    ns = [r["n_participants"] for r in rows if r.get("checked") and isinstance(r.get("n_participants"), int)]
    pops = Counter(r.get("population", "not stated") for r in rows if r.get("checked"))
    return {"studies_included": len(rows), "studies_with_checked_n": len(ns),
            "median_n": statistics.median(ns) if ns else None, "min_n": min(ns) if ns else None,
            "max_n": max(ns) if ns else None, "populations": dict(pops.most_common())}


def plot(rows: list[dict], path: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pts = [(r["year"], r["n_participants"], r.get("population", "")) for r in rows
           if r.get("checked") and isinstance(r.get("n_participants"), int)]
    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=150)
    pops = sorted({p for *_, p in pts})
    for k, pop in enumerate(pops):
        xs = [y for y, n, p in pts if p == pop]
        ys = [n for y, n, p in pts if p == pop]
        ax.scatter(xs, ys, s=36, label=pop, marker="osD^v<>"[k % 7])
    ax.set_xlabel("publication year")
    ax.set_ylabel("participants (checked)")
    ax.set_title("Sample sizes reported in the abstracts")
    ax.legend(fontsize=7, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def facts_for_writer(rows: list[dict], stats: dict) -> dict:
    studies = {f"W{i + 1}": {"title": r["title"], "year": r["year"], "n_participants": r.get("n_participants"),
                             "population": r.get("population"), "stimulus": r.get("stimulus")}
               for i, r in enumerate(rows) if r.get("checked")}
    return {"summary": stats, "studies": studies}


def check_paragraph(text: str, facts: dict) -> list[str]:
    """Code part of the Reviewer: numbers and citation keys must exist in the facts."""
    allowed_nums = numbers_in(json.dumps(facts))
    allowed_nums |= {int(float(v)) for v in re.findall(r"\d+\.\d+", json.dumps(facts))}
    problems = []
    for x in re.findall(r"\b\d+(?:\.\d+)?\b", text):
        if "." in x and float(x) in {float(v) for v in re.findall(r"\d+\.\d+", json.dumps(facts))}:
            continue
        if "." not in x and int(x) in allowed_nums:
            continue
        problems.append(f"The number {x} does not appear in the facts.")
    for key in set(re.findall(r"\[(W\d+)\]", text)):
        if key not in facts["studies"]:
            problems.append(f"The citation [{key}] is not a study in the facts.")
    if not re.search(r"\[W\d+\]", text):
        problems.append("Cite the studies by their keys, for example [W1].")
    return problems


# ============================================================================ the workflow
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--question", default=QUESTION)
    ap.add_argument("--yes", action="store_true", help="approve the paper list without asking")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    trace = Trace(OUT / "trace.jsonl")
    timings, t0 = {}, time.time()

    # 1-2  orchestrator-workers: the planner writes queries, searchers run them in parallel
    def planner(goal, tr):
        q = PLANNER(f"Research question: {goal}", tr)
        return [s for s in q if isinstance(s, str)][:3]

    queries, papers = orchestrate(planner, openalex, merge_unique, a.question, trace, a.workers)
    (OUT / "1_queries.json").write_text(json.dumps(queries, indent=1))
    (OUT / "2_papers.json").write_text(json.dumps(papers, indent=1, ensure_ascii=False))
    timings["plan+search"] = time.time() - t0

    # 3  human gate
    listing = "\n".join(f"  {p['year']}  {p['title'][:90]}" for p in papers)
    if not human_gate(f"{len(papers)} papers found for:\n  " + "\n  ".join(queries) + "\n\n" + listing, a.yes, trace):
        print("Stopped by the reviewer.")
        return

    # 4  router: only empirical studies go on
    t = time.time()
    labels = {}
    for p in papers:
        def classify(paper):
            word = ROUTER(f"Title: {paper['title']}\nAbstract: {paper['abstract']}", trace).lower()
            return next((w for w in ("empirical", "review", "method", "offtopic") if w in word), "offtopic")
        label, _ = route(classify, {}, p)
        labels[p["id"]] = label
    (OUT / "4_routes.json").write_text(json.dumps(labels, indent=1))
    empirical = [p for p in papers if labels[p["id"]] == "empirical"]
    timings["route"] = time.time() - t

    # 5-6  extractor + checker on every empirical paper (parallel map)
    t = time.time()
    rows = parallel_map(lambda p: extract_with_check(p, trace), empirical, a.workers)
    rows = [r for r in rows if "error" not in r or "id" in r]
    (OUT / "5_extractions.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    timings["extract+check"] = time.time() - t

    # 7  analyst
    stats = analyse(rows)
    plot(rows, OUT / "sample_sizes.png")
    with (OUT / "table.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "year", "n_participants", "population", "stimulus", "checked", "evidence", "title", "doi"])
        k = 0
        for r in rows:
            if r.get("checked"):
                k += 1
            w.writerow([f"W{k}" if r.get("checked") else "-", r["year"], r.get("n_participants"), r.get("population"),
                        r.get("stimulus"), r.get("checked"), r.get("evidence"), r["title"], r["doi"]])
    facts = facts_for_writer(rows, stats)
    (OUT / "7_facts.json").write_text(json.dumps(facts, indent=1, ensure_ascii=False))

    # 8-9  writer <-> reviewer (evaluator-optimizer, at most 3 rounds)
    t = time.time()
    facts_text = json.dumps(facts, ensure_ascii=False)

    def write(feedback):
        msg = f"Facts:\n{facts_text}\n\nQuestion the paragraph answers: {a.question}"
        if feedback:
            msg += "\n\nA reviewer rejected your previous paragraph. Fix these problems:\n- " + "\n- ".join(feedback)
        return WRITER(msg, trace)

    def review(text):
        problems = check_paragraph(text, facts)
        try:
            verdict = REVIEWER(f"Facts:\n{facts_text}\n\nParagraph:\n{text}", trace)
            problems += [p for p in verdict.get("problems", []) if isinstance(p, str)]
        except ValueError:
            pass
        return (not problems), problems

    paragraph, ok, rounds = evaluate_optimize(write, review, max_rounds=3, trace=trace)
    timings["write+review"] = time.time() - t

    # 10  report
    table = "\n".join(f"| {r['year']} | {r.get('n_participants')} | {r.get('population')} | {r.get('stimulus')} | "
                      f"{'yes' if r.get('checked') else 'no'} | {r['title'][:70]} |" for r in rows)
    report = (f"# Literature check\n\n**Question.** {a.question}\n\n**Search queries (planner).** "
              + "; ".join(f"`{q}`" for q in queries)
              + f"\n\n**Papers found:** {len(papers)}. **Routed as empirical:** {len(empirical)} "
              f"({dict(Counter(labels.values()))}).\n\n## Paragraph (writer, accepted by reviewer: {ok}, rounds: {rounds})\n\n"
              f"{paragraph}\n\n## Numbers (analyst)\n\n```json\n{json.dumps(stats, indent=1)}\n```\n\n"
              f"![sample sizes](sample_sizes.png)\n\n## Extraction table\n\n| year | N | population | stimulus | checked | title |\n"
              f"|---|---|---|---|---|---|\n{table}\n\nEvery row's evidence sentence is in `table.csv`; every model call is in `trace.jsonl`.\n")
    (OUT / "report.md").write_text(report)
    timings["total"] = time.time() - t0
    (OUT / "timings.json").write_text(json.dumps({k: round(v, 1) for k, v in timings.items()}, indent=1))
    print(report)
    print({k: round(v, 1) for k, v in timings.items()})


if __name__ == "__main__":
    main()
