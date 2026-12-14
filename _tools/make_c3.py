"""Figures for Course C3: where an agent's memory lives, and the retrieval pipeline with measured results."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]

def box(s, x, y, w, h, title, lines, col, light, ts=19, ls=15):
    s.rect(x, y, w, h, light, col, 2, 14)
    s.t(x + 20, y + 34, title, ts, 800, col)
    for i, l in enumerate(lines):
        s.t(x + 20, y + 62 + i * 23, l, ls, 400, "#1e293b")

# ---------------------------------------------------------------- 1. memory map
s = S(1600, 760)
s.t(60, 64, "Where an agent's memory lives", 32, 800, "#0f172a")
s.t(60, 98, "The model sees only the context window. Everything else reaches it because your code copies it in.", 17, 400, "#475569")
box(s, 60, 150, 430, 330, "Weights (B4)", ["what the model learned in training", "fixed after training; changed only", "by fine-tuning (B6)", "", "+ general knowledge, language, skills", "− no private data, nothing recent,", "   can be confidently wrong", "   about specifics"], VIO, VIO_L)
box(s, 585, 150, 430, 330, "Context window (C3.1)", ["system prompt, tools, task", "conversation and tool results", "of THIS run", "", "+ exact, visible, current", "− costs tokens on every call", "− forgotten when the run ends", "− too long: slower, vaguer"], BLUE, BLUE_L)
box(s, 1110, 150, 430, 330, "External store (C3.2, C3.3)", ["files, notes, databases,", "a search index over documents", "", "+ unlimited, persistent, editable,", "   citable", "− the model sees only what", "   retrieval brings back"], TEAL, TEAL_L)
s.arrow("M1105 300 H1025")
s.t(1032, 286, "retrieve", 15, 700, TEAL)
s.arrow("M1025 360 H1105", dash=True)
s.t(1034, 388, "write", 15, 700, TEAL)
s.arrow("M495 315 H575", dash=True)
s.t(498, 300, "shapes how", 14, 600, VIO)
s.t(498, 340, "it reads", 14, 600, VIO)
s.rect(60, 520, 1480, 200, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(84, 558, "Common names for the same ideas", 19, 800, "#0f172a")
rows = [("short-term / working memory", "the context window of the current run"),
        ("long-term memory", "an external store that survives the run: CLAUDE.md, a notes file, a vector database"),
        ("RAG (retrieval-augmented generation)", "search the store, put the best passages in the context, then generate"),
        ("compaction / summarisation", "replace old context by a shorter text written by the model"),
        ("episodic vs semantic memory", "records of what happened (traces, notes) vs facts and documents")]
for i, (a, b) in enumerate(rows):
    s.t(84, 592 + i * 25, a, 15, 700, "#334155")
    s.t(470, 592 + i * 25, b, 15, 400, "#1e293b")
s.save(f"{out}/memory-map")

# ---------------------------------------------------------------- 2. retrieval pipeline + results
s = S(1600, 980)
s.t(60, 64, "Retrieval, measured on 1,548 OpenNeuro dataset READMEs", 32, 800, "#0f172a")
s.t(60, 98, "Two ways to score a document for a query, and a simple way to combine them. All numbers are from c3_02_search_eval.py.", 17, 400, "#475569")
box(s, 60, 140, 300, 190, "Index once", ["split each README into", "200-word chunks with", "50 words of overlap", "→ 4,174 chunks"], SLT, SLT_L)
box(s, 440, 130, 470, 120, "Keyword: BM25", ["counts shared words, rare words weigh more", "fast, exact, no model; blind to synonyms"], AMB, AMB_L, 18, 14.5)
box(s, 440, 270, 470, 120, "Dense: embeddings", ["bge-small: 384 numbers per chunk; cosine", "finds meaning; can miss exact names, IDs"], VIO, VIO_L, 18, 14.5)
box(s, 990, 190, 270, 150, "Fuse: RRF", ["score = Σ 1/(60 + rank)", "uses ranks only, so", "scales don't matter"], BLUE, BLUE_L, 18, 14.5)
box(s, 1330, 190, 210, 150, "Top k", ["best chunk per", "dataset; top 8", "go to the agent"], GRN, GRN_L, 18, 14.5)
s.arrow("M360 205 H430"); s.arrow("M360 290 H430")
s.arrow("M910 190 H950 V250 H980"); s.arrow("M910 330 H950 V280 H980")
s.arrow("M1260 265 H1320")

def bars(x0, y0, title, sub, rows, maxv):
    s.t(x0, y0, title, 19, 800, "#0f172a")
    s.t(x0, y0 + 26, sub, 14.5, 400, "#475569")
    for i, (lab, v, col) in enumerate(rows):
        y = y0 + 50 + i * 52
        s.t(x0, y + 26, lab, 15.5, 700, "#334155")
        w = 430 * v / maxv
        s.rect(x0 + 190, y + 6, w, 30, col, "none", 0, 6)
        s.t(x0 + 200 + w, y + 28, f"{v:.0%}" if v <= 1 else str(v), 15.5, 700, "#1e293b")

bars(60, 450, "A. Title lookup (1,548 queries)", "query = a dataset's title; found at rank 1", [("keyword (BM25)", .548, AMB), ("dense", .454, VIO), ("hybrid (RRF)", .493, BLUE)], 1.0)
bars(860, 450, "B. Researcher questions (5 questions, 37 labels)", "relevant datasets in the top 10", [("keyword (BM25)", 20/37, AMB), ("dense", 19/37, VIO), ("hybrid (RRF)", 23/37, BLUE), ("LLM rewrite + hybrid", 18/37, RED)], 1.0)
s.rect(60, 800, 1480, 150, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(84, 836, "What the numbers say", 19, 800, "#0f172a")
for i, l in enumerate(["Titles share rare, exact words with their README, so keyword search wins A. Plain-language questions need meaning as well, so hybrid wins B.",
                       "Rewriting the question with a 4B model made B worse: it added terms nobody asked for (fMRI, oddball, MEG) that pulled in wrong datasets.",
                       "No method put more than 2 of 13 inner-speech datasets in its top 10: the question says 'imagine speaking', the READMEs say 'inner', 'covert' or 'imagined speech'."]):
    s.t(84, 868 + i * 25, l, 15, 400, "#1e293b")
s.save(f"{out}/retrieval")
