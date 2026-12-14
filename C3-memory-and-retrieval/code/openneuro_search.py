"""Course C3: a search engine over every OpenNeuro dataset README, built three ways.

    keyword search  BM25 over word counts (rank_bm25)
    dense search    cosine similarity of sentence embeddings (BAAI/bge-small-en-v1.5)
    hybrid          reciprocal rank fusion (RRF) of the two

Documents are split into overlapping chunks of 200 words; a dataset's score is the score of its
best chunk. First run: downloads the READMEs (about 2,600 datasets, a few minutes) and embeds
about 4,000 chunks (about 5 minutes on a laptop CPU). Later runs load everything from data/.
"""
import concurrent.futures as cf, json, re, urllib.parse, urllib.request
from pathlib import Path
import numpy as np

DATA = Path(__file__).resolve().parent / "data"
S3 = "https://s3.amazonaws.com/openneuro.org"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "   # what bge expects on queries


def download_corpus():
    """Fetch dataset_description.json and README for every dataset in OpenNeuro's public bucket."""
    out = DATA / "corpus_raw.jsonl"
    if out.exists():
        return
    DATA.mkdir(exist_ok=True)
    ids, token = [], None
    while True:                                         # S3 lists at most 1,000 prefixes per page
        url = f"{S3}?list-type=2&delimiter=/&max-keys=1000"
        if token:
            url += "&continuation-token=" + urllib.parse.quote(token)
        page = urllib.request.urlopen(url).read().decode()
        ids += re.findall(r"<Prefix>(ds\d+)/</Prefix>", page)
        m = re.search(r"<NextContinuationToken>([^<]*)", page)
        if not m:
            break
        token = m.group(1)

    def get(ds):
        rec = {"id": ds}
        for f in ["dataset_description.json", "README", "README.md"]:
            try:
                rec[f] = urllib.request.urlopen(f"{S3}/{ds}/{f}", timeout=20).read(60000).decode("utf-8", "replace")
                if f.startswith("README"):
                    break
            except Exception:
                pass
        return rec
    with cf.ThreadPoolExecutor(32) as ex, open(out, "w") as fo:
        for rec in ex.map(get, ids):
            fo.write(json.dumps(rec) + "\n")


def load_docs():
    """Datasets that have both a name and a README of at least 200 characters."""
    docs = []
    for line in open(DATA / "corpus_raw.jsonl"):
        r = json.loads(line)
        try:
            name = (json.loads(r.get("dataset_description.json", "{}")).get("Name") or "").strip()
        except Exception:
            name = ""
        text = (r.get("README") or r.get("README.md") or "").strip()
        if name and len(text) > 200:
            docs.append({"id": r["id"], "name": name, "text": text})
    return docs


def chunk(text, size=200, step=150):
    """Overlapping windows of `size` words, moving `step` words at a time (50 words of overlap)."""
    w = text.split()
    return [" ".join(w[i:i + size]) for i in range(0, max(1, len(w) - size + step), step)] or [text]


def tokens(s):
    return re.findall(r"[a-z0-9]+", s.lower())


class Index:
    def __init__(self, docs, texts=None, cache="E.npy"):
        from rank_bm25 import BM25Okapi
        from sentence_transformers import SentenceTransformer
        self.docs = docs
        texts = texts or [f"{d['name']}\n{d['text']}" for d in docs]
        self.cid, self.chunks = [], []
        for i, t in enumerate(texts):
            for c in chunk(t):
                self.cid.append(i)
                self.chunks.append(c)
        self.cid = np.array(self.cid)
        self.bm25 = BM25Okapi([tokens(c) for c in self.chunks])
        self.model = SentenceTransformer(EMBED_MODEL)
        path = DATA / cache
        if path.exists() and np.load(path).shape[0] == len(self.chunks):
            self.E = np.load(path)
        else:
            self.E = self.model.encode(self.chunks, batch_size=64, normalize_embeddings=True, show_progress_bar=True)
            np.save(path, self.E)

    def _per_doc(self, chunk_scores):
        s = np.full(len(self.docs), -1e9)
        np.maximum.at(s, self.cid, chunk_scores)        # a dataset scores as well as its best chunk
        return s

    def keyword(self, query):
        return self._per_doc(self.bm25.get_scores(tokens(query)))

    def dense(self, query):
        q = self.model.encode(QUERY_PREFIX + query, normalize_embeddings=True)
        return self._per_doc(self.E @ q)

    @staticmethod
    def rrf(*score_arrays, k=60):
        """Reciprocal rank fusion: each list adds 1/(k + rank). Only ranks matter, not raw scores."""
        total = np.zeros(len(score_arrays[0]))
        for s in score_arrays:
            ranks = np.empty(len(s))
            ranks[np.argsort(-s)] = np.arange(1, len(s) + 1)
            total += 1.0 / (k + ranks)
        return total

    def hybrid(self, query):
        return self.rrf(self.keyword(query), self.dense(query))

    def search(self, query, method="hybrid", k=10):
        s = getattr(self, method)(query)
        return [self.docs[i] for i in np.argsort(-s)[:k]]
