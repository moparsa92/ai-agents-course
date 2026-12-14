# E1 Agents on AWS: Amazon Bedrock and Bedrock AgentCore

## In plain words

Companies that already run on Amazon Web Services usually want their agents there too: same accounts, same security rules, same bills, same logs. AWS offers two layers for that.

- **Amazon Bedrock** gives you models (Anthropic Claude, Amazon Nova, Meta Llama, Mistral and others) through one API, inside your AWS account. It is the model backend.
- **Amazon Bedrock AgentCore** gives you everything around the agent loop that production needs (C10): a runtime that hosts your agent, memory, a gateway for tools, identity and credentials, sandboxed browsers and code interpreters, observability and evaluation. It works with agents written in any framework, not only AWS's own.

The agent you deploy is the same kind of program you built in C2 and D12. What AgentCore adds is the hosting, isolation and plumbing that would otherwise take a team weeks. In this lesson you build the course's speech-stimulus agent as an AgentCore project, run it on your own computer, and see exactly what deploying it to AWS involves.

![An agent on AWS](../figures/aws.png)

## How it works inside

### Amazon Bedrock: the model layer

Bedrock exposes many models behind one API. The **Converse API** is the one to learn: one request format for every model, with tool use built in.

| Concept | What it means |
|---|---|
| Model ID | e.g. `anthropic.claude-...`, `amazon.nova-...`; a `global.` or `us.` prefix selects a **cross-Region inference profile**, which routes requests across Regions for capacity |
| Converse API | `messages`, `system`, `toolConfig` (tool schemas), `inferenceConfig`; the reply's `stopReason` is `tool_use` when the model wants a tool (the C2 loop again) |
| Authentication | IAM: your code's role is allowed `bedrock:InvokeModel`; no API key in the code |
| Model access | foundation models are enabled by default; some need an extra access step |
| Guardrails | configurable filters for harmful content, denied topics, personal information, prompt attacks |
| Knowledge Bases | managed retrieval (C3): documents in S3 → chunks → embeddings → a vector store |

