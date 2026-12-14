# A5.3 No-code agent workflows: Zapier, Make, n8n, Microsoft Copilot Studio

## In plain words

You can connect agents without writing a line of code, on a canvas where each box is a
step and each arrow passes data on. Four platforms dominate. **Zapier** and **Make** are
the oldest and connect to the most apps. **n8n** is the favourite of technical teams
because you can run it on your own computer or server, which matters when the data are
participants' recordings. **Microsoft Copilot Studio** (with Power Automate) is what most
universities and companies on Microsoft 365 already pay for.

All four now have an **AI agent step**: a box that contains a model, a brief, tools and
sometimes memory. Put several such boxes on a canvas, connect them with the patterns from
A5.2, and you have a multi-agent workflow that runs on a schedule or whenever something
happens, such as a new paper, a new file in a folder, or a form submission.

## How it works inside

### The five kinds of box

Every no-code platform has the same five ingredients under different names.

| Ingredient | What it does | Zapier | Make | n8n | Copilot Studio / Power Automate |
|---|---|---|---|---|---|
| **Trigger** | starts a run | trigger (app event, schedule, webhook) | the first module of a scenario; scheduling | Schedule, Webhook, app and Chat triggers | triggers in agent flows and cloud flows |
| **Action** | does one thing in an app | action | module | node | action, connector |
| **Logic** | branches, loops, filters | Paths, Filter, Looping, Delay | Router, Filter, Iterator, Aggregator | If, Switch, Loop Over Items, Merge, Wait | Condition, Switch, Apply to each |
| **AI agent step** | a model with a brief and tools, in a loop | AI by Zapier step (formerly Zapier Agents) | Make AI Agents (the "Run an agent" module) | AI Agent node (with Chat Model, Memory, Tool sub-nodes) | an agent with topics, tools and knowledge |
| **Connection to another agent or workflow** | delegates | Sub-Zap; Zapier MCP | a scenario used as a tool; webhooks | AI Agent Tool, Call n8n Workflow Tool, MCP Client Tool, MCP Server Trigger | child agents, connected agents, A2A agents |

### Zapier

A **Zap** is a trigger followed by actions. In the current product the agent lives
*inside* a Zap as an **AI by Zapier** step: you write the prompt, pick tools from the
thousands of apps Zapier connects to, and choose a model tier or a named
model. What used to be called Zapier Agents was folded into this step. To connect agents,
one Zap calls another through **Sub-Zap by Zapier**, and each tool can be set to
**require approval before running** (the human-in-the-loop pattern, per tool).

What it costs is counted in **tasks**: every successful action is a task; triggers and
built-in logic steps are not. AI steps cost one or more tasks depending on the model tier
and the tool calls. A single run that passes 75 tasks pauses for a person, a built-in
guard against a runaway loop. The free plan allows 100 tasks a month and two-step Zaps
only, so multi-step workflows need a paid plan. Zapier also offers **Zapier MCP**, which
lets Claude, ChatGPT, Cursor or any MCP client use your Zapier actions as tools.

### Make

A **scenario** is a chain of **modules**, drawn as circles. Make's strength is visual
logic: **Router** for branches, **Iterator** to split a list into items and **Aggregator**
to merge them back, which is the parallel pattern drawn by hand. An agent is added with the
**Run an agent** module of Make AI Agents. The agent has a connection to a model
provider, a **system prompt** that applies in every scenario that uses it, optional
**context files** (uploaded and indexed for retrieval), and scenarios or modules as its
tools. Each run returns the **response**, the **executionSteps** (the reasoning trail with
tool calls and tool responses) and the **tokenUsageSummary**, so you can see what the
agent did. A **Thread ID** keeps memory between runs; leave it empty and every run starts
fresh. Make counts usage in **credits**: one per module operation, plus tokens when you use
Make's own AI provider. Using your own OpenAI or Anthropic key needs a paid plan.

### n8n

n8n draws a **workflow** as nodes joined by lines; the data flowing along a line is a list
of **items** (JSON objects), and each node runs once per item. That makes the parallel
pattern natural: twenty papers in, twenty items through the next node.

The **AI Agent** node is a *root node* with slots underneath for *sub-nodes*:

- **Chat Model** (required): OpenAI, Anthropic, Google Gemini, Mistral, Groq, a model on
  Microsoft Foundry, or a local model through Ollama;
- **Memory** (optional): without it, each execution starts blank;
- **Tools**: HTTP Request, Code, Call n8n Workflow, an MCP client, app nodes, and the
  **AI Agent Tool**, which is another agent used as a tool;
- **Output Parser** (when "Require Specific Output Format" is on): forces structured
  output, for example a JSON schema.

