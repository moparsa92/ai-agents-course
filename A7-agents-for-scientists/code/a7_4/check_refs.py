"""A7.4 part 2: check every reference against Crossref, the registry behind DOIs.

A DOI that resolves is not enough: a one-digit typo can point to a real but unrelated paper.
So for each reference the script fetches the record and compares title, first author and year.
Online-first and print years often differ by one; both are accepted.

    python check_refs.py manuscript.md
"""
import json, re, sys, time, difflib, unicodedata, urllib.request, urllib.error

UA = {"User-Agent": "ai-agents-course reference checker (mailto omitted)"}


def crossref(doi):
    for attempt in range(4):
        try:
            req = urllib.request.Request(f"https://api.crossref.org/works/{doi}", headers=UA)
            return json.load(urllib.request.urlopen(req, timeout=30))["message"]
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (attempt + 1))          # 429 or 5xx: wait and retry
    raise RuntimeError(f"Crossref did not answer for {doi}")


def letters(s):
    """Compare names on letters only: Crossref may use other spaces, accents or apostrophes."""
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s.lower() if c.isalpha())


def years(m):
    ys = set()
    for k in ("published-online", "published-print", "issued", "published"):
        if k in m:
            ys.add(m[k]["date-parts"][0][0])
    return ys


def check(text):
    refs = re.findall(r"^\d+\.\s+(.*)$", text.split("## References")[1], re.M)
    out = []
    for ref in refs:
        first = ref.split(",")[0].strip()
        year = int(re.search(r"\((\d{4})\)", ref).group(1))
        title = re.search(r"\(\d{4}\)\.\s+(.*?)\.\s", ref).group(1)
        doi = re.search(r"doi:(\S+)", ref).group(1).rstrip(".")
        m = crossref(doi)
        time.sleep(1)
        if m is None:
            out.append((first, year, doi, "DOI NOT FOUND", "the DOI is not registered; the reference may not exist"))
            continue
        sim = difflib.SequenceMatcher(None, title.lower(), m["title"][0].lower()).ratio()
        fam = m.get("author", [{}])[0].get("family", "")
        problems = []
        if sim < 0.8:
            problems.append(f"title does not match: the DOI belongs to '{m['title'][0][:70]}' by {fam}")
        elif letters(fam) != letters(first):
            problems.append(f"first author is {fam}, not {first}")
        if sim >= 0.8 and year not in years(m):
            problems.append(f"year {year} is not a publication year of this paper ({sorted(years(m))})")
        note = f"years on record {sorted(years(m))}" if not problems else "; ".join(problems)
        out.append((first, year, doi, "ok" if not problems else "PROBLEM", note))
    return out


if __name__ == "__main__":
    text = open(sys.argv[1] if len(sys.argv) > 1 else "manuscript.md", encoding="utf-8").read()
    for first, year, doi, verdict, note in check(text):
        print(f"{first} ({year}) {doi}\n    {verdict}: {note}")
