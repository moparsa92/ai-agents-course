# A8 · Business agents at work: Microsoft 365 Copilot, Salesforce Agentforce, Glean

## In plain words

Most agents a company buys aren't built from scratch. They come inside the software the
company already pays for: the mail and documents suite, the customer database, the
enterprise search. When a job advert asks for "experience with Copilot, Agentforce or Glean",
it means this: you know what these products can reach, how they decide what to do, how to
build a small agent in them, and how to keep them from leaking what they shouldn't.

This lesson has no screenshot walk-throughs, unlike A1 to A5, because each of these products
needs an organisation's paid tenant and an administrator. Instead it explains how each is
built, using the vendors' own documentation, and gives you a small program that reproduces
the one mechanism all of them depend on: search that respects permissions.

## The diagram

![Inside a business agent](../figures/business-agent-parts.png)

Every business agent has the same five parts:

1. **Connectors** pull content from mail, files, chat, the customer database (CRM), ticket
   systems and so on.
2. **An index with permissions** stores that content (as text, as embeddings for semantic
   search, and as a graph of people, projects and links) together with *who may read each
   item*. This is the part that took the vendors years.
3. **The agent loop** routes a request to the right skill, retrieves only what *this user*
   may see, calls a model, possibly calls an action, checks the answer is grounded in what
   was retrieved, and repeats. It is the loop from Course C2 with a retrieval step from C3.
4. **Actions** change things: update a record, send a mail, open a ticket, start a workflow.
   Most products let an administrator require approval for these.
5. **Guardrails and audit**: contractual promises about data retention and training,
   checks on the output, and logs an administrator can read.

## Microsoft 365 Copilot

**What it reaches.** Your organisation's Microsoft 365 data through Microsoft Graph: Outlook
mail and calendar, Teams chats and meetings, SharePoint and OneDrive files, plus other
sources an administrator connects. It works inside Word, Excel, PowerPoint, Outlook and Teams,
and in its own chat app. It answers only from content the signed-in user already has
permission to open.

**Agents built by Microsoft.** Microsoft's support page lists, among others:

| Agent | What it does |
|---|---|
| **Researcher** | searches large sources, inside and outside the organisation, and writes a cited report: deep research (A2.1) over work data |
| **Analyst** | turns raw data into insights, charts and forecasts, by writing and running code: the coding-agent idea (A3) for spreadsheets |
| Visual Creator, Idea Coach, Writing Coach, Prompt Coach, Learning Coach, Career Coach | narrower helpers; the coaches appear only after you add them from *All agents* |

Availability depends on the licence and on whether an administrator enabled each agent.

**Building your own.** Two levels. Inside the Copilot app, a simple agent builder lets anyone
describe an agent in plain language, attach SharePoint sites or files as knowledge, and share
it. For anything with actions, triggers or multiple agents, there is **Copilot Studio**, which
you met in A5.3: topics, tools (connectors and flows), knowledge, child and connected agents,
and publishing to Teams, websites and other channels.

**The risk everyone underestimates.** Copilot doesn't change permissions; it makes them
visible. A salary spreadsheet that was shared with "everyone in the organisation" years ago,
and never found because nobody searched for it, is one question away. Microsoft's own
deployment guidance starts with finding and fixing overshared content before switching
Copilot on. The demo at the end of this lesson shows exactly why.

## Salesforce Agentforce

**What it reaches.** The customer data in Salesforce (accounts, cases, opportunities), data
unified in Salesforce's data platform (Data 360), and anything exposed as an action.

**How it decides.** Salesforce's own guide to its reasoning engine describes a loop you can
now recognise:

1. The **Agent Router** classifies the user's message into one **subagent**, using only each
   subagent's name and classification description (subagents were called *topics* until
   recently, and the router the *topic selector*; older documentation still uses those names).
2. The chosen subagent's scope, **instructions** and **actions** are added to the prompt with
   the message and the recent conversation.
3. The model decides whether to call an action or reply.
4. An action's result goes back to the model, and the loop repeats until it can answer.
5. A **grounding check** runs before the reply is sent; if it fails, the agent retries and may
   fall back to a standard refusal.

**Filters** are deterministic gates on top: for example, account actions stay hidden until
the customer is authenticated. That is the same idea as A5's "code checks before model
checks". Salesforce's newer builder adds **Agent Script**, a way to write parts of the flow
as fixed logic while the model handles the rest ("hybrid reasoning"), because instructions
alone are interpreted by the model and outcomes can vary.

**Actions** are built from what a Salesforce team already has: Flows, Apex code, prompt
templates and APIs. The **Einstein Trust Layer** covers zero data retention with the model
providers, toxicity detection, secure retrieval and grounding; a **Testing Center** generates
test conversations and checks guardrails.

**Cost model.** Salesforce publishes its prices, and they show how agent pricing works in
practice: a free tier to start building; customer-facing conversations at $2 each; or **Flex
Credits** at $500 per 100,000, where each action uses 20 credits (about 10 cents an action)
and a voice action 30; or per-user add-ons. Check the current page before quoting these, but
remember the shape: per conversation, per action, or per seat. It decides which designs are
affordable. An agent that calls five actions per answer costs five times as much under
action pricing.

## Glean

**What it is.** Enterprise search first, agents second. Glean's selling point is its index:
it lists more than 275 connectors, keeps each source's permissions, and builds a graph of
people, documents and activity to rank results ("permissions-enforced enterprise search").

**Agents.** A builder for agents that plan, retrieve from the index, and act through
connected systems, plus orchestration that routes tasks between agents and a library of
ready-made agents.