Options worth knowing: **System Message** (the brief), **Max Iterations** (default 10:
the loop limit), and **Return Intermediate Steps** (keeps the tool calls, so you can audit
them). Since the AI Agent Tool can itself have tools and sub-agents, n8n lets you build an
orchestrator with workers on one canvas; the documentation describes nesting them in
several layers.

Why scientists like n8n: the **Community Edition is free to self-host** under n8n's
Sustainable Use License (a "fair-code" licence: free for internal use, with limits on
reselling it as a service), so the workflow, its data and its credentials can stay on a lab
server. n8n Cloud is also offered, priced by **executions** (one complete run, however
many nodes). n8n can also be the *server* side: the **MCP Server Trigger** exposes a
workflow as a tool that Claude or any MCP client can call.

### Microsoft Copilot Studio and Power Automate

In organisations on Microsoft 365, the agent builder is **Copilot Studio**, and the
workflow engine behind it is **Power Automate** (agent flows and cloud flows). A main agent
can use other agents in four ways: **child agents** created inside it; **connected** Copilot
Studio agents; **external agents** over the **A2A protocol**; and, in preview, Microsoft
Foundry agents, Fabric data agents and agents built with the Microsoft 365 Agents SDK.
One rule to remember: an agent that has connected agents cannot itself be connected to a
second main agent, which keeps the hierarchy to two levels. Course A8 covers Microsoft 365
Copilot from the user's side; Course E2 covers Foundry.

### Comparing the four

| | Zapier | Make | n8n | Copilot Studio |
|---|---|---|---|---|
| Runs where | Zapier's cloud | Make's cloud | your machine, your server, or n8n Cloud | Microsoft's cloud, inside your tenant |
| Strength | the most app connections; quickest start | visual logic for lists and branches | self-hosting, code nodes, local models, deep agent options | single sign-on, Teams, SharePoint, governance |
| Agent step | AI by Zapier | Run an agent | AI Agent node, AI Agent Tool | agents, child and connected agents |
| Agent to agent | Sub-Zap; Zapier MCP | scenarios as tools | AI Agent Tool, sub-workflows, MCP both ways | child, connected and A2A agents |
| Billed by | tasks | credits | executions (Cloud); free self-hosted | licences and messages |
| Sensitive data | goes to Zapier and the model provider | goes to Make and the model provider | can stay on your server with a local model | stays inside the Microsoft tenant |

For research data the last row matters most: if a workflow touches identifiable
participant data, check your ethics approval and data-protection rules before sending
anything to a cloud platform (Course A7.8). Self-hosted n8n with a local model (Course D0)
keeps everything on your own hardware.

### The worked example as a no-code workflow

The pipeline that A5.6 builds in Python can be drawn on an n8n canvas, node by node:

| A5.6 step | n8n node |
|---|---|
| run every Monday | Schedule Trigger |
| planner writes queries | AI Agent (Structured Output Parser: a list of 3 strings) |
| one search per query | Split Out, then HTTP Request to `api.openalex.org/works` |
| merge and remove duplicates | Merge; Remove Duplicates |
| you approve the list | Gmail or Slack node, operation *Send and Wait for Response* |
| router | AI Agent (one word), then Switch |
| extractor | AI Agent with a Structured Output Parser, once per item |
| checker | Code node (the same check as `check_extraction` in Python) |
| writer and reviewer | two AI Agents and an If node that loops back, with a counter |
| report | Google Docs, Notion, email or a file node |

### A real n8n workflow you can import and run

[`code/n8n/a5_paper_digest.json`](../code/n8n/a5_paper_digest.json) is a shorter version of
the worked example as an n8n workflow: eleven nodes, two of them AI agents.

```
Start -> Search OpenAlex -> One item per paper -> Rebuild abstract -> Extractor agent -> Checker (code) -> Collect the facts -> Writer agent
                                                                          |  model (sub-node)                                         |  model (sub-node)
                                                                          |  Structured output (sub-node)
```

| Node | Type | What it does |
|---|---|---|
| Start | Manual Trigger | replace with a Schedule Trigger to run every Monday |
| Search OpenAlex | HTTP Request | `GET api.openalex.org/works` with `search`, `filter`, `per_page=5` and `select` as query parameters |
| One item per paper | Split Out | turns the `results` list into five items, so every later node runs five times |
| Rebuild abstract | Code (JavaScript, once per item) | OpenAlex stores abstracts as word positions; this rebuilds the text and gives each paper a key, W1 to W5 |
| Extractor agent | AI Agent | the extractor brief as **System Message**, the abstract as the prompt, **Require Specific Output Format** on |
| Model for extractor | OpenAI Chat Model (sub-node) | any OpenAI-compatible endpoint; here the credential's Base URL points to the local model from Course D0 |
| Structured output | Structured Output Parser (sub-node) | a JSON Schema: `n_participants` (integer or null), `population`, `evidence` |
| Checker (code) | Code | the same rule as in Python: the quote must be in the abstract and contain the number; it reads the abstract back from an earlier node with `$('Rebuild abstract').item.json` |
| Collect the facts | Aggregate | merges the five items into one list (the "merge" half of the parallel pattern) |
| Writer agent | AI Agent | gets only the checked rows and writes the paragraph |

