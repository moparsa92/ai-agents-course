# A6.2 · Choosing a tool by the job

## In plain words

People usually ask "which AI is best?". That question has no stable answer, because the
models change every few months and the leader changes with them. A better question is
"what kind of tool does this job need?". The kinds of tools change slowly. A chat assistant,
a research agent, a coding agent, a browser agent, a workflow and a framework each have a
different loop, different powers and different risks, and those differences stay true when
the brands change.

This lesson gives you a decision path, a map of the tools by job, the five criteria that
decide between tools of the same kind, and twelve real situations from a neuroscience or
speech lab with the choice made for each.

## The decision path

![Six questions that choose the kind of tool](../figures/decision-path.png)

Ask the questions in this order, because the earlier ones override the later ones.

1. **Data you may not share comes first.** If the input contains participant data,
   unpublished results or anything covered by your ethics approval, the rest of the
   questions don't matter until this one is solved. Use a model that runs on your own
   machine (Course D0 serves one on a laptop) or a tool your institution has approved under
   a data agreement (Track E shows the cloud versions).
2. **Repetition turns a chat into a workflow.** If you will do the same thing every week,
   build it once (Course A5) so that every run is the same and every hand-over is saved.
3. **Running code needs a coding agent.** A chat assistant that runs code in a sandbox is
   fine for one plot. For anything in a repository, with tests, use a coding agent (A3).
4. **Clicking needs a browser agent,** and a browser agent needs the most care (A4). Use one
   only when there is no API or download link.
5. **Many unknown sources need deep research** (A2.1), followed by checking every reference.
6. **Known documents need a grounded notebook** (A2.2), which answers only from what you
   gave it and points to the passage.

If all six answers are no, a chat assistant is the right tool, and it is the cheapest one.

## The map: kinds of tools, with the names you will hear

| Kind | What its loop does | Names | Course |
|---|---|---|---|
| Chat assistant | reads your message, may search or run code, answers | ChatGPT (OpenAI), Claude (Anthropic), Gemini (Google), Microsoft Copilot, Grok (xAI), Le Chat (Mistral), DeepSeek, Meta AI | A1 |
| Answer engine | searches first, writes an answer with citations | Perplexity, Google AI Mode, Copilot search | A2 |
| Deep research agent | plans, runs many searches, reads, writes a long report | ChatGPT deep research, Gemini Deep Research, Claude Research, Perplexity Research | A2.1 |
| Grounded notebook | answers only from the sources you uploaded | NotebookLM, ChatGPT and Claude Projects with files | A2.2 |
| Literature tools for science | search and extract from the scholarly record | Elicit, Consensus, scite, Semantic Scholar, OpenAlex (a database, not an agent) | A2, A7.3 |
| Coding agent | reads a repository, edits files, runs commands and tests | Claude Code, OpenAI Codex, GitHub Copilot agent, Gemini CLI, Grok Build (formerly Cursor), Devin and Windsurf (Cognition) | A3 |
| Browser and computer agent | sees a screen, clicks and types | Claude in Chrome, ChatGPT with a cloud browser, Perplexity Comet, Manus, computer-use APIs | A4, C7 |
| No-code workflow | runs a fixed graph of steps, some of them agents | n8n, Make, Zapier, Microsoft Power Automate and Copilot Studio | A5 |
| Agent framework | the building blocks to write your own agents and workflows in code | LangGraph, CrewAI, Microsoft Agent Framework, OpenAI Agents SDK, Claude Agent SDK, Google ADK, LlamaIndex, Pydantic AI, smolagents, DSPy, AWS Strands | Track D |
| Cloud agent platform | hosts, scales, secures and monitors agents | Amazon Bedrock AgentCore, Microsoft Foundry Agent Service, Gemini Enterprise Agent Platform | Track E |
| Business agent | an assistant over the company's own mail, files and records | Microsoft 365 Copilot, Salesforce Agentforce, Glean | A8 |
| Research system | plans and runs a long scientific investigation | Kosmos (Edison Scientific, spun out of FutureHouse), Google's AI co-scientist, Sakana's AI Scientist | A7.1 |
| Your own agent | the loop you write yourself, with your tools | built from scratch in Track C | C1–C12 |

Two names cause confusion. **Copilot** is several products: Microsoft Copilot (the chat
assistant in A1), Microsoft 365 Copilot (the business agent in A8), GitHub Copilot (the
coding agent in A3) and Copilot Studio (the agent builder in A5). **Agent** is used for
everything from a chat with one tool to a system that runs for hours. When a vendor says
"agent", ask the three questions from Course 0: what does the model decide, what tools can
it call, and when does it stop?

## Five criteria for choosing between tools of the same kind

