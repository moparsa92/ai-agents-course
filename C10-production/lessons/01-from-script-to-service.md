# C10.1 From a script to a service: what production adds

## In plain words

Everything so far ran as a script: you type a command, the agent works, you read the answer. In a lab or a company, agents are usually **services**: other programs and people send them requests over the network, many at once, at any hour, and nobody is watching each run.

That changes the questions you have to answer. Not "does it work?" but: What happens when the model provider is overloaded? When the same request arrives twice? When a run loops forever? When the server restarts in the middle of a job? When the bill arrives? This lesson builds a small but real service around the C2 agent and tests every one of those cases. None of it is specific to AI; it is ordinary backend engineering, which is exactly why job postings for agent engineers ask for it.

![From script to service](../figures/service.png)

## How it works inside

### The shape of the service

| Piece | What it does | In `agent_service.py` |
|---|---|---|
| HTTP API | accepts requests, returns results | FastAPI: `POST /jobs`, `GET /jobs/{id}`, `/healthz`, `/metrics` |
| Job queue | the request returns at once with a job id; the agent runs in the background | a bounded `ThreadPoolExecutor` (2 workers) |
| Durable state | jobs survive restarts | SQLite table `jobs`; unfinished jobs are re-queued at start-up |
| Reliability wrapper | retries, budgets, logging around every model call | `ReliableModel` |
| Agent | the unchanged C2 loop with read-only tools | `Agent(..., max_steps=8, approve=lambda *a: False)` |

Why a job queue instead of answering inside the HTTP request? Agent runs take seconds to minutes. HTTP clients, load balancers and browsers time out long before that. The standard pattern is **202 Accepted + a job id**, and the caller polls (or receives a webhook) for the result.

### Retries: which errors, and how long to wait

Model APIs fail in two very different ways:

| Kind | Examples | What to do |
|---|---|---|
| **Transient** | 429 rate limit, 529 overloaded, 500/502/503, connection reset, timeout | retry, with growing waits |
| **Permanent** | 400 bad request, 401 bad key, 403, 404 model not found, context too long | fail at once; retrying wastes time and money |

The wait before retry *n* is drawn at random between 0 and `base × 2^(n−1)` seconds, capped ("exponential backoff with full jitter"). The randomness matters: if a provider blips and a thousand clients all retry after exactly 1 s, they knock it over again. If the error carries a `retry-after` value, use that instead. The official SDKs (Anthropic, OpenAI) already retry a couple of times by default; your wrapper adds logging, a clear policy, and a limit you chose.

Here is the container from this lesson started **without** an API key. The service saw an authentication error, classified it as permanent, and failed the job in one attempt instead of retrying five times:

```
{"event": "job_start", "job_id": "a471f6af91d5"}
{"event": "model_error", "job_id": "a471f6af91d5", "attempt": 1, "error": "TypeError: \"Could not resolve authentication method. ..."}
{"event": "job_end", "job_id": "a471f6af91d5", "status": "failed", "error": "TypeError: ..."}
```

### Idempotency: the same request twice must not run twice

Networks drop responses. A client that sent "submit the data request" and got no answer will send it again. If your agent takes actions (C7), running it twice means two submissions. The fix is an **idempotency key**: the client sends a unique `Idempotency-Key` header; the server stores it with the job; a second request with the same key returns the existing job instead of starting a new one. Payment APIs work this way, and so should any agent that changes things.

### Budgets: the loop must end

An agent loop is a `for` loop whose exit depends on a model. Three limits keep it finite:

1. **Steps**: `max_steps=8` (C2).
2. **Tokens**: `ReliableModel` refuses the next call once the job has used its token budget.
3. **Time**: a per-job deadline (left as an exercise).

Without them, one confused job can make hundreds of calls overnight. With them, it fails with a clear reason, which is a result you can count (C8).

### No human in the loop means no approvals

In the scripts, a tool with `needs_approval=True` asked you at the keyboard. A service has no keyboard. The safe default, used here, is **refuse**: the agent is told "The user declined this action" and must continue another way. If a service really needs consequential actions, the approval becomes its own step: the job pauses in a `waiting_for_approval` state, a person approves in a web page or chat message, and the job resumes. Frameworks call this "human-in-the-loop interrupts" (LangGraph) or "tool approval" (OpenAI Agents SDK, Claude Agent SDK).

### Observability: you will not be watching

Every model call and tool call writes one JSON line with the job id, token counts and latency. Field names follow the **OpenTelemetry GenAI semantic conventions** (`gen_ai.request.model`, `gen_ai.usage.input_tokens`, ...), so the same logs can be sent to any tracing backend. Hosted tools built for agent traces include **LangSmith**, **Langfuse** (open source, can be self-hosted), **Braintrust** and **Arize Phoenix**; cloud platforms have their own (Track E). What you need from any of them is the same: for any job, see every step; across jobs, see rates, latencies, costs and errors.

`GET /metrics` returns the numbers an on-call person checks first: jobs by status, latency p50 and p95, tokens, retries and cost.

### Cost: estimate before you deploy

