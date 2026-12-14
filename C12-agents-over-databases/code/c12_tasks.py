"""Twelve questions about lab.db, each with the SQL that answers it correctly (the "gold" query).
Agents are graded on the RESULT of their answer, not on whether their SQL looks like ours:
many different queries are correct. Several questions contain a trap that real lab data has."""
import re, sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent / "data" / "lab.db"

TASKS = [  # (question, gold SQL, kind of answer, trap)
    ("How many participants are there in total, across all datasets?",
     "SELECT COUNT(*) FROM participants", "number", ""),
    ("How many female participants are there in total?",
     "SELECT COUNT(*) FROM participants WHERE sex = 'F'", "number", ""),
    ("What is the mean age of the participants of ds004279? One decimal.",
     "SELECT ROUND(AVG(age), 1) FROM participants WHERE dataset_id = 'ds004279'", "number", ""),
    ("Which dataset has the highest EEG sampling rate? Give its id.",
     "SELECT dataset_id FROM datasets ORDER BY sampling_rate_hz DESC LIMIT 1", "text", ""),
    ("How many datasets have more than 60 EEG channels?",
     "SELECT COUNT(*) FROM datasets WHERE eeg_channels > 60", "number", ""),
    ("How many participants are left-handed?",
     "SELECT COUNT(*) FROM participants WHERE handedness = 'L'", "number", "codes differ per dataset (R, right, L, left); fixed in the build step"),
    ("How many participants have no recorded age?",
     "SELECT COUNT(*) FROM participants WHERE age IS NULL", "number", "missing values are NULL; = NULL never matches"),
    ("How many participants are there in the inner-speech datasets (task mentions inner speech)?",
     "SELECT COUNT(*) FROM participants JOIN datasets USING (dataset_id) WHERE task LIKE '%inner%'", "number", "needs a join"),
    ("Among participants whose sex is recorded, what percentage are female? One decimal.",
     "SELECT ROUND(100.0 * SUM(sex = 'F') / COUNT(sex), 1) FROM participants", "number",
     "denominator excludes unknown sex; integer division"),
    ("What is the age of the youngest participant, and which dataset is that participant in?",
     "SELECT MIN(age), dataset_id FROM participants WHERE age IS NOT NULL", "pair", ""),
    ("What is the mean age over all participants whose age is known (each participant counts once)? One decimal.",
     "SELECT ROUND(AVG(age), 1) FROM participants", "number", "mean of dataset means is wrong"),
    ("Which dataset has no participant with recorded sex? Give its id.",
     "SELECT dataset_id FROM participants GROUP BY dataset_id HAVING COUNT(sex) = 0", "text", "NULL counting"),
]


def gold():
    db = sqlite3.connect(DB)
    out = []
    for q, sql, kind, _ in TASKS:
        rows = db.execute(sql).fetchall()
        out.append(rows[0] if kind == "pair" else rows[0][0])
    return out


def check(answer: str, expected, kind: str) -> bool:
    nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", answer.replace(",", ""))]
    if kind == "number":
        return any(abs(n - float(expected)) <= 0.051 for n in nums)
    if kind == "text":
        return str(expected).lower() in answer.lower()
    if kind == "pair":
        return any(abs(n - float(expected[0])) <= 0.051 for n in nums) and str(expected[1]).lower() in answer.lower()


if __name__ == "__main__":
    db = sqlite3.connect(DB)
    for (q, sql, kind, trap), g in zip(TASKS, gold()):
        print(f"{g!s:>22}   {q}" + (f"   [trap: {trap}]" if trap else ""))
    youngest = db.execute("SELECT MIN(age) FROM participants").fetchone()[0]
    print("participants with the minimum age:", db.execute("SELECT dataset_id, participant_id FROM participants WHERE age = ?", (youngest,)).fetchall())
    print("mean of dataset means:", db.execute("SELECT ROUND(AVG(m),1) FROM (SELECT AVG(age) m FROM participants GROUP BY dataset_id)").fetchone()[0])