Because the authentication is IAM, the same code runs on your laptop (with your AWS profile) and in the cloud (with the agent's role) without a single secret in it. That is the main reason companies prefer cloud-native model access to API keys.

### AgentCore: the services around the loop

| Service | What it does | C-course equivalent |
|---|---|---|
| **Runtime** | hosts your agent code (zip or container) in an isolated microVM per session; scales to zero; long-running sessions | C10's service and queue |
| **Memory** | short-term (events of a session) and long-term memory with strategies such as *semantic* (facts about a user) and *episodic* (what happened in past sessions) | C3.3 |
| **Gateway** | turns APIs, Lambda functions and existing MCP servers into MCP tools for the agent, with authentication | C5 |
| **Identity** | the agent's own identity; OAuth and API-key credential providers so agents act for users without holding raw secrets | C9 |
| **Browser** and **Code Interpreter** | managed, sandboxed browser and code execution | C7, C4's `run_python` |
| **Observability** | traces, logs and metrics in CloudWatch, using OpenTelemetry | C10 |
| **Evaluations** | automated assessment of agent and tool performance | C8 |
| Policy, VPC, payments | fine-grained rules on tool calls; private networking; payments for paid resources | |

There are two ways to build on it. A **managed harness**: you declare model, prompt, tools and memory in a configuration file, and AgentCore runs the loop for you. Or a **code-based agent**: you write the agent in a framework (Strands, LangChain/LangGraph, the Vercel AI SDK, or any other) and AgentCore Runtime hosts it. This lesson uses the code-based path, because you should know what runs.

### Inside an AgentCore Runtime agent

The AgentCore CLI (`npm install -g @aws/agentcore`) creates a project. With the Strands template, the important file is `app/agent/main.py`. Its heart is a small web app with one entry point:

```python
from bedrock_agentcore.runtime import BedrockAgentCoreApp

def create_app():
    app = BedrockAgentCoreApp()

    @app.entrypoint
    async def invoke(payload, context):
        session_id = getattr(context, "session_id", None) or "default-session"
        prompt, actor_id = parse_payload(payload)
        agent = _get_agent(session_id, actor_id)          # a Strands Agent, one per session
        async for event in agent.stream_async(prompt):    # stream the agent's events back to the caller
            ...
            yield event
    return app
```

`BedrockAgentCoreApp` is an HTTP server with two routes: `POST /invocations` (run the agent on a payload) and `GET /ping` (health). That is the **runtime contract**: any program that serves those two routes on port 8080 can be hosted, in any framework or language. The same idea as C10's FastAPI service, standardised.

The template also wires **AgentCore Memory** through a Strands session manager, but only if the environment variable `MEMORY_AGENTMEMORY_ID` is set. Locally it is not, so the agent runs without cloud memory.

### What changed in this course's version

`E1-aws-bedrock-agentcore/code/SpeechAgent/` is the CLI's own `agent-python-strands` project with three changes:

1. The two course tools (`list_stimuli`, `word_stats`) replace the template's example tool.
2. The stimulus TextGrid ships inside the code bundle (`app/agent/stimuli/`, CC0 public data, 180 KB), so the deployed agent can read it.
3. `model/load.py` uses Bedrock by default, but if `LLM_BASE_URL` is set it uses that OpenAI-compatible server instead. That lets you run the identical agent locally on Track D0's `llm_server.py`, with no AWS account.

## Hands-on

### Part 1: local, no AWS account needed

```bash
cd E1-aws-bedrock-agentcore/code/SpeechAgent/app/agent
uv sync                                         # installs bedrock-agentcore, strands-agents, ...
python ../../../../../D0-framework-setup/code/llm_server.py &   # the local model (other terminal)
LLM_BASE_URL=http://127.0.0.1:8001/v1 uv run python main.py     # the AgentCore runtime on port 8080
```

In another terminal:

```bash
curl localhost:8080/ping
curl -X POST localhost:8080/invocations -H 'content-type: application/json' \
     -d '{"prompt": "For audio01, how many words and what speech rate in words per minute?"}'
```

The health check returns:

```
{"status":"Healthy","time_of_last_update":...}
```

The invocation returns the agent's answer as JSON after the local model has run the Strands agent loop: one or more tool calls to the stimulus tools, then a final reply with the word count and speech rate. Check the numbers against the TextGrid with `tg.py` (Course C4). The terminal running `main.py` shows each request. That is the same runtime contract AgentCore uses in the cloud: `GET /ping` for health and `POST /invocations` for work, on port 8080. If your code works here, the deployment in Part 2 changes where it runs, not how it is called.

### Part 2: deploy to AWS (needs an AWS account; costs money while running)

These steps are AWS's own quick-start, applied to this project. Run them only in an account you are allowed to use, and clean up at the end.

| Step | Command | What happens |
|---|---|---|
| 0 | `aws configure` or `aws sso login`; then `aws sts get-caller-identity` | your credentials; the identity needs AgentCore and CDK bootstrap permissions |
| 1 | `npm install -g @aws/agentcore` | the CLI (Node.js 20.12 or later) |
| 2 | `agentcore config telemetry.enabled false` | the CLI sends usage telemetry by default |
| 3 | `cd SpeechAgent && agentcore dev --mode browser` | local run with the Agent Inspector in your browser |
| 4 | `agentcore build` | validates `agentcore/agentcore.json` and packages the code |
| 5 | `agentcore deploy` | CDK creates the Runtime, the Memory resource and CloudWatch logging; the first deploy also bootstraps CDK in the account |
| 6 | `agentcore invoke --runtime agent --payload '{"prompt": "..."}'` | calls the deployed agent |
| 7 | `agentcore logs runtime` and `agentcore traces runtime list --since 30m` | logs and traces |
| 8 | `agentcore remove all --yes` then `agentcore deploy --yes` | removes every resource and tears the stack down |

The project specification `agentcore/agentcore.json` is the single source of truth: the runtime (`CodeZip` build, Python version, entry point, protocol) and the memory with its strategies. `agentcore add memory | gateway | runtime` edits it; `agentcore deploy` makes AWS match it.

### What it costs, roughly

You pay for model tokens (Bedrock pricing per model), for Runtime compute while sessions are active (billed per second of CPU and memory use; idle time waiting for the model is billed differently from active compute, so check the current pricing page), for Memory events and stored records, and for CloudWatch logs. A demo used for an afternoon costs little; a forgotten deployment with traffic does not. Step 8 is not optional.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Putting an API key in the code to call Bedrock | a secret in Git, and no need for one | IAM roles; the runtime's role grants model access |
| Deploying participant data inside the code bundle | it is copied to S3 and the runtime | only public or de-identified data in the bundle; real data stays in governed storage the agent reads with its role (C9) |
| Leaving telemetry on and a deployment running | data and money leave quietly | telemetry off; `remove all` and deploy when done |
| One giant agent with every AWS permission | an injection reaches everything | a narrow IAM role per agent (C9's least privilege) |
| Testing only in the cloud | slow, costly iterations | local first: same code, local model or `agentcore dev` |

## Exercises

1. Read `agentcore/agentcore.json`. Which memory strategies does the template enable, and which namespace would hold facts about a user called `lab-03`?
2. Change `model/load.py` to use an Amazon Nova model ID. What would you need in the account for it to work?
3. Write the IAM policy statement that lets the agent's role read only `s3://your-lab-bucket/derivatives/*`. Why not the whole bucket?
4. Compare this project with C10's service. Which parts of C10 does AgentCore Runtime replace, and which do you still own?

## Read more

- AWS documentation: *Get started with Amazon Bedrock AgentCore* (AgentCore CLI), and the Runtime, Memory, Gateway, Identity and Observability guides
- `aws/agentcore-cli` and `awslabs/amazon-bedrock-agentcore-samples` on GitHub
- Amazon Bedrock User Guide: Converse API, tool use, Guardrails, Knowledge Bases
- Strands Agents documentation (strandsagents.com)

**Next:** [E2 Agents on Microsoft Azure: Microsoft Foundry](../../E2-microsoft-foundry/lessons/01-agents-on-azure.md)
