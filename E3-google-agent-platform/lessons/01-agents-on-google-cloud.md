# E3 Agents on Google Cloud: Gemini Enterprise Agent Platform

## In plain words

Google Cloud's home for agents is the **Gemini Enterprise Agent Platform** (earlier documentation called its parts Vertex AI Agent Builder and Agent Engine; you will still meet those names in tutorials and job postings). It pairs naturally with the **Agent Development Kit** (ADK) from D6: you write the agent with ADK, test it on your computer, then deploy it to **Agent Runtime**, which hosts it with managed sessions, memory, identity, logging and scaling.

The pattern is the same as on AWS (E1) and Azure (E2): the platform does not change what an agent is. It changes where it runs, who it runs as, and what is recorded about it.

![An agent on Google Cloud](../figures/google-cloud.png)

## How it works inside

### The pieces

| Service | What it does | Course link |
|---|---|---|
| **Agent Runtime** | hosts and scales your agent; each deployment is a resource you can query, update and delete | C10 |
| **Sessions** | managed conversation storage (ADK's session service, in the cloud) | C3.1 |
| **Memory Bank** | long-term memory extracted from sessions, retrieved in later ones | C3.3 |
| **Sandbox** | code execution, computer use and shell environments for agents | C4, C7 |
| **Agent Identity** and **Agent Gateway** | an identity for the agent itself; governed routing of its traffic | C9 |
| **Agent Registry** and **Agent Endpoint** | catalogue agents and expose them (including over A2A, E4) | E4 |
| Observability, Evaluation, Example Store | traces and logs; evaluation runs; stored examples | C8, C10 |
| **Model Armor** and policies | screens prompts and responses for injections, harmful content and sensitive data | C9 |
| Models | Gemini models, plus partner and open models from the Model Garden | B, C1 |

### From ADK agent to deployed agent in three objects

```python
from google.adk.agents import Agent
from vertexai import agent_engines

agent = Agent(model="gemini-3.5-flash", name="speech_stimuli_assistant",
              instruction="...", tools=[word_stats])          # 1. the ADK agent (D6)
app = agent_engines.AdkApp(agent=agent)                       # 2. a deployable wrapper with session handling

remote = client.agent_engines.create(agent=app, config={       # 3. the deployed resource
    "requirements": ["google-cloud-aiplatform[agent_engines,adk]"],
    "staging_bucket": "gs://your-staging-bucket",
    "extra_packages": ["stimuli"],
    "identity_type": types.IdentityType.AGENT_IDENTITY})
```

What `create` does: it serialises your agent object, uploads it with its requirements and extra files to the staging bucket, builds an environment on Google's side, and starts a managed service with a **managed session** store. `identity_type=AGENT_IDENTITY` gives the deployed agent its own identity, so you grant permissions to the agent (read this bucket, call that API) rather than letting it act as you.

Because the agent object is serialised and rebuilt elsewhere, **anything it needs must be shipped**: Python packages through `requirements`, local files through `extra_packages`. That is why `e3_agent_runtime.py` defines its tool inside the file and ships the stimulus TextGrid in `stimuli/`, instead of importing `common.py` from Track D0, which would not exist on Google's machines. This is the most common reason a first deployment works locally and fails in the cloud.

### Calling it

Locally and remotely, the call is the same:

```python
async for event in remote.async_stream_query(user_id="student-1", message=TASK):
    print(event)
```

The events are ADK events (D6): model text, function calls, function responses, each stored in the session for that `user_id`. Pass the same session to continue a conversation.

## Hands-on

### What you need

| Item | How |
|---|---|
| A project with billing | Cloud console; use a new project if you plan to delete everything afterwards |
| APIs | `gcloud services enable aiplatform.googleapis.com storage.googleapis.com` |
| Roles | Agent Platform User (`roles/aiplatform.user`) and Storage Admin (`roles/storage.admin`) on the project |
| A staging bucket | `gcloud storage buckets create gs://<name> --location=us-central1` |
| Credentials | `gcloud auth application-default login` |
| Packages | `pip install --upgrade "google-cloud-aiplatform[agent_engines,adk]>=1.112"` |

### Steps

```bash
cd E3-google-agent-platform/code
export GOOGLE_CLOUD_PROJECT=<project> GOOGLE_CLOUD_LOCATION=us-central1 STAGING_BUCKET=gs://<bucket>
python e3_agent_runtime.py local                    # run in-process, in-memory session
python e3_agent_runtime.py deploy                   # prints the resource name: projects/.../reasoningEngines/...
python e3_agent_runtime.py query  <resource name>
python e3_agent_runtime.py delete <resource name>   # deletes the agent and its managed sessions
```

### What was run for this lesson

The course environment has no Google Cloud project, so `local`, `deploy`, `query` and `delete` were **not** run here; they follow Google's current ADK quick-start for Agent Runtime. What was checked: the script's imports (`vertexai.Client`, `agent_engines.AdkApp`, `types.IdentityType`) resolve against the current `google-cloud-aiplatform` package, and its tool returns the correct values from the shipped file:

```
{"words": 581, "mean_word_ms": 236.0, "total_seconds": 177.54, "words_per_minute": 196.35}
```

The same ADK agent ran end to end on a local model in D6.

## Choosing between the three clouds

| Question | AWS (E1) | Azure (E2) | Google Cloud (E3) |
|---|---|---|---|
| Declarative agent, no code | AgentCore managed harness | Foundry prompt agent | ADK config agents; Gemini Enterprise no-code agents |
| Host my own code | AgentCore Runtime | Foundry hosted agent | Agent Runtime |
| Native framework | Strands | Microsoft Agent Framework | ADK |
| Other frameworks | yes (LangGraph, Vercel AI SDK, any HTTP app) | yes (LangGraph, custom) | yes (LangGraph, LlamaIndex, custom) |
| Agent identity | AgentCore Identity | Entra identity per agent | Agent Identity |
| Tools gateway | AgentCore Gateway (MCP) | Foundry tools, MCP | Agent Gateway, MCP |
| Traces | CloudWatch (OpenTelemetry) | Application Insights (OpenTelemetry) | Cloud Trace / Logging (OpenTelemetry) |

The honest answer to "which cloud?" is usually "the one your organisation already uses", because identity, data and security reviews are already there. The skills transfer: an agent is a loop, tools, state and limits (Track C), whichever logo is on the console.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Importing local helper modules in the agent | works locally, fails after deployment | ship code and files with `requirements` and `extra_packages` |
| Letting the agent run as your user | it can do everything you can | `AGENT_IDENTITY`, with narrow roles |
| Forgetting `delete` | a running resource and stored sessions | delete, or use a dedicated project and delete the project |
| Treating old "Agent Engine" tutorials as current | renamed APIs and parameters | check the date and the SDK version of any tutorial |

## Exercises

1. Which parts of `e3_agent_runtime.py` would change to run the D6 agent with a non-Gemini model through LiteLLM? What would the deployed agent need that it doesn't have now?
2. Fill in one more row of the comparison table: "long-term memory".
3. Your IRB allows data processing only in the EU. Which settings in this lesson would you change?

## Read more

- Google Cloud documentation: *Develop and deploy agents on Agent Runtime with Agent Development Kit*; *Scale your agents*; Memory Bank; Model Armor
- ADK documentation (google.github.io/adk-docs)

**Next:** [E4 Connecting agents: MCP and A2A](../../E4-connecting-agents/lessons/01-mcp-and-a2a.md)
