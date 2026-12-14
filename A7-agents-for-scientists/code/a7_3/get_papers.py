"""A7.3: fetch the 40 most relevant OpenAlex articles with abstracts for one search, and rebuild
each abstract from OpenAlex's inverted index. papers.json in this folder is the saved result,
so the lesson's numbers can be reproduced even if the search ranking changes later."""
import json
import urllib.parse
import urllib.request
from pathlib import Path

QUERY = "EEG temporal response function speech envelope"
url = ("https://api.openalex.org/works?" + urllib.parse.urlencode({
    "search": QUERY, "filter": "has_abstract:true,type:article", "per_page": 40,
    "sort": "relevance_score:desc",
    "select": "id,doi,title,publication_year,abstract_inverted_index,cited_by_count"}))
results = json.load(urllib.request.urlopen(url))["results"]
papers = []
for i, w in enumerate(results, 1):
    words = sorted((p, word) for word, ps in w["abstract_inverted_index"].items() for p in ps)
    papers.append({"key": f"P{i:02d}", "id": w["id"].split("/")[-1], "doi": w["doi"], "title": w["title"],
                   "year": w["publication_year"], "abstract": " ".join(word for _, word in words)})
out = Path(__file__).resolve().parent / ("papers_new.json" if (Path(__file__).resolve().parent / "papers.json").exists() else "papers.json")
out.write_text(json.dumps(papers, indent=1))
print(f"{len(papers)} papers -> {out.name}")