**Interoperability.** Glean runs **MCP servers** (Course C5), so an assistant such as Claude
or ChatGPT can search a company's Glean index with the user's own permissions, and Glean can
in turn call remote MCP servers as tools. This is the direction the whole market is moving: the
index stays where it is, and many agents reach it through a standard protocol.

## Others you will hear about

| Product | Maker | In one line |
|---|---|---|
| Gemini Enterprise (formerly Google Agentspace) | Google | agents and search over Google Workspace and connected apps; the platform side is E3 |
| Now Assist and AI Agents | ServiceNow | agents over IT, HR and service tickets |
| Joule | SAP | an assistant and agents over SAP's business data |
| Amazon Quick Suite | AWS | agents, research and automation over company data, alongside Bedrock (E1) |
| ChatGPT Enterprise, Claude for Work | OpenAI, Anthropic | general assistants with connectors to company data (Google Drive, SharePoint, Slack, and MCP) |

## Side by side

| | Microsoft 365 Copilot | Salesforce Agentforce | Glean |
|---|---|---|---|
| Home data | Microsoft 365 (Graph) | Salesforce CRM, Data 360 | whatever its 275+ connectors index |
| Built-in agents | Researcher, Analyst, coaches | service, sales and industry agents | a library of agents |
| Build your own | agent builder in the app; Copilot Studio | Agentforce Builder, Agent Script | agent builder |
| How the loop is controlled | Copilot Studio topics and tools | router → subagent → instructions and actions; filters; scripts | agent steps and orchestration |
| Open protocols | MCP and A2A in Copilot Studio (A5.3) | MCP support announced for actions | MCP servers and client |
| Typical buyer | IT, for everyone | sales and service | IT and knowledge management |

## Hands-on · The permission index in 80 lines

[`code/permission_index.py`](../code/permission_index.py) builds a tiny search index over six
documents from an imaginary research institute, each with a list of readers. It searches
three ways: without permissions, and as three different users.

```bash
cd code
python permission_index.py
```

```text
query: 'EEG speech study participants'
  no permission filter     : [('participant-list', 0.36), ('ethics-approval', 0.33), ('seminar-notes', 0.18)]
  as student                : [('ethics-approval', 0.33), ('seminar-notes', 0.18), ('protocol-eeg-v3', 0.05)]
  as pi                     : [('participant-list', 0.36), ('ethics-approval', 0.33), ('seminar-notes', 0.18)]
  as visitor                : [('seminar-notes', 0.18), ('salary-review', 0.05)]

query: 'salaries of the EEG lab'
  no permission filter     : [('grant-budget', 0.46), ('salary-review', 0.23), ('seminar-notes', 0.16)]
  as student                : [('salary-review', 0.23), ('seminar-notes', 0.16), ('ethics-approval', 0.11)]
  as pi                     : [('grant-budget', 0.46), ('salary-review', 0.23), ('seminar-notes', 0.16)]
  as visitor                : [('salary-review', 0.23), ('seminar-notes', 0.16)]
```

Three things to read in it:

1. **Without the filter, the participant list with names and birth dates is the top hit for
   anyone.** That is what an agent would put into its context window and quote. The filter
   has to run *before* retrieval results reach the model; asking the model "don't show
   private things" is not a control.
2. **With the filter, each user sees only what they could already open.** The student never
   sees the participant list or the budget; the principal investigator sees both.
3. **The filter can't fix a wrong permission.** The salary review was shared with
   "everyone" by mistake, so the student and even an outside visitor find it, correctly by
   the rules. Every business-agent rollout runs into this. The fix is in the file's sharing
   settings, not in the agent.

## What companies ask for, and what to be able to say

| They ask | What it means | Where in this course |
|---|---|---|
| "Copilot / Agentforce / Glean experience" | you know the five parts, can build a small agent, and know the risks | this lesson, A5.3 |
| "RAG over enterprise data" | retrieval with permissions, chunking, evaluation | C3, C8 |
| "agent orchestration", "multi-agent" | routers, handoffs, agents as tools | A5, C6 |
| "MCP / A2A" | the protocols these products use to connect | C5, E4 |
| "responsible AI", "governance" | data residency, retention, audit, approval for actions | C9, A7.8 |
| "measure the value" | evaluation on real tasks, cost per action or conversation | C8, A6.3 |

## Common mistakes

| Mistake | Better |
|---|---|
| switching on an enterprise agent before fixing oversharing | audit sharing first; the agent will find everything a user can open |
| treating instructions as rules | instructions are read by a model; use filters, scripts or code for anything that must always hold |
| choosing an agent design without looking at the price model | count actions or conversations per task before building |
| assuming Copilot, Copilot Studio and GitHub Copilot are one product | they are different products (A6.2) |
| connecting a lab's research data to a business agent without checking the ethics approval | A7.8 applies here too |

## Exercises

1. In `permission_index.py`, give the visitor access only to `seminar-notes`. Then fix the
   salary review's readers. Which of the two changes would you make in a real organisation,
   and who would make it?
2. Agentforce charges about 10 cents per action under Flex Credits. Design an agent that
   answers "what is the status of my order?" with two actions, and one that uses five.
   What is the cost difference for 100,000 questions a month?
3. Write the subagent list (name, classification description, two actions each) for an
   agent that helps participants in a research study: booking sessions, directions to the
   lab, payment questions. Which actions need a filter, and on what?

## Read more

- Microsoft support: *Agents built by Microsoft* (Microsoft 365 Copilot).
- Salesforce: *How Agentforce Works*, the *Agentforce Guide to Hybrid Reasoning, Script,
  Subagents, and Actions*, and the Agentforce pricing page.
- Glean: product pages for Agents and the Knowledge Graph; developer guide to the Glean MCP
  server.

**Back to:** [Course A8 overview](../README.md) · **Test:** [A8 test](../test.md)