Cost per job = input tokens × input price + output tokens × output price, summed over every model call. Agent jobs re-send the growing history on every step (C3.1), so input tokens dominate. From the C2 runs, with the same model (Qwen3-4B): the agent with generic file tools used 13,082 input tokens for one question; the version with domain tools used 2,309. At the same price per token, that is a 5.7-fold cost difference from better tools alone. **Prompt caching** (supported by Anthropic, OpenAI and Google APIs) makes the repeated prefix (system prompt, tool list, earlier steps) much cheaper on later calls; put stable content first so the cache hits.

### Testing without a model

The tests in `tests/test_service.py` use a **scripted model**: a fake backend that returns pre-written replies. That makes every test fast, free and deterministic, and lets you create the failures you need to test:

```
$ pytest -q tests
...........                                                              [100%]
11 passed in 1.00s
```

| Test | Failure it guards against |
|---|---|
| `test_happy_path_uses_tool_and_answers` | the basic loop through the API |
| `test_word_stats_tool_matches_ground_truth` | the tool's numbers (581 words, 257 distinct, 236.0 ms, 40.43 s pauses, 196.35 wpm) |
| `test_path_escape_is_refused` | `../participants.tsv` reading outside the stimuli folder |
| `test_idempotency_key_runs_job_once` | duplicate requests running twice |
| `test_transient_errors_are_retried` | three 429s in a row, then success |
| `test_permanent_errors_are_not_retried` | a 400 retried pointlessly |
| `test_destructive_tool_is_refused_without_a_human` | a delete tool running unattended |
| `test_runaway_loop_hits_step_limit` | a model that never stops calling tools |
| `test_token_budget_stops_job` | an expensive job running on |
| `test_unfinished_jobs_survive_a_restart` | a crash losing queued work |
| `test_bad_input_is_rejected` | empty tasks, unknown job ids |

Tests with a scripted model check **your code**. They say nothing about whether the model answers well; that is what evals are for (C8). You need both.

### Packaging: a container

The `Dockerfile` builds an image with only what the service needs: the harness, the TextGrid reader, the service, and four Python packages. Notice three habits:

- the **data is mounted** at run time (`-v .../ds004408:/data:ro`, read-only), never copied into the image;
- the **API key is passed** as an environment variable at run time, never written into the image;
- the service runs as an **unprivileged user**, not root.

The same image runs on a laptop, a lab server, or a cloud container service (AWS ECS or App Runner, Azure Container Apps, Google Cloud Run; Track E).

## Hands-on

```bash
cd C10-production/code
pip install -r requirements.txt
pytest -q tests                                   # 11 tests, no model needed

AGENT_MODEL=claude uvicorn agent_service:app --port 8000     # or leave AGENT_MODEL unset for local Qwen
curl -X POST localhost:8000/jobs -H 'content-type: application/json' \
     -H 'Idempotency-Key: my-first-job' -d '{"task": "What is the speech rate of audio01?"}'
curl localhost:8000/jobs/<id>
curl localhost:8000/metrics
```

With Docker, from the course root:

```bash
docker build -f C10-production/code/Dockerfile -t speech-agent .
docker run -p 8000:8000 -v "$PWD/C2-agent-loop/code/data/ds004408:/data:ro" -e ANTHROPIC_API_KEY speech-agent
```

`-e ANTHROPIC_API_KEY` with no value copies the key from your shell into the container without writing it on the command line.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Running the agent inside the HTTP request | timeouts, lost work | 202 + job id + background worker |
| Retrying every error | 400s and 401s retried for minutes | retry only transient errors, with jittered backoff |
| No idempotency | duplicated actions after network errors | an idempotency key per request |
| No budget | one job loops all night | step, token and time limits per job |
| Logging only the final answer | you can't see why a job failed | one structured line per step, with the job id |
| Keys or data baked into the image | leaked with the image | mount data, pass keys at run time |
| Testing only with the real model | slow, costly, flaky tests | scripted model for code tests; evals for quality |

## Exercises

1. Add a per-job time limit: if a job runs longer than 120 s, mark it failed with "deadline exceeded". Write the test first, using a scripted model that sleeps.
2. Add a `waiting_for_approval` state: when the agent calls a `needs_approval` tool, the job pauses, `POST /jobs/{id}/approve` resumes it. What must be stored so that the job can resume after a restart?
3. Start the service with `AGENT_PRICE_PER_MTOK` set to your provider's prices, send ten questions, and read `/metrics`. What does one answer cost?
4. Where would you send the JSON logs in your lab or company? Pick one tool from this lesson and find how it ingests OpenTelemetry data.

## Read more

- FastAPI documentation: background tasks, testing with `TestClient` (fastapi.tiangolo.com)
- AWS Architecture Blog, *Exponential Backoff And Jitter*
- Stripe API documentation: idempotent requests
- OpenTelemetry: semantic conventions for generative AI systems (opentelemetry.io)
- Anthropic and OpenAI documentation: errors and rate limits; prompt caching
- Langfuse, LangSmith, Arize Phoenix documentation: tracing agents

**Next:** [Course C11 · Voice and audio agents](../../C11-voice-and-audio-agents/README.md)
