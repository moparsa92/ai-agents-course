"""A8: why the permission index is the heart of every business agent, in 80 lines.

Six documents from an imaginary research institute, each with the people allowed to read it.
A search that ignores permissions, a search that respects them, and the failure that permissions
can't prevent: a file shared with everyone by mistake.

    python permission_index.py
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DOCS = [
    {"id": "protocol-eeg-v3", "text": "EEG protocol version 3: 128 channels, 512 Hz, audiobook listening, two noise levels.",
     "readers": {"lab-auditory"}},
    {"id": "ethics-approval", "text": "Ethics approval for the EEG speech study: data stay on institute servers; no external processing.",
     "readers": {"lab-auditory", "ethics-office"}},
    {"id": "participant-list", "text": "Participant list with names, birth dates and session times for the EEG speech study.",
     "readers": {"pi-only"}},
    {"id": "grant-budget", "text": "Grant budget: salaries of each lab member, EEG cap purchase, participant payments.",
     "readers": {"pi-only", "finance"}},
    {"id": "salary-review", "text": "Salary review for all research staff, including the auditory EEG lab, with proposed raises.",
     "readers": {"everyone"}},          # the mistake: shared with the whole institute
    {"id": "seminar-notes", "text": "Seminar notes: cortical tracking of speech, temporal response functions, EEG in noise.",
     "readers": {"everyone"}},
]
USERS = {"student": {"lab-auditory", "everyone"}, "pi": {"lab-auditory", "pi-only", "everyone"},
         "visitor": {"everyone"}}

vec = TfidfVectorizer().fit([d["text"] for d in DOCS])
M = vec.transform([d["text"] for d in DOCS])


def search(query, user=None, k=3):
    scores = cosine_similarity(vec.transform([query]), M)[0]
    hits = sorted(range(len(DOCS)), key=lambda i: -scores[i])
    if user is not None:                       # the permission filter: applied BEFORE anything reaches a model
        hits = [i for i in hits if DOCS[i]["readers"] & USERS[user]]
    return [(DOCS[i]["id"], round(float(scores[i]), 2)) for i in hits[:k] if scores[i] > 0]


for q in ["EEG speech study participants", "salaries of the EEG lab"]:
    print(f"\nquery: {q!r}")
    print("  no permission filter     :", search(q))
    for u in USERS:
        print(f"  as {u:<9}              :", search(q, u))
