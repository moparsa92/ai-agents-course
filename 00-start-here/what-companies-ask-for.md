# What companies ask for, and where this series teaches it

I built this series against real job postings for AI and agent engineers, so that
nothing employers ask for is missing. The table lists every skill that appears in the
2026 posting surveys below, how often it appears, and the course that teaches it.

| Skill in job postings | How often it is asked for | Where it is taught |
|---|---|---|
| Working with LLMs and foundation models | 51–63% of postings [1, 2] | B1–B5, C1 |
| Python, including async | 59–62% [1, 2] | 0.3, C1, C10 |
| **Evaluation** (eval sets, harnesses, LLM judges) | 56% [2]; called "the senior-level skill" [1] | C8, and every track test |
| Cloud platforms (AWS, Azure, Google Cloud) | 55% [1] | E1–E3 |
| Agents / agentic systems | 50% [2] | all of Track C |
| LangChain | 34% of agent postings [1] | D1 |
| PyTorch | 33% [2] | B1, B6 |
| RAG: chunking, hybrid search, reranking, vector databases, embeddings | 26% [2] | B2, C3, D8 |
| Fine-tuning | 26% [2] | B6 |
| LangGraph | ~22% of agent postings [1] | D1 |
| "Framework-agnostic" (can build without a framework) | ~21% of agent postings [1] | all of Track C |
| MCP server authoring | 18% of agent postings [1] | C5, E4 |
| CrewAI | ~14% [1] | D2 |
| OpenAI Agents SDK | ~12% [1] | D4 |
| AutoGen / Microsoft Agent Framework | ~9% [1] | D3 |
| Function calling, structured outputs, tool use | named in most postings [1] | C1, C2 |
| Multi-agent orchestration | named [1] | C6, D1–D6, E4 |
| Observability and tracing: LangSmith, Langfuse, Braintrust | named [1] | C10, D1 |
| Measuring success rate, latency, cost and human repair time | named [1] | C8, C10 |
| Production basics: queues, retries, idempotency, rate limits | named [1] | C10 |
| FastAPI, Docker | named [2] | C10 |
| Prompt engineering | named in 90%+ of AI/ML postings [1] | A1, C1, D11 |
| Git, SQL, Linux command line | named in 90%+ of AI/ML postings [1] | 0.3, C12 |
| Regulated industries (health, finance, legal) | pay premium [1] | C9, A7 |

Two more areas are not always named in the surveys, but companies hire for them a lot,
so they have their own courses: **voice agents** (C11) and **business agents** such as
Microsoft 365 Copilot and Salesforce Agentforce (A8).

## Speech, audio and neurotechnology roles

My own field sits where speech, audio models and the brain meet, so I also read
postings for speech ML engineers, voice-agent engineers and neurotechnology
(brain-computer interface) research scientists. The surveys above don't count these
skills, so I give no percentages. Instead, here is what keeps coming up in those
postings and where the series teaches it.

| Skill | Where it is taught |
|---|---|
| Audio signal basics: sampling, spectrograms, mel features, pitch | S1 |
| Self-supervised speech models (wav2vec 2.0, HuBERT, WavLM) and what each layer encodes | S2 |
| Speech recognition with Whisper, and measuring it with word error rate (WER) | S2, S3 |
| Audio LLMs, speech-to-speech models, real-time voice agents, latency budgets, turn-taking | S3, C11 |
| Voice activity detection, diarization (who spoke when), streaming audio | S3, C11 |
| Encoding models: predicting brain responses from model features (TRFs, ridge regression) | S4 |
| Neural decoding of speech from EEG, MEG and intracranial recordings; speech BCIs | S5 |
| Cross-validation across participants, permutation statistics, leakage | B1.3, S4, S5, C8 |
| Running analyses with agents and checking their output | A7, S6, final project |
| Data protection for recordings of voices and brains (HIPAA, GDPR, IRB) | A7.8, C9 |

## Sources

1. CareerML, ["AI agent engineer job postings: the skills employers list in 2026"](https://careerml.com/blog/2026-11-12-ai-agent-engineer-job-postings-skills-employers-list-in-2026/), November 2026. It combines several surveys, including 43,480 US AI engineering postings, a snapshot of agentic postings, and the Stanford AI Index.
2. ["AI engineer roadmap 2026: what 390 job postings actually require"](https://dev.to/ali_82f3409ed625e8ba8515b/ai-engineer-roadmap-2026-what-390-job-postings-actually-require-3jdo), DEV Community, July 2026.

The percentages come from different datasets, so compare them only within one source.
I will update this table as new surveys come out.
