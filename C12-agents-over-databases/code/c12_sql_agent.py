"""Course C12: an agent that answers questions from a database by writing SQL, and a one-shot baseline.

    one-shot   the schema goes in the prompt; the model writes one query; code runs it; the model reads
               the result and answers. No loop, no second chance.
    agent      tools: list_tables, describe_table (columns, NULL counts, distinct values), run_sql. The model can look
               at real values, see its errors, and try again.

Safety in code, not in the prompt:
    * the database is opened READ-ONLY (SQLite URI mode=ro), so INSERT, UPDATE, DELETE, DROP fail;
    * an authorizer allows only reading, so ATTACH (opening other files) and PRAGMA writes are refused;
    * results are capped at 50 rows; a progress handler stops queries that run too long.

    python c12_build_db.py first, then:
    python c12_sql_agent.py one-shot | agent      [claude]
"""
import json, sqlite3, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "C2-agent-loop" / "code"))
from mini_agent import Agent, Claude, LocalQwen, tool
from c12_tasks import DB, TASKS, check, gold

HERE = Path(__file__).resolve().parent
MAX_ROWS = 50


def connect():
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}

    def authorizer(action, a1, a2, dbname, source):
        return sqlite3.SQLITE_OK if action in allowed else sqlite3.SQLITE_DENY
    db.set_authorizer(authorizer)
    start = time.time()
    db.set_progress_handler(lambda: int(time.time() - start > 5), 10000)   # non-zero return aborts the query
    return db


def schema_text():
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    return "\n".join(r[0] for r in db.execute("SELECT sql FROM sqlite_master WHERE type='table'"))


@tool()
def list_tables() -> str:
    """List the tables in the lab database."""
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    return "\n".join(r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'"))


@tool()
def describe_table(table: str) -> str:
    """Show a table's columns (CREATE statement) and, for each column, how many values are NULL and
    up to 8 of its distinct values, so you can see the real codes before writing SQL.

    Args:
        table: table name from list_tables
    """
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    row = db.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()
    if not row:
        raise LookupError(f"no table {table!r}; use list_tables")
    cols = [c[1] for c in db.execute(f'PRAGMA table_info("{table}")')]
    n = db.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
    lines = [row[0], f"\n{n} rows. Per column: NULL count, then up to 8 distinct values:"]
    for c in cols:
        nulls = db.execute(f'SELECT COUNT(*) FROM "{table}" WHERE "{c}" IS NULL').fetchone()[0]
        vals = [r[0] for r in db.execute(f'SELECT DISTINCT "{c}" FROM "{table}" WHERE "{c}" IS NOT NULL LIMIT 8')]
        lines.append(f"  {c}: {nulls} NULL; values {vals}")
    return "\n".join(lines)


@tool()
def run_sql(query: str) -> str:
    """Run one read-only SQL query (SQLite dialect) and return up to 50 result rows as JSON lines.

    Args:
        query: a single SELECT statement
    """
    cur = connect().execute(query)
    cols = [c[0] for c in cur.description] if cur.description else []
    rows = cur.fetchmany(MAX_ROWS + 1)
    more = f"\n[more than {MAX_ROWS} rows; add LIMIT or aggregate]" if len(rows) > MAX_ROWS else ""
    return "\n".join(json.dumps(dict(zip(cols, r))) for r in rows[:MAX_ROWS]) + more or "(no rows)"


SYSTEM_AGENT = ("You answer questions about a lab database of EEG datasets and their participants. Use the tools: look at "
                "the tables and real example values before writing SQL, run queries, and fix them if they fail. Never "
                "guess numbers. Missing values are NULL. End with one line: ANSWER: <value>")
SYSTEM_ONESHOT = ("You translate a question into ONE SQLite SELECT query for this database. Missing values are NULL.\n\n"
                  "{schema}\n\nReply with the SQL only, no explanation, no code fences.")


def one_shot(model, question):
    calls = []
    r = model(SYSTEM_ONESHOT.format(schema=schema_text()), [{"role": "user", "content": question}], [])
    calls.append(r.usage)
    sql = r.text.strip().removeprefix("```sql").removeprefix("```").removesuffix("```").strip()
    try:
        result = run_sql.fn(sql)
    except Exception as e:
        result = f"Error: {type(e).__name__}: {e}"
    r2 = model("Answer the question from the query result. End with one line: ANSWER: <value>",
               [{"role": "user", "content": f"Question: {question}\nSQL: {sql}\nResult:\n{result}"}], [])
    calls.append(r2.usage)
    return r2.text, sql, calls


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "agent"
    use_claude = "claude" in sys.argv[2:]
    model = Claude() if use_claude else LocalQwen("Qwen/Qwen3-4B-Instruct-2507", max_new_tokens=400)
    tag = f"{mode}_{'claude' if use_claude else 'qwen3-4b'}"
    (HERE / "traces").mkdir(exist_ok=True)
    out = HERE / f"results_{tag}.jsonl"
    out.unlink(missing_ok=True)
    expected = gold()
    for n, ((q, _, kind, trap), exp) in enumerate(zip(TASKS, expected), 1):
        t0 = time.time()
        if mode == "one-shot":
            text, sql, usage = one_shot(model, q)
            extra = {"sql": sql}
        else:
            trace = HERE / "traces" / f"{tag}_task{n:02d}.jsonl"
            trace.unlink(missing_ok=True)
            agent = Agent(model, [list_tables, describe_table, run_sql], SYSTEM_AGENT, max_steps=8, trace_file=str(trace))
            text = agent.run(q, verbose=False)
            usage = [e["usage"] for e in agent.log if e["event"] == "model"]
            extra = {"sql": [e["arguments"].get("query") for e in agent.log if e["event"] == "tool" and e["name"] == "run_sql"]}
        final = text.split("ANSWER:")[-1].strip() if "ANSWER:" in text else text.strip()[-300:]
        rec = {"task": n, "ok": check(final, exp, kind), "answer": final[:200], "expected": exp, "model_calls": len(usage),
               "input_tokens": sum(u["input_tokens"] for u in usage), "seconds": round(time.time() - t0), **extra}
        print(json.dumps(rec, default=str), flush=True)
        with open(out, "a") as f:
            f.write(json.dumps(rec, default=str) + "\n")
