# C12.1 Agents that query databases: text-to-SQL, done carefully

## In plain words

Much of the data in a lab or a company does not live in files an agent can read. It lives in a **database**: participant records, session logs, recruitment, inventories, sales. The people who need answers often cannot write SQL. An agent that turns a question in plain language into a database query, runs it, and explains the result is one of the most requested agent applications in industry. It is usually called **text-to-SQL** or "talk to your data".

It is also one of the easiest to get subtly wrong. A query that runs without error and returns a number is not necessarily the right number. This course is about building one that is right more often, and about knowing when it is not.

![An agent over a database](../figures/sql-agent.png)

## How it works inside

### SQL in five minutes

A relational database stores **tables**. Each table has named **columns** and many **rows**. The lab database in this course has two tables, built from five real OpenNeuro EEG datasets:

```
datasets(dataset_id, title, n_participants, sampling_rate_hz, eeg_channels, task)
participants(dataset_id, participant_id, age, sex, handedness)
```

**SQL** (Structured Query Language) asks questions of tables. Almost everything an agent needs is in one statement:

```sql
SELECT   d.task, COUNT(*) AS n, ROUND(AVG(p.age), 1) AS mean_age   -- what to return
FROM     participants AS p                                           -- which table
JOIN     datasets AS d ON d.dataset_id = p.dataset_id                -- combine with another table
WHERE    p.sex = 'F'                                                 -- keep only some rows
GROUP BY d.task                                                      -- one result row per group
ORDER BY n DESC                                                      -- sort
LIMIT    10;                                                         -- at most 10 rows
```

One more concept matters more than any other for research data: **NULL**, SQL's "unknown". Missing ages, unrecorded sex, a channel count nobody wrote down. NULL behaves in ways that surprise people and language models alike:

| Expression | Result | Why it matters |
|---|---|---|
| `age = NULL` | never true, even for missing ages | use `age IS NULL` |
| `COUNT(*)` vs `COUNT(sex)` | all rows vs rows where sex is known | percentages need the right denominator |
| `AVG(age)` | average of known ages only; NULLs are skipped | usually what you want, but say so |
| `SUM(sex = 'F')` over a dataset with no recorded sex | NULL, not 0 | totals can silently vanish |

### Three ways to build it

| Design | How it works | Good | Weak |
|---|---|---|---|
| **One-shot** | put the schema in the prompt; the model writes one query; code runs it; the model explains the result | fast, cheap, easy to log | no second chance; the model never sees the real values |
| **Agent** | tools to list tables, inspect columns and values, run queries; the model iterates | can look before it writes, can fix its own errors | more calls; can wander |
| **Semantic layer** | humans define the metrics once ("active participant", "completion rate") as named, tested queries; the model picks and combines them | consistent definitions, auditable | someone has to build and maintain the layer |

Companies with serious data needs end up with the third, because the hard part of a data question is rarely the SQL. It is the **definition**: Does "participants" include the ones who withdrew? Is "silent speech" the same as "inner speech"? Those decisions belong to people, written down once, not re-guessed by a model on every question.

### Schema linking: the step that fails most

Before writing SQL, the model must map the words of the question to the columns and values of the database. "Female" must become `sex = 'F'`, not `sex = 'female'` and not `gender = 'F'`. "Left-handed" must become `handedness = 'L'`. This step is called **schema linking**, and it is where most text-to-SQL errors happen in benchmarks and in practice.

The cure is to let the model **see real values**. The `describe_table` tool in this course returns each column's NULL count and its distinct values:

```
107 rows. Per column: NULL count, then up to 8 distinct values:
  dataset_id: 0 NULL; values ['ds004279', 'ds004408', 'ds006033', 'ds008809', 'ds008895']
  age: 35 NULL; values [23.0, 19.0, 25.0, 20.0, 21.0, 26.0, 29.0, 22.0]
  sex: 19 NULL; values ['F', 'M']
  handedness: 19 NULL; values ['R', 'L']
```

A first version of that tool showed "the first three rows" instead. On this database, the first three rows all belong to ds004408, which recorded no age, sex or handedness at all, so the model would have seen three rows of `null` and learned nothing about the codes. Small tool details decide whether an agent can succeed, again (C2).

### Clean the data before the agent sees it

The five `participants.tsv` files use different column names and codes: `sex` with `F`/`M`; `sex` with `female`/`male`; `gender` instead of `sex`; `hand` with `R`, `handedness` with `right` and `left`; `n/a` for missing. `c12_build_db.py` harmonises them **in code**, before anything is stored. If an agent did that on the fly, it would do it differently on different days, and nobody would know. The two left-handed participants in this database are written `left` in their source file; a query for `'L'` on unharmonised data would report zero.

### Safety: the database must not be the agent's to change

