# A5.5 Connecting agents across programs, teams and clouds

## In plain words

Inside one Python script, "agent A passes work to agent B" is a function call. Real labs
and companies are messier. The literature agent runs in n8n, the analysis agent is a
Claude Code session on the lab server, the transcription agent belongs to another team on
Google Cloud, and the report must land in Microsoft Teams. This lesson is about the wires
between such agents: what the options are, which one to choose, and what to watch for when
the agent at the other end is a program you did not write.

## How it works inside

### Six ways for two agents to talk, from the simplest

| Wire | How it works | Good for | Watch out for |
|---|---|---|---|
| **Files and folders** | A writes `extractions.json`; B is started on that file | pipelines on one machine or a shared drive; everything inspectable | two writers at once; half-written files (write to a temporary name, then rename) |
| **Command line** | A runs B as a program: `claude -p "..."`, `codex exec "..."`, `gemini -p "..."` | calling a coding agent as one step of a script or a scheduled job | permissions: a non-interactive agent cannot ask you, so fix its permission mode first (A3) |
| **Webhooks and HTTP APIs** | A sends an HTTP request to B's address; B answers or calls back later | no-code platforms (every Zapier, Make and n8n workflow can start from a webhook), cloud functions | authentication, timeouts, and retries that run the same task twice |
| **Queues and schedules** | A drops a message in a queue (SQS, Pub/Sub, Service Bus, Redis); B picks it up | long or bursty work; many workers; nothing lost if B is down | messages delivered twice; order not guaranteed |
| **MCP** | B is wrapped as an MCP server; A sees it as a tool | giving an agent access to another system, including another agent wrapped as a tool | the result is untrusted text (C9); tool descriptions can be poisoned |
| **A2A** | B publishes an Agent Card; A sends it tasks and follows their state | agents owned by different teams, vendors or clouds; long tasks that report progress | same as above, plus authentication between organisations |

The last two are the ones job adverts name. Courses C5 (MCP) and E4 (A2A) build both from
scratch; here is how they fit into workflows.

### MCP: an agent behind a tool

MCP (Model Context Protocol) connects an agent to tools and data. Nothing stops the thing
behind a tool from being another agent, and the platforms in this course use that:

- **Zapier MCP** exposes your Zapier actions to any MCP client, so Claude or ChatGPT can
  trigger a Zap, which can itself contain an AI step.
- **n8n** has an MCP Server Trigger (a workflow becomes a tool other agents can call) and an
  MCP Client Tool (an n8n agent calls tools on any MCP server).
- **Claude Code** can itself run as an MCP server (`claude mcp serve`), so another agent can
  use its file and shell tools.
- **Gemini CLI** can run in ACP mode (`gemini --acp`, the Agent Client Protocol that editors
  such as Zed use to drive a coding agent).

When you wrap an agent as an MCP tool, the caller keeps control and gets a result back:
that is the orchestrator-workers pattern (A5.2) stretched across two programs.

### A2A: an agent you delegate to

A2A (Agent2Agent, version 1.0, hosted by the Linux Foundation) is for the case where the
other side should be treated as a colleague rather than a function:

1. **Discovery.** B publishes an **Agent Card** at `/.well-known/agent-card.json`: its name,
   its skills, its address, how to authenticate, whether it streams.
2. **Delegation.** A sends a **message**; B creates a **task** with an ID.
3. **Progress.** The task moves through states: `submitted`, `working`, and possibly
   `input-required` (B needs something from A) before `completed`, `failed`, `canceled` or
   `rejected`. A can poll, stream updates, or receive push notifications.
4. **Results.** B returns **artifacts**: text, files, structured data.

Course E4 runs a real A2A server (the speech-stimulus agent) and a client that discovers and
calls it. LangGraph, CrewAI, Google ADK, Microsoft Agent Framework, Strands and others can
expose an agent over A2A or call one, so a CrewAI agent can delegate to an ADK agent without
either knowing the other's framework.

### Choosing

| Situation | Choose |
|---|---|
| everything runs on your laptop, in one language | function calls (A5.6) |
| a nightly job that calls a coding agent | the agent's command-line mode, from a scheduler |
| a no-code workflow must start when something happens elsewhere | a webhook |
| an agent should be able to use another system, or another agent, as a tool | MCP |
| a team or vendor offers an agent, and tasks are long or need back-and-forth | A2A |
| thousands of items, workers that may crash | a queue |

### What production adds

Connecting agents across programs brings in the ordinary problems of distributed systems.
None are specific to AI, and interviewers like candidates who know them:

- **Timeouts and retries.** Model calls fail and stall. Retry with a growing wait, and cap
  the number of retries.
- **Idempotency.** A retried request can run twice. Give each task an ID and have the
  receiver ignore an ID it has already done, especially for anything that sends, writes or
  pays.
- **Budgets.** A loop between two agents can run all night. Cap turns, tokens and money per
  task (Zapier, for example, pauses an AI run for a person after a set number of tasks).
- **Observability.** Record every hand-over with the same task ID on both sides. The common
  standard is OpenTelemetry; LangSmith, Langfuse, Arize Phoenix, the cloud platforms (E1 to
  E3) and the frameworks' own tracing all build on traces (Course C10).
- **Trust boundaries.** Whatever comes back from another agent is untrusted input, exactly
  like a web page (A4): it can contain instructions. Never let one agent's output become
  another agent's instructions without a check, and give each agent only the permissions
  its step needs.
- **Identity.** Each agent should act under its own credentials with the least privilege,
  not under your personal login. The cloud platforms (E1 to E3) have agent identities for
  this.

## Hands-on

1. Run the A2A example in Course E4: start the server, read its Agent Card with `curl`, and
   send it a task with the client. Find the task ID and the state changes in the output.
2. Wrap one step of your A5.1 design as a webhook in n8n (A5.3) and call it with `curl`. Then
   write down what would happen if you sent the same request twice.

## Common mistakes

| Mistake | Better |
|---|---|
| Using A2A between two functions in the same script | a function call; protocols are for boundaries |
| Treating another agent's output as trusted instructions | treat it as data; check it, and keep permissions narrow |
| Retries without task IDs | idempotent receivers that skip tasks already done |
| No shared ID across the hand-over | one task ID in every log line, on both sides |
| Running remote agents under your own account | a separate identity with only the access that step needs |

## Exercises

1. Explain the difference between MCP and A2A to a non-technical lab manager in three
   sentences.
2. A transcription agent on another team's server takes twenty minutes per recording. Which
   wire would you use, and how would your workflow learn that a recording is finished?
3. List three things that can go wrong if a webhook-triggered workflow is called twice with
   the same request, and how to prevent each.

## Read more

- Course C5 (MCP from the inside), Course E4 (MCP and A2A, with a running A2A server),
  Course C9 (security), Course C10 (production and tracing).
- The A2A specification and the MCP specification (both public).

**Next:** [A5.6 The worked example: from a question to a checked paragraph](06-worked-example-literature-pipeline.md)
