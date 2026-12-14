"""Check the references in a research-agent report against Crossref.

Each line of the input file is one claimed reference, written the way the report
gives it:   first author | year | journal | anything else you know (title words, topic)

For every line the script asks Crossref for the best matches and reports:
  FOUND     first author, year and journal all match a real record
  CHECK     a record by that author in that journal exists, but the year differs
            (often online-first vs. print year, sometimes a wrong paper)
  MISMATCH  the best record has a different author or journal
  NOT FOUND nothing came back

Crossref only tells you that a paper exists. It cannot tell you that the paper
says what the report claims. That part you still do by reading.

Usage:  python check_refs.py refs.txt  [--mailto you@university.edu]
Crossref asks polite clients to give a contact address; it is optional.
"""
import argparse, json, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request

API = "https://api.crossref.org/works"


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    return "".join(c for c in s.lower() if c.isalnum())


def journal_match(claimed, record_journals):
    c = norm(claimed)
    for j in record_journals:
        j = norm(j)
        if c and j and (c in j or j in c):
            return True
    # common abbreviations: "Cereb Cortex" -> cerebcortex is inside cerebralcortex? no, so compare initials
    words = [w for w in claimed.replace(".", " ").split() if w]
    for j in record_journals:
        jw = j.replace(".", " ").split()
        if len(words) == len(jw) and all(b.lower().startswith(a.lower()) for a, b in zip(words, jw)):
            return True
    return False


def lookup(author, year, journal, extra, mailto=None, rows=5):
    q = f"{author} {journal} {extra}".strip()
    params = {"query.bibliographic": q, "rows": rows,
              "select": "DOI,title,author,container-title,issued,published-print,published-online"}
    if mailto:
        params["mailto"] = mailto
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "check_refs/1.0 (course script)"})
    for attempt in range(5):                      # Crossref answers 429 when you go too fast
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)["message"]["items"]
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise
            wait = float(e.headers.get("Retry-After") or 2 ** (attempt + 1))
            time.sleep(wait)


def years(item):
    ys = set()
    for key in ("issued", "published-print", "published-online"):
        parts = (item.get(key) or {}).get("date-parts") or [[None]]
        if parts[0][0]:
            ys.add(parts[0][0])
    return ys


def check(line, mailto=None):
    parts = [p.strip() for p in line.split("|")]
    author, year, journal = parts[0], int(parts[1]), parts[2]
    extra = parts[3] if len(parts) > 3 else ""
    items = lookup(author, year, journal, extra, mailto)
    if not items:
        return "NOT FOUND", None
    best = None
    for it in items:
        fam = norm((it.get("author") or [{}])[0].get("family", ""))
        if fam == norm(author.split()[0]) and journal_match(journal, it.get("container-title") or []):
            if year in years(it):
                return "FOUND", it
            best = best or it
    if best:
        return "CHECK", best
    return "MISMATCH", items[0]


def describe(it):
    if not it:
        return ""
    fam = (it.get("author") or [{}])[0].get("family", "?")
    yr = sorted(years(it))
    jn = (it.get("container-title") or ["?"])[0]
    return f"{fam} {yr} {jn}: {it['title'][0][:90]}  doi:{it['DOI']}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("refs")
    ap.add_argument("--mailto")
    a = ap.parse_args()
    counts = {}
    for line in open(a.refs, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        verdict, item = check(line, a.mailto)
        counts[verdict] = counts.get(verdict, 0) + 1
        print(f"{verdict:9s} {line}")
        if item:
            print(f"          -> {describe(item)}")
        time.sleep(2)   # be polite to a free service
    print("\n" + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())))