| Risk | Defence in `c12_sql_agent.py` |
|---|---|
| The agent runs `DELETE`, `UPDATE`, `DROP` (by mistake or after an injection, C9) | the database is opened **read-only** (`mode=ro`) |
| It opens other database files (`ATTACH`) or changes settings (`PRAGMA`) | an **authorizer** allows only reading |
| A query runs for ever (an infinite recursive query, a huge join) | a **progress handler** stops any query after 5 seconds |
| A query returns a million rows into the context | results capped at 50 rows, with a note to aggregate |
| Text inside the data contains instructions | results go back as data; nothing in a result can trigger a write, because nothing can |

Tested directly:

```
DELETE FROM participants -> DatabaseError not authorized
ATTACH DATABASE '/tmp/x.db' AS -> DatabaseError not authorized
DROP TABLE datasets -> DatabaseError not authorized
PRAGMA writable_schema=1 -> DatabaseError not authorized
infinite recursive query -> OperationalError interrupted (after 5.0 s)
```

On a real database server (PostgreSQL, MySQL, SQL Server, BigQuery, Snowflake), do the same with a **database user that has only SELECT rights** on only the tables the agent needs, plus a statement timeout. Never give an agent the credentials you use yourself.

### How text-to-SQL is evaluated

Benchmarks such as **Spider** (Yu et al., 2018) and **BIRD** (Li et al., 2023) compare **execution results**: the agent's query and a reference query are both run, and the answer is correct if the results match. That is the right idea, because many different queries are correct. BIRD also showed how much harder real databases are than clean ones: messy values, external knowledge, large tables. The twelve questions in `c12_tasks.py` follow the same rule: each has a gold query, and the agent is graded on its answer's value, not its SQL. Several contain a trap that real lab data has: NULLs, a join, a denominator, the mean of means.

## Hands-on · One-shot or agent?

`code/c12_build_db.py` builds `data/lab.db` from five OpenNeuro datasets, harmonising their different codes ("F" or "female", "gender" or "sex") in code. `code/c12_tasks.py` has twelve questions with gold SQL; several contain traps real lab data has (NULLs, codes, averages of averages). `code/c12_sql_agent.py` answers them two ways: one-shot (schema in the prompt, one query) and as an agent with `list_tables`, `describe_table` (which shows distinct values and NULL counts) and `run_sql`, all on a read-only connection.

```bash
cd code
python c12_build_db.py
python c12_sql_agent.py one-shot
python c12_sql_agent.py agent
```

Grade by result, not by SQL text. Then read the questions each approach got wrong: the agent's advantage, when it has one, comes from looking at real values before filtering.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Giving the agent a read-write connection | one bad query changes the data | read-only user or `mode=ro`; authorizer; timeout |
| Schema in the prompt, but no values | `sex = 'female'` returns 0 rows and the model reports 0 | a tool that shows distinct values |
| Trusting "no rows" as an answer | a wrong filter looks like a real zero | ask the agent to check the filter values exist |
| Letting the model harmonise codes | different answers on different days | clean the data in code first |
| `= NULL`, `COUNT(*)` for a percentage | silently wrong numbers | teach it NULL rules; test questions with NULL traps |
| Averaging averages | wrong when groups differ in size | aggregate over rows, not over group results |
| No written definitions | "participants" means different things to different people | a semantic layer or a glossary the agent must use |

## Exercises

1. Run `python c12_build_db.py` and open `data/lab.db` in a SQLite browser (DB Browser for SQLite, or `sqlite3 data/lab.db`). Write SQL for questions 7, 9 and 11 of `c12_tasks.py` yourself before looking at the gold queries.
2. Question 11 has a trap: the mean of the dataset means is 24.9, the mean over participants is 22.5. Explain the difference in one sentence. Which would you report in a paper's methods section?
3. ds004279's task is "listening and silent speech". Should it count as an inner-speech dataset? Who should decide, and where should the decision be written?
4. Your department's participant database is PostgreSQL. Write the three SQL commands that create a read-only user for an agent with access to one table only.

## Read more

- Yu et al., *Spider: A Large-Scale Human-Labeled Dataset for Complex and Cross-Domain Semantic Parsing and Text-to-SQL Task*, arXiv:1809.08887
- Li et al., *Can LLM Already Serve as A Database Interface? A BIg Bench for Large-Scale Database Grounded Text-to-SQLs* (BIRD), arXiv:2305.03111
- Lei et al., *Spider 2.0: Evaluating Language Models on Real-World Enterprise Text-to-SQL Workflows*, arXiv:2411.07763
- SQLite documentation: URI filenames (`mode=ro`), `sqlite3_set_authorizer`, NULL handling
- PostgreSQL documentation: `GRANT`, `statement_timeout`

**Next:** [Track D · Agent frameworks](../../D0-framework-setup/lessons/01-one-task-twelve-frameworks.md)