### Screen by screen: installing n8n, importing the workflow and running it

These screenshots are from n8n 3, the current major version, run on our own machine with a
test login that exists only there. Since version 3, n8n is installed with **Docker**;
the older `npm install n8n` / `npx n8n` route is no longer supported.

**1. Install and start n8n.** Install Docker Desktop, then in a terminal:

```bash
docker volume create n8n_data
docker run -it --rm --name n8n -p 5678:5678 -e GENERIC_TIMEZONE="America/Phoenix" -e TZ="America/Phoenix" \
  -e N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true -v n8n_data:/home/node/.n8n n8nio/n8n
```

The volume `n8n_data` is where your workflows, credentials and run history live; it
survives restarts. Use your own time zone name. Open `http://localhost:5678`.

**2. Create the owner account.** The first screen asks for an email, a name and a password.
This account exists only in your own n8n; nothing is sent to n8n the company unless you tick
the box for product updates (leave it unticked).

![n8n owner setup](../images/a5_n8n_01_owner_setup.png)

**3. Import the workflow.** Create a new workflow, open the **⋯** menu next to its name at the
top, choose **Import from File**, and pick `code/n8n/a5_paper_digest.json`. The canvas shows the eleven nodes. Main nodes sit
on the line and pass items left to right; the round **sub-nodes** below an AI Agent
(model, memory, tools, output parser) plug into its slots and are not steps of their own.

**4. Where agent nodes come from.** Press **N** (or the **+** at the top right) and type
"AI Agent". Three entries matter for multi-agent work:

![Searching the node panel for AI Agent](../images/a5_n8n_02_node_search.png)

1. **AI Agent**: a main node with a model, a brief and tools: one agent in the flow.
2. **Message an Agent** (marked Preview): in n8n's words, "Send a message to a n8n agent":
   a newer way for a workflow to hand work to an agent defined elsewhere in n8n.
3. **AI Agent Tool**: an agent that plugs into another agent's *Tool* slot: the
   orchestrator-workers pattern (A5.2) on one canvas.

**5. The agent's settings.** Double-click **Extractor agent**:

![The Extractor agent's parameters](../images/a5_n8n_03_agent_settings.png)

1. **Prompt (User Message)**, set to *Define below*: `Abstract: {{ $json.abstract }}`. The
   part in double braces is an **expression**: n8n replaces it with the `abstract` field of
   the item that arrives, so each of the five papers gets its own prompt.
2. **Require Specific Output Format** is on, so the answer must pass through an output
   parser. (The yellow notice appears whenever the switch is on; ours is connected on the
   canvas.)
3. **System Message**: the extractor's brief, word for word as in the Python pipeline.
4. **Max Iterations**: the loop limit, here 3. This agent has no tools, so it answers in one
   round; with tools, this number stops an agent that keeps calling them.
5. The slots: **Chat Model** (required), **Memory**, **Tool**, **Output Parser**.

**6. The model.** Double-click **Model for extractor**:

![The chat model sub-node](../images/a5_n8n_04_model.png)

1. **Credential**: where the key and address live. Create one of type *OpenAI*; for the
   OpenAI service paste your key; for a local or other OpenAI-compatible server, change the
   credential's **Base URL** (ours is `http://127.0.0.1:8001/v1`, the D0 server).
2. **Model**, *By ID*: `local` for the D0 server, or a model name such as one listed in your
   provider's documentation.
3. **Sampling Temperature** 0, so repeated runs give the same answer.

Our model nodes use node version 1.2, which calls the Chat Completions API. If you add a
fresh OpenAI Chat Model node, its *Use Responses API* switch is on by default; turn it off
for local servers, which usually offer only Chat Completions.

**7. The output parser.** **Structured output** holds a JSON Schema: `n_participants` is an
integer or null, `population` a string, `evidence` a string or null. Leave **Auto-Fix
Format** off while you learn: it asks the model again when the output does not fit, which
hides how often that happens.

![The Structured Output Parser](../images/a5_n8n_04b_parser.png)

**8. Run it.** Press **Execute** at the bottom of the canvas. While a node works, its border
spins and the **■** button stops the run:

![A run in progress](../images/a5_n8n_05_running.png)

1. The extractor's model is working (five calls, one per paper).
2. Stop the execution.

When it finishes, every node has a green tick and every connection shows how many items
passed:

![The finished run](../images/a5_n8n_06_run_done.png)

1. The trigger sent 1 item.
2. *One item per paper* turned the search result into **5 items**; from here each node runs
   five times. That is the parallel pattern without any extra work.
3. The **Extractor agent** ran once per item.
4. Its sub-nodes show **✓5**: five model calls and five parsed outputs.
5. *Collect the facts* turned five items back into 1, so the **Writer agent** ran once.
6. **Execute** runs the whole workflow again.

**9. Read what each step did.** Double-click a node after a run and you see its input on
the left, its settings in the middle and its output on the right. The checker:

![The checker's input, code and output](../images/a5_n8n_07_checker.png)

1. Input: the extractor's parsed output for the current item (here 20, "Twenty young
   normal-hearing participants...").
2. **Mode** *Run Once for Each Item*: the code sees one paper at a time as `$json`.
3. The code: it reads the abstract back from an earlier node with
   `$('Rebuild abstract').item.json` and applies the same rule as the Python checker.
4. Output as a table: W1 and W2 passed with their numbers; W3 and W4 have `null`.

And the writer:

![The writer's input and output](../images/a5_n8n_08_writer.png)

1. Input: the collected facts.
2. The prompt expression sends only rows with `checked = true`, and only four fields.
3. The writer's brief.
4. The output paragraph.

The same workflow also runs without a browser, which is how you would schedule it on a
server: `n8n import:workflow --input=a5_paper_digest.json`, then `n8n execute --id=...`.
Our output from that route is in `code/n8n/run_output.txt`; the browser run above gave the
same extractions and the same paragraph:

```
Checker (code):  W1 2025 n=20 checked   W2 2022 n=18 checked   W3 2009 none reported
                 W4 2024 rejected (the same paraphrased quote the Python checker rejected)
                 W5 2020 n=19 checked
Writer agent:    "The studies tested a total of 57 participants: 20 in the 2025 study [W1],
                  18 in the 2022 study [W2], and 19 in the 2020 study [W5]. ..."
```

Same model, same checker, same result for the extraction. But look at the writer: "a total
of 57 participants" is 20 + 18 + 19, a number that appears nowhere in the facts and means
nothing scientifically (three separate samples do not add up to one). The Python pipeline
has a reviewer step whose code check rejects any number not in the facts; this short n8n
version does not, so the error went straight through. Adding it is an exercise below: a
Code node after the writer with the same number check, and an If node that loops back to
the writer with the problems, with a counter so it stops after three rounds.

## Hands-on

1. Take your design sheet from A5.1. Mark each step with the box type from the first table
   of this lesson.
2. Build the first three steps on the platform you have access to: a schedule trigger, an
   HTTP request to OpenAlex
   (`https://api.openalex.org/works?search=speech%20envelope%20EEG&per_page=5`), and one AI
   step that writes a one-line summary of each title.
3. Add a human approval before anything is sent to anyone.
4. Open the run history and find, for one run, the exact text the AI step received and
   returned. If you cannot find it, the workflow is not ready to trust.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| One huge AI step that "does everything" | unpredictable, impossible to debug | several small steps with narrow briefs, as in A5.2 |
| No loop limit on an agent | a run burns through your tasks or credits | set Max Iterations, task limits and per-run caps |
| Approval only at the end | the agent has already sent or deleted something | approval on each risky tool |
| Personal account credentials in a shared workflow | everyone acts as you | a service account with narrow permissions |
| Participant data through a cloud platform | possible breach of consent and data protection | self-host, de-identify, or keep that step out of the workflow |

## Exercises

1. Which of the seven patterns are Zapier's Paths, Make's Iterator plus Aggregator, and
   n8n's AI Agent Tool?
2. Your department uses Microsoft 365 and forbids sending data to new cloud vendors. Which
   platform do you use, and which of the four ways of connecting agents is available?
3. Add the reviewer to the n8n workflow: a Code node that lists every number in the
   writer's paragraph that is not in the facts, an If node that sends the paragraph back to
   the writer with that list, and a counter that stops after three rounds. Run it and check
   that "57" is caught.
4. Estimate the monthly usage of the A5.6 workflow (one run a week, about 25 papers) on a
   platform that bills per action and one that bills per execution.

## Read more

- Zapier help: *AI by Zapier*, *Zapier MCP*, pricing and task usage.
- Make help: *Make AI Agents*, *How features use credits*.
- n8n docs: *AI Agent node*, *Tools Agent*, *AI Agent Tool*, *MCP Server Trigger*.
- Microsoft Learn: *Add other agents* and *Multi-agent patterns* in Copilot Studio.

**Next:** [A5.4 Agent workflows in code: the frameworks side by side](04-workflows-in-code-frameworks.md)
