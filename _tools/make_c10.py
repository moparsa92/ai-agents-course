"""Figure for Course C10: the agent as a service."""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
s = S(1600, 820)
s.t(60, 64, "From a script to a service", 32, 800, "#0f172a")
s.t(60, 98, "The agent loop does not change. Everything around it does.", 17, 400, "#475569")
s.rect(60, 160, 250, 200, SLT_L, SLT, 2, 14)
s.t(82, 198, "Callers", 20, 800, SLT)
for j, l in enumerate(["web app, script,", "another agent", "Idempotency-Key"]):
    s.t(82, 240 + j * 34, l, 16, 400, "#1e293b")
s.rect(380, 160, 300, 200, BLUE_L, BLUE, 2, 14)
s.t(402, 198, "HTTP API (FastAPI)", 20, 800, BLUE)
for j, l in enumerate(["POST /jobs → 202 + id", "GET /jobs/{id}", "/healthz  /metrics"]):
    s.t(402, 240 + j * 34, l, 16, 400, "#1e293b")
s.arrow("M310 260 H372")
s.rect(750, 160, 300, 200, AMB_L, AMB, 2, 14)
s.t(772, 198, "Queue + workers", 20, 800, AMB)
for j, l in enumerate(["bounded pool (2)", "jobs in SQLite", "re-queued after restart"]):
    s.t(772, 240 + j * 34, l, 16, 400, "#1e293b")
s.arrow("M680 260 H742")
s.rect(1120, 160, 420, 400, VIO_L, VIO, 2, 14)
s.t(1142, 198, "Agent run (one job)", 20, 800, VIO)
s.rect(1142, 220, 376, 150, "#ffffff", VIO, 1.5, 10)
s.t(1160, 252, "ReliableModel", 17, 700, VIO)
for j, l in enumerate(["retry 429/5xx with jittered backoff", "fail fast on 400/401", "token budget; JSON log per call"]):
    s.t(1160, 284 + j * 28, l, 15, 400, "#1e293b")
s.rect(1142, 390, 376, 150, "#ffffff", VIO, 1.5, 10)
s.t(1160, 422, "Agent loop (C2)", 17, 700, VIO)
for j, l in enumerate(["max 8 steps", "read-only, scoped tools", "approval tools refused (no human)"]):
    s.t(1160, 454 + j * 28, l, 15, 400, "#1e293b")
s.arrow("M1050 260 H1112")
s.rect(380, 420, 670, 140, GRN_L, GRN, 2, 14)
s.t(402, 458, "Observability", 20, 800, GRN)
s.t(402, 494, "one JSON line per model call and tool call: job id, gen_ai.* token fields, latency", 15.5, 400, "#1e293b")
s.t(402, 524, "→ LangSmith, Langfuse, Phoenix, or your cloud's tracing (Track E)", 15.5, 400, "#1e293b")
s.arrow("M1120 490 H1058", dash=True, col=GRN)
s.rect(60, 610, 1480, 180, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(84, 648, "Tested with a scripted model (11 tests, 1 s, no API calls)", 19, 800, "#0f172a")
for j, l in enumerate(["idempotency  ·  transient errors retried  ·  permanent errors not retried  ·  runaway loop stopped  ·  token budget",
                       "destructive tool refused  ·  path escape refused  ·  jobs survive a restart  ·  bad input rejected  ·  tool numbers match ground truth",
                       "Packaged as a container: data mounted read-only, key passed at run time, unprivileged user."]):
    s.t(84, 688 + j * 34, l, 15.5, 400 if j < 2 else 700, "#1e293b")
s.save(out + "/service")
