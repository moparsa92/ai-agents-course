# Course C10 · From script to service · Test

1. Why should an agent not run inside the HTTP request?
2. Which errors should be retried, and how?
3. What does an idempotency key prevent?
4. Why are tools that need approval refused in the service?
5. What should one log line per step contain?
6. How do you test the service code without the real model?

---

## Answer key

1. Agent runs take seconds to minutes; requests time out and work is lost. Return 202 with a job id and run it in a worker.
2. Only transient ones (rate limits, overload, timeouts), with exponential backoff and jitter. Not 400 or 401.
3. Running the same job twice when a client retries after a network error.
4. Nobody is there to approve, so the safe default is to refuse.
5. The job id, the step, the model or tool call, timings and token counts, as structured JSON.
6. With a scripted (fake) model that returns fixed replies, so tests are fast and repeatable; quality is checked separately with evals.
