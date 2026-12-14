"""Figure for Course C12: an agent over a database."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
s = S(1600, 860)
s.t(60, 64, "An agent over a database", 32, 800, "#0f172a")
s.t(60, 98, "Clean the data in code, let the model see real values, and make writing impossible.", 17, 400, "#475569")
s.rect(60, 150, 330, 330, SLT_L, SLT, 2, 14)
s.t(82, 188, "5 participants.tsv files", 19, 800, SLT)
for j, l in enumerate(["sex: F / M", "sex: female / male", "gender: F / M", "hand: R    handedness: left", "age: n/a"]):
    s.t(82, 230 + j * 36, l, 15.5, 400, "#1e293b")
s.t(82, 430, "c12_build_db.py harmonises", 15.5, 700, GRN)
s.t(82, 456, "→ F/M, R/L, NULL", 15.5, 700, GRN)
s.arrow("M390 315 H452")
s.rect(460, 150, 330, 330, BLUE_L, BLUE, 2, 14)
s.t(482, 188, "lab.db (SQLite)", 19, 800, BLUE)
for j, l in enumerate(["datasets (5 rows)", "participants (107 rows)", "", "opened read-only", "authorizer: reading only", "5 s query timeout", "max 50 rows back"]):
    s.t(482, 230 + j * 34, l, 15.5, 400 if j < 3 else 700, "#1e293b")
s.rect(880, 150, 660, 330, VIO_L, VIO, 2, 14)
s.t(902, 188, "Agent loop", 19, 800, VIO)
steps = [("list_tables", "what is there?"), ("describe_table", "columns, NULL counts, real values"),
         ("run_sql", "SELECT ...; see errors, fix, rerun"), ("answer", "the number + the query used")]
for j, (a, b) in enumerate(steps):
    y = 212 + j * 64
    s.rect(902, y, 616, 50, "#ffffff", VIO, 1.5, 8)
    s.t(920, y + 32, a, 16, 700, VIO)
    s.t(1110, y + 32, b, 15.5, 400, "#1e293b")
s.arrow("M872 315 H798")
s.t(800, 300, "SQL", 14, 700, "#475569")
s.rect(60, 520, 1480, 300, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(84, 560, "Traps real lab data sets for text-to-SQL", 19, 800, "#0f172a")
traps = [("age = NULL", "never true; use age IS NULL"), ("COUNT(*) as denominator", "includes unknown sex; use COUNT(sex)"),
         ("SUM over all-NULL rows", "gives NULL, not 0"), ("mean of dataset means", "24.9, but the participant mean is 22.5"),
         ("sex = 'female'", "0 rows on harmonised data; the code is 'F'"), ("'inner speech' datasets", "is 'silent speech' included? a human decision")]
for j, (a, b) in enumerate(traps):
    x, y = 84 + (j % 2) * 740, 604 + (j // 2) * 64
    s.rect(x, y, 700, 50, RED_L, RED, 1.2, 8)
    s.t(x + 16, y + 32, a, 15.5, 700, RED)
    s.t(x + 290, y + 32, b, 15, 400, "#1e293b")
s.save(out + "/sql-agent")
