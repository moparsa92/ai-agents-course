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
    "Every query must contain the word EEG and the word speech, so that off-topic fields are not found. "
    'Return only a JSON list of 3 strings, for example ["a b c d", "e f g h", "i j k l"].'))

ROUTER = Agent("router", max_tokens=60, fmt="json", brief=(
    "You sort scientific abstracts. Answer three yes/no questions about the abstract and return only JSON:\n"
    '{"eeg_or_meg": true if the study recorded EEG or MEG, else false,\n'
    ' "new_participants": true if it reports data from its own human participants, else false,\n'
    ' "speech_or_sound": true if the stimuli were speech or other sounds, else false}'))

NEURO_WORDS = re.compile(r"\b(EEG|MEG|electroencephalogra\w*|magnetoencephalogra\w*)\b", re.I)


def route_paper(paper: dict, trace: Trace) -> str:
    """Routing in two stages: a free code rule first, then three narrow yes/no questions to the model.
    The label is computed by code from the answers, never written by the model."""
    if not NEURO_WORDS.search(paper["title"] + " " + paper["abstract"]):
        trace.log("router-rule", "route", paper=paper["id"], label="offtopic", why="no EEG/MEG word")
        return "offtopic"
    try:
        a = ROUTER(f"Title: {paper['title']}\nAbstract: {paper['abstract']}", trace)
    except ValueError:
        return "offtopic"
    if not a.get("eeg_or_meg") or not a.get("speech_or_sound"):
        return "offtopic"
    return "empirical" if a.get("new_participants") else "review-or-method"