Once you know the kind, these decide the product.

### 1. Where the data goes

This is the criterion scientists most often skip, and the one with real consequences.

| Question | Why it matters |
|---|---|
| Is the plan a consumer, business, enterprise or education plan? | On the consumer plans of ChatGPT, Claude and Gemini there is a setting that decides whether your chats may be used to improve the models. On business, enterprise and education plans the default is that they are not. Check the current data-controls page of the tool you use; the wording changes. |
| Does your ethics approval or consent form allow it? | "Not used for training" is not the same as "allowed for participant data". Your approval may forbid sending identifiable data to any outside service. |
| Where is it processed? | GDPR and many institutional policies care about the country. Cloud platforms (Track E) let you choose a region; consumer apps usually don't. |
| Who else can see it? | Shared links, connected apps and browser agents can expose more than you meant. |

The safe default for anything sensitive: a local model, or de-identified data, or both.

### 2. Whether you can check the answer

Prefer the tool that shows its work in a form you can check: the files it opened (Claude in
A1), the passage in your PDF (NotebookLM), the code it ran, the test that passed (A3). A tool
that only gives citations to web pages leaves the hardest part of the check to you.

### 3. Whether you can repeat it

Science needs the same input to give the same output, or at least a record of what
happened. Chat apps change their model without telling you and keep no reusable record of
the run. A workflow or a script with a fixed model version, fixed settings and a trace file
(A5) can be repeated and audited. If a result goes into a paper, it should come from the
second kind.

### 4. What it costs, in money and in your time

Count the whole cost: the subscription or the per-token price, and the time you spend
checking. The 13-minute deep research run in A2 that produced five errors in two rows was
cheap in money and expensive in checking. A free local model that is slower but runs inside
a checked workflow may cost less overall.

### 5. How much it can do without asking

Autonomy is a risk setting, not a feature to maximise. Reading is low risk; writing files is
medium; sending, submitting, deleting, paying and anything on a live website is high. Choose
the tool and the permission mode that gives the agent only what the job needs (A3 permission
modes, A4 rules, C9 safety).

## Twelve situations from a lab

| Situation | Kind of tool | Why, and the check |
|---|---|---|
| "What is a temporal response function?" | chat assistant | a concept question; check against one review paper |
| "Which open EEG datasets have natural speech?" | chat assistant with search, then your own count | A1 showed the counts need checking against the files |
| "What has been published on TRFs in noise since a given study?" | deep research, then a notebook | check every reference with the A2 script |
| "Compare the methods of these 30 papers" | grounded notebook, or a workflow for a table | A2.2 for questions; A5 and A7.3 for a table with checks |
| "Turn my EEGLAB scripts into MNE-Python" | coding agent | tests that compare outputs on the same file (A7.5) |
| "Why does my ICA reject different components each run?" | coding agent, or a chat assistant with the code | the random seed is the usual answer; check by fixing it |
| "Download every recording from a portal with no API" | browser agent, read-only, clean profile | count the files you got against the portal's list |
| "Tell me every Monday about new speech EEG datasets" | workflow on a schedule | log every run; compare with a manual search once a month (A7.6) |
| "Summarise the recordings of our participants" | local model | identifiable data never leaves the machine (D0) |
| "Recompute the statistics in this draft" | coding agent or chat assistant with code | the numbers are recomputed by code, not by the model (A7.4) |
| "Build an assistant that answers lab members' questions about our protocols" | framework plus retrieval | Track C3 and Track D; evaluate on real questions (C8) |
| "Run that assistant for the whole department" | cloud agent platform | identity, logging and data region (Track E) |

## Common mistakes

| Mistake | Better |
|---|---|
| choosing the "best model" from a leaderboard | choose the kind of tool for the job, then test two products on your task (A6.3) |
| using a chat app for a result that goes into a paper | a script or workflow with a fixed model and a saved trace |
| pasting participant data into a consumer app | de-identify, use a local model, or use an approved enterprise tool |
| giving a browser agent your everyday browser | a separate profile without bank, health or university log-ins |
| assuming "Copilot" means one product | name the product: Microsoft Copilot, Microsoft 365 Copilot, GitHub Copilot, Copilot Studio |

## Exercises

1. Take three tasks from your last week of work. Run each through the six questions. Which
   kind of tool did each need, and which did you use?
2. Find the data-controls page of the assistant you use most. Write down, in one sentence
   each, whether your chats can be used for training and how to change it.
3. One of the twelve situations above is close to your work. Write the check you would run
   on the tool's answer before you trusted it.

**Next:** [A6.3 Testing tools on your own tasks](03-testing-tools-on-your-tasks.md)
