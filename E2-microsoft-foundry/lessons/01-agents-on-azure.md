# E2 Agents on Microsoft Azure: Microsoft Foundry Agent Service

## In plain words

Organisations that run on Microsoft (Azure, Microsoft 365, Entra ID for sign-in, Teams) build agents in **Microsoft Foundry**. Foundry is Azure's platform for models and agents: a catalogue of models (OpenAI's, and others including Anthropic Claude, Meta Llama, Mistral, DeepSeek and Microsoft's own), and the **Foundry Agent Service**, which stores, runs and monitors agents inside your Azure subscription.

Foundry offers prompt agents (including a voice-based variant) and hosted agents, and choosing between them is the first decision:

| Kind | You provide | Foundry runs | Use when |
|---|---|---|---|
| **Prompt agent** | a definition: model, instructions, tools | the loop, the conversation history, the built-in tools | the agent is "a model with instructions and tools"; most business assistants |
| **Voice-based prompt agent** | the same definition, for speech | real-time voice orchestration | spoken assistants (C11) |
| **Hosted agent** | your own code (Microsoft Agent Framework, LangGraph, or anything else) | a container or code package behind a managed endpoint | you need your own loop, tools or libraries (everything in Track C and D) |

The same idea as AWS (E1): either the platform runs the loop from a declaration, or it hosts the loop you wrote.

![An agent on Azure](../figures/azure.png)

## How it works inside

### The project, and why it matters

Everything lives in a **Foundry project**: model deployments, agents (versioned), connections to data and tools, evaluation runs, and traces. Its endpoint looks like `https://<resource>.services.ai.azure.com/api/projects/<project>`. Your code authenticates with **Microsoft Entra ID** through `DefaultAzureCredential` (your `az login` locally, a managed identity in the cloud), so, as on AWS, there is no API key in the code.

### Prompt agents speak the Responses API

A prompt agent is created with `azure-ai-projects` (version 2 or later):

```python
project = AIProjectClient(endpoint=FOUNDRY_PROJECT_ENDPOINT, credential=DefaultAzureCredential())
agent = project.agents.create_version(
    agent_name="speech-stimuli-assistant",
    definition=PromptAgentDefinition(model=FOUNDRY_MODEL, instructions=SYSTEM, tools=[...]))
```

Each `create_version` stores a new **version** of the agent; you can roll back, compare and route traffic between versions. To talk to it, Foundry hands you an OpenAI client bound to the agent, and you use OpenAI's **Responses API** with a **conversation** that Foundry stores:

```python
openai = project.get_openai_client(agent_name=agent.name)
conversation = openai.conversations.create()
response = openai.responses.create(conversation=conversation.id, input=TASK)
```

### Tools: built-in ones run in Azure, function tools run in your code

| Tool type | Where it runs | Example |
|---|---|---|
| Built-in tools | in Foundry | web search, file search, code interpreter, memory |
| MCP tools | on an MCP server Foundry connects to | your C5 server, deployed somewhere reachable |
| OpenAPI tools | the API you describe | a lab REST API |
| **Function tools** | **your process** | `list_stimuli`, `word_stats` |

With function tools, the service returns a `function_call` item instead of an answer; your code runs the function and sends back a `function_call_output`. That is the C2 loop exactly, spread across two machines. `e2_foundry_prompt_agent.py` implements it for the course task in about 40 lines:

```python
for step in range(8):                                              # the step limit
    calls = [item for item in response.output if item.type == "function_call"]
    if not calls:
        break
    outputs = [{"type": "function_call_output", "call_id": c.call_id,
                "output": TOOLS[c.name](**json.loads(c.arguments or "{}"))} for c in calls]
    response = openai.responses.create(conversation=conversation.id, input=outputs)
```

(The file also catches tool errors and returns them as text, as every agent in this course does.)

### Hosted agents: your Track D code, run by Foundry

A hosted agent is a code package (or container) that Foundry builds and runs behind an agent endpoint that speaks the Responses protocol. The Microsoft Agent Framework agent from D3 is the natural fit. Microsoft's quick-start uses the Azure Developer CLI with the Foundry extension:

| Step | Command |
|---|---|
| sign in | `azd auth login` and `az login` |
| start from a sample | `azd ai agent init --template <sample azure.yaml> --deploy-mode code --src .` |
| create the Azure resources | `azd provision` |
| run locally | `azd ai agent run` |
| deploy | `azd deploy` |
| call it | `azd ai agent invoke "your question"` |
| watch it | `azd ai agent monitor --follow` |
| delete everything `azd` created | `azd down` |

Under the hood, deployment creates an agent **version** from your code with CPU and memory settings, a Python runtime and an entry point, builds the dependencies remotely, and points the agent endpoint at that version. Traffic can be split between versions, which is how you roll out a new agent gradually.

### Around the agent

| Need | Foundry feature |
|---|---|
| See every step | traces in Application Insights (OpenTelemetry); the project must have Application Insights connected |
| Safety | integrated guardrails and content filters, including protection against cross-prompt injection (XPIA, the indirect injection of C9) |
| Quality | built-in evaluators and evaluation runs on datasets (C8) |
| Identity | each agent can have its own Entra identity, so permissions are granted to the agent, not borrowed from a person |
| Reach people | share through Microsoft Teams, Microsoft 365 Copilot and the Entra Agent Registry |

### What was run for this lesson

The course has no Azure subscription attached, so the cloud steps above were **not** run here; they follow Microsoft's current quick-starts. What was checked: `e2_foundry_prompt_agent.py` imports and builds its tool definitions against the current `azure-ai-projects` package (version 2.12.0), and its loop is the same one that ran in C2, C10 and D4. If you have a subscription, run it and compare its trace with the local ones.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Using `azure-ai-projects` 1.x examples | the API changed; 2.x uses agent versions and the Responses API | pin `azure-ai-projects>=2.3.0` |
| A hosted agent where a prompt agent would do | code, containers and builds to maintain | start declarative; host code when you need your own loop |
| Function tools that do irreversible things | the model decides to call them | approval in your loop before running them (C9) |
| No Application Insights connected | no traces when something goes wrong | connect it when you create the project |
| Forgetting `azd down` | the resource group keeps costing | clean up, or set a budget alert |

## Exercises

1. Draw the C2 loop for `e2_foundry_prompt_agent.py`. Which boxes run in Azure, and which on your computer?
2. Replace the function tools with an MCP tool that points at the C5 server. What would you have to do so that Foundry can reach it, and what are the risks?
3. When is a prompt agent enough, and when do you need a hosted agent with your own C6 orchestrator inside?

## Read more

- Microsoft Learn: *Quickstart: Create a prompt agent*; *Quickstart: Deploy your first hosted agent*; Foundry Agent Service tools, guardrails, tracing and evaluation
- Microsoft Agent Framework documentation (learn.microsoft.com/agent-framework)
- `azure-ai-projects` Python package documentation

**Next:** [E3 Agents on Google Cloud: Gemini Enterprise Agent Platform](../../E3-google-agent-platform/lessons/01-agents-on-google-cloud.md)