EXTRACTOR = Agent("extractor", max_tokens=160, fmt="json", brief=(
    "You extract facts from one abstract of an EEG study. Return one JSON object with these keys:\n"
    '  "n_participants": the number of participants as an integer, or null if the abstract does not state it\n'
    '  "population": one of "normal-hearing adults", "older adults", "hearing-impaired", "children", '
    '"clinical (other)", "mixed", "not stated" (use "not stated" unless the abstract describes the participants)\n'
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

REVIEWER = Agent("reviewer", max_tokens=500, fmt="json", brief=(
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
    fig, ax = plt.subplots(figsize=(7.6, 3.6), dpi=150)
    pops = sorted({p for *_, p in pts})
    for k, pop in enumerate(pops):
        xs = [y for y, n, p in pts if p == pop]
        ys = [n for y, n, p in pts if p == pop]
        ax.scatter(xs, ys, s=36, label=pop, marker="osD^v<>"[k % 7])
    ax.set_xlabel("publication year")
    ax.set_ylabel("participants (checked)")
    ax.set_title("Sample sizes reported in the abstracts")
    ax.legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1.0), title="population", title_fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def key_of(i: int, row: dict) -> str:
    """One citation key per row, used everywhere (facts, table, report): W + its row number.
    Rows that failed the check keep their number but get no key, so they cannot be cited."""
    return f"W{i + 1}" if row.get("checked") else "-"


def facts_for_writer(rows: list[dict], stats: dict) -> dict:
    studies = {key_of(i, r): {"title": r["title"], "year": r["year"], "n_participants": r.get("n_participants"),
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
    cited = [k for group in re.findall(r"\[(W\d+(?:\s*[,;]\s*W\d+)*)\]", text) for k in re.split(r"\s*[,;]\s*", group)]
    for key in sorted(set(cited)):
        if key not in facts["studies"]:
            problems.append(f"The citation [{key}] is not a study in the facts.")
    if not cited:
        problems.append("Cite the studies by their keys, for example [W1].")
    return problems


# ============================================================================ the workflow
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--question", default=QUESTION)
    ap.add_argument("--yes", action="store_true", help="approve the paper list without asking")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", default=str(OUT), help="folder for the outputs (default: out/)")
    ap.add_argument("--resume", action="store_true", help="reuse the saved output of every step that already finished")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    trace = Trace(out / ("trace_resume.jsonl" if a.resume else "trace.jsonl"))
    timings, t0 = {}, time.time()

    # 1-2  orchestrator-workers: the planner writes queries, searchers run them in parallel
    def planner(goal, tr):
        q = PLANNER(f"Research question: {goal}", tr)
        return [s for s in q if isinstance(s, str)][:3]

    def saved(name):                       # checkpointing: a finished step is not run again with --resume
        f = out / name
        return json.loads(f.read_text()) if a.resume and f.exists() else None

    if saved("2_papers.json") is not None:
        queries, papers = saved("1_queries.json"), saved("2_papers.json")
        trace.log("orchestrator", "resume", stage="plan+search")
    else:
        queries, papers = orchestrate(planner, openalex, merge_unique, a.question, trace, a.workers)
    (out / "1_queries.json").write_text(json.dumps(queries, indent=1))
    (out / "2_papers.json").write_text(json.dumps(papers, indent=1, ensure_ascii=False))
    timings["plan+search"] = time.time() - t0

    # 3  human gate
    listing = "\n".join(f"  {p['year']}  {p['title'][:90]}" for p in papers)
    if not human_gate(f"{len(papers)} papers found for:\n  " + "\n  ".join(queries) + "\n\n" + listing, a.yes, trace):
        print("Stopped by the reviewer.")
        return

    # 4  router: only empirical studies go on
    t = time.time()
    labels = saved("4_routes.json") or {}
    for p in papers:
        if p["id"] not in labels:
            label, _ = route(lambda paper: route_paper(paper, trace), {}, p)
            labels[p["id"]] = label
    (out / "4_routes.json").write_text(json.dumps(labels, indent=1))
    empirical = [p for p in papers if labels[p["id"]] == "empirical"]
    timings["route"] = time.time() - t

    # 5-6  extractor + checker on every empirical paper (parallel map)
    t = time.time()
    rows = saved("5_extractions.json") or parallel_map(lambda p: extract_with_check(p, trace), empirical, a.workers)
    rows = [r for r in rows if "error" not in r or "id" in r]
    (out / "5_extractions.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    timings["extract+check"] = time.time() - t

    # 7  analyst
    stats = analyse(rows)
    plot(rows, out / "sample_sizes.png")
    with (out / "table.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "year", "n_participants", "population", "stimulus", "checked", "evidence", "title", "doi"])
        for i, r in enumerate(rows):
            w.writerow([key_of(i, r), r["year"], r.get("n_participants"), r.get("population"),
                        r.get("stimulus"), r.get("checked"), r.get("evidence"), r["title"], r["doi"]])
    facts = facts_for_writer(rows, stats)
    (out / "7_facts.json").write_text(json.dumps(facts, indent=1, ensure_ascii=False))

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
        except ValueError:                       # no parsable JSON (for example cut off by max_tokens)
            verdict = {"problems": ["The reviewer's answer could not be read; review again."]}
        if isinstance(verdict, list):            # a model may return the list without the wrapper
            verdict = {"problems": verdict}
        if not isinstance(verdict, dict):
            verdict = {"problems": [f"Unexpected reviewer output: {str(verdict)[:200]}"]}
        problems += [p for p in verdict.get("problems", []) if isinstance(p, str)]
        return (not problems), problems

    paragraph, ok, rounds = evaluate_optimize(write, review, max_rounds=3, trace=trace)
    timings["write+review"] = time.time() - t

    # 10  report
    table = "\n".join(f"| {key_of(i, r)} | {r['year']} | {r.get('n_participants')} | {r.get('population')} | {r.get('stimulus')} | "
                      f"{'yes' if r.get('checked') else 'no'} | {r['title'][:70]} |" for i, r in enumerate(rows))
    report = (f"# Literature check\n\n**Question.** {a.question}\n\n**Search queries (planner).** "
              + "; ".join(f"`{q}`" for q in queries)
              + f"\n\n**Papers found:** {len(papers)}. **Routed as empirical:** {len(empirical)} "
              f"({dict(Counter(labels.values()))}).\n\n## Paragraph (writer, accepted by reviewer: {ok}, rounds: {rounds})\n\n"
              f"{paragraph}\n\n## Numbers (analyst)\n\n```json\n{json.dumps(stats, indent=1)}\n```\n\n"
              f"![sample sizes](sample_sizes.png)\n\n## Extraction table\n\n| key | year | N | population | stimulus | checked | title |\n"
              f"|---|---|---|---|---|---|---|\n{table}\n\nEvery row's evidence sentence is in `table.csv`; every model call is in `trace.jsonl`.\n")
    (out / "report.md").write_text(report)
    timings["total"] = time.time() - t0
    (out / "timings.json").write_text(json.dumps({k: round(v, 1) for k, v in timings.items()}, indent=1))
    print(report)
    print({k: round(v, 1) for k, v in timings.items()})


if __name__ == "__main__":
    main()
