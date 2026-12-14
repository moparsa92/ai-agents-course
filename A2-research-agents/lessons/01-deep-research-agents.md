# Lesson A2.1 · Deep research agents: ChatGPT, Gemini, Perplexity and Claude on one real question

*The screens below come from free personal accounts (ChatGPT, Gemini), a Claude Pro
account, and Perplexity used without signing in, all in Chrome on Windows. My name,
photo and private chats are blurred. These products change every few weeks, so if a
button has moved, look for the same words.*

## In plain words

A normal chat answer comes from one model call, maybe with one quick web search.
A **deep research** run is different. The assistant writes a research plan, sends out
searches (often several at once), opens and reads dozens of pages, writes a long report
and attaches a link to each claim. It takes minutes instead of seconds and costs many
times more compute, which is why free plans allow only a few runs.

That makes deep research the closest thing to a junior research assistant that most
people can use today. It also makes it dangerous in a specific way. The report *looks*
like a literature review, with tables, citations and confident numbers, so it is very
tempting to copy a number from it into a paper. This lesson shows you exactly how far
that trust can go.

I gave the same question to four tools:

> *In EEG studies of healthy adults listening to continuous natural speech, what peak
> latencies (in ms) have been reported for the temporal response function (TRF) to the
> speech envelope? Build a table with one row per study: first author and year, journal,
> number of participants, EEG channels, stimulus, the peak latencies reported, and
> whether the data are openly available (with the dataset link). Only include studies
> you can link to. Say clearly where studies disagree.*

I chose it because every part can be checked: a paper either reports 40 participants or
it doesn't, and a peak is either at 203 ms or at 218 ms. I then checked the answers
against the papers themselves, against Crossref, and against the OpenNeuro dataset we
analysed in Track C.

**What you will learn:** how a deep research agent works inside; every control in
ChatGPT, Gemini, Perplexity and Claude that matters for research; what each tool got
right and wrong on the same question; and a small Python script that checks a report's
references for you.

## The diagram

![Inside a deep research run](../figures/deep-research-inside.png)

Read it left to right, then down.

1. **Your question becomes a plan.** The model rewrites your question as a list of
   steps. ChatGPT and Gemini *show you the plan first* and let you edit it. This is the
   cheapest moment to fix a misunderstanding, so read it.
2. **A lead agent splits the work.** In Anthropic's published design a lead agent
   ("orchestrator") hands sub-questions to several worker agents that run in parallel,
   and keeps the plan in a memory store because the conversation gets too long.
3. **Workers loop: search, open, read, search again.** This is the agent loop from
   [Lesson 0.1](../../00-start-here/lessons/01-what-is-an-agent.md) with web tools. Each
   worker has its own context window and sends back a compressed summary, not
   everything it read.
4. **The lead agent writes the report.** This is the step where facts from two
   different papers can end up in one table row. You will see that happen below.
5. **Citations are attached.** Each sentence is matched to a page the agent read. A
   working link proves the page exists. It does **not** prove the page says the sentence.
6. **You check it.** Nobody else will.

## How it works inside

**It is the same model you chat with, run for much longer.** Nothing magic is added.
The difference is the loop, the tools and the budget. In Anthropic's write-up of its
multi-agent research system, the multi-agent version used about **15 times** the tokens
of a normal chat, and on their browsing benchmark the amount of tokens spent explained
about **80%** of the difference in scores between runs. In other words, a big part of
"deep" is simply "allowed to read much more". Their lead agent was told to scale effort
to the question: one agent and a handful of tool calls for a simple fact, ten or more
sub-agents for a complex review.

**Some systems are trained for this job.** OpenAI says its deep research model was
trained end to end with reinforcement learning (Lesson B6) on hard browsing and
reasoning tasks, with a browser and Python as tools, and that a run takes 5 to 30
minutes. OpenAI also lists the limitations plainly: it can hallucinate, it can struggle
to tell an authoritative source from a rumour, and it often fails to convey how
uncertain it is. Keep that last point in mind for the results.

**Gemini's version is also an API.** Google sells the same agent to developers through
its Interactions API. It runs in the background (you start it, then poll for the
result), it can use Google Search, URL reading, code execution and your own file
stores, and it has a *collaborative planning* mode where you approve the plan before it
runs. That is the same plan, edit, start sequence you click through below. Course C
shows you how to build this loop yourself.

**Why the citations can be wrong even when every link works.** Look at step 5 again.
The model writes text first and the citation step pairs each sentence with something it
read. If the writer merged two papers, the citation step can still find a page that
supports *part* of the sentence. So a report can be fully "cited" and still contain a
row that no single paper supports.

| | Chat with web search (Course A1) | Deep research (this lesson) | Grounded notebook (NotebookLM, Lesson A2.2) |
|---|---|---|---|
| What it reads | a few pages it finds | dozens to hundreds of pages it finds | only the files you give it |
| Time | seconds | minutes | seconds |
| Plan you can edit | no | yes (ChatGPT, Gemini) | no |
| Free-plan limit | generous | a few runs, then a wait | generous |
| Best for | a quick fact | a first map of a field | questions about papers you already chose |
| Main risk | shallow | confident, merged or wrong details | misses everything outside your files |

## Step 1 · ChatGPT deep research

### Turning it on

![ChatGPT + menu](../images/a2_chatgpt_01_plus.png)

1. **+** opens the tool menu.
2. **Deep research** switches the next message into a research run. A blue *Deep
   research* label appears in the box to show it is on.
3. **Web search** is the ordinary quick search from Lesson A1.1. Don't confuse the two.
4. **Think** is a longer-reasoning mode for a normal answer. It does not browse more.

### The plan

![ChatGPT research plan](../images/a2_chatgpt_04_plan.png)

After a few seconds ChatGPT showed this card instead of an answer.

1. **The plan**: a title and five steps. Mine were: search for EEG TRF studies, extract
   the latencies, collect sample size, channels and data links, build a comparison
   table, cite everything.
2. **Edit** lets you change the plan in words, for example "only peer-reviewed
   journals" or "include MEG". Use it.
3. **Cancel** stops before any research is spent.
4. **Start** begins the run. The small number on the button is a countdown: if you do
   nothing, the run starts by itself when it reaches zero.

### While it works

![ChatGPT research in progress](../images/a2_chatgpt_06_progress.png)

1. Each step gets a tick when it is done.
2. The progress bar.
3. The square stops the run.
4. **Update** lets you add an instruction while it is running ("also check OpenNeuro").

You can close the tab. The run continues on OpenAI's servers, and the result is waiting
in the chat when you come back.

### The result

![ChatGPT finished report](../images/a2_chatgpt_07_done.png)

1. The summary line: **Research completed in 13m · 0 citations**. Notice the zero. I
   asked for linked studies only, and the report came back with no citation links at all.
2. **Download** saves the report.
3. **Expand** opens it in a side panel.
4. The table. It had **two** rows.

![ChatGPT report notes](../images/a2_chatgpt_09_notes.png)

1. **Data availability**: "None of the above studies provide fully open EEG data."
2. **Sources**: "Cited studies and data sources as indicated." No actual list follows.

## Step 2 · Gemini deep research

### Turning it on

![Gemini More tools](../images/a2_gemini_02_more_tools.png)

Open **+**, then **More tools**.

1. **Deep research** is here.
2. **Canvas** is a side document for writing and editing. Gemini can send a finished
   report into it.
3. **Personal Intelligence (Labs)** lets Gemini use your Gmail, Photos and other Google
   data to personalise answers. For research on public literature you don't need it,
   and switching it off keeps your private data out of the run.

![Gemini sources picker](../images/a2_gemini_04_sources.png)

1. The **Deep research** chip shows the mode is on. Click it again to turn it off.
2. **Sources** picks what the agent may read: Google Search (on by default), and,
   if you tick them, your Gmail, Drive and past chats. For a literature question leave
   only Search on. Ticking Gmail on a shared or lab account can pull private messages
   into a report you later share.
3. **Files** attaches your own PDFs, for example the papers you already know, so the
   agent starts from them.

### When it is busy

![Gemini at capacity](../images/a2_gemini_06_capacity.png)

1. On the free plan my first attempt came back with "experiencing unusually high
   traffic". This is common at busy times.
2. **Redo** sends the same request again. It worked a few minutes later.

### The plan

![Gemini research plan](../images/a2_gemini_07_plan.png)

1. Gemini's plan was much more detailed than ChatGPT's. It set inclusion criteria
   (healthy adults, scalp EEG, continuous speech), and it said up front that it would
   separate forward TRF peaks from backward-decoder latencies. That distinction is
   exactly where ChatGPT went wrong.
2. **Edit plan** changes it in words.
3. **Start research** runs it.

### The report

![Gemini report](../images/a2_gemini_08_report.png)

1. The report opens in its own panel.
2. **Contents** jumps between sections.
3. **Share & Export** sends it to Google Docs or copies it.
4. The summary gives the typical shape: a P1 near 50 ms, an N1 near 80 to 120 ms and a
   P2 near 140 to 200 ms, later in attention tasks. That matches the textbook
   picture.

![Gemini table](../images/a2_gemini_09_table.png)

1. Five rows, and where the report could not find a number it wrote "not reported in
   retrieved text" instead of guessing.
2. One honest gap that should not have been one: for a 2022 *Frontiers in
   Neuroscience* paper it wrote "Authors not named in retrieved text" although it had
   the DOI. One look at the DOI gives the first author (Muncke).

At the bottom Gemini listed **38 sources used** and **117 sources browsed but not used**.
After this one run the free plan showed "You've reached your current usage limit" for
several hours.

## Step 3 · Perplexity

![Perplexity home, signed out](../images/a2_perplexity_01_home_signin.png)

1. **Search / Computer**. *Search* is Perplexity's answer engine. *Computer* is its
   agent that does multi-step jobs in a browser (Course A4).
2. **Model** picks the model on paid plans.
3. A sign-in box appears. I closed it. You can ask questions without an account; you
   just don't keep a history.

![Perplexity + menu](../images/a2_perplexity_02_plus.png)

1. **Deep Research** is marked *Included in Pro*, so signed-out users can't run it.
2. **Model Council** sends one question to several models and compares their answers.
3. **Control Browser** hands the task to Perplexity's browser agent.

So the Perplexity answer below is from ordinary *Search*, not deep research. I kept it
because the contrast is useful.

![Perplexity answer](../images/a2_perplexity_05_answer.png)

1. **Finished 20s.** Twenty seconds against thirteen minutes for ChatGPT.
2. The first sentence: it could fully verify only **one** study and left out anything
   it could not confirm. That is exactly what I asked for.
3. **Sources 59** opens the list.

![Perplexity sources](../images/a2_perplexity_06_sources.png)

1. Each source with its site and the passage it used. The first is the mTRF Toolbox
   paper on PubMed Central.
2. **Links** shows the same sources as a plain list.

## Step 4 · Claude Research

![Claude + menu](../images/a2_claude_01_plus.png)

1. In Claude, **Research** is at the bottom of the **+** menu. When it is on, a small
   research icon sits next to the **+**.
2. **+** also attaches files and Google Drive documents for the agent to read first.

![Claude research starting](../images/a2_claude_04_sources_counting.png)

1. Claude started at once, without showing a plan, and the card counted **50 sources**
   in the first 21 seconds. Click the card to watch the searches.
2. The square stops the run.

I stopped this run on purpose. Research uses a lot of a Pro plan's weekly allowance
(Claude shows how much is used under the reply), and this account needed its allowance
for other work. Lesson A1.2 shows a complete Claude Research run on a dataset question,
with its sources panel. On a paid plan, finish the run and check it exactly as below.

## Step 5 · Checking the answers

Here is what I checked, and how. Every check used the original papers or databases,
never another AI answer.

### ChatGPT (free plan): two rows, both with errors

| Claim in the report | What the source says | Verdict |
|---|---|---|
| O'Sullivan et al., *Cerebral Cortex*, 2015 | Real paper (online 2014, in print 2015) | correct |
| N = 34 | 40 participants: 34 recorded with 128 channels and 6 with 160 channels remapped to 128 | **wrong**: it took a subgroup for the total |
| "~203 ms (major attended-stream peak)" | The paper gives three numbers in the 170–250 ms window: reconstruction of the **attended** speech peaked at about 218 ms, reconstruction of the **unattended** speech had a *negative* peak at about 203 ms, and decoding accuracy (telling the two apart) peaked at about 203 ms | **mixed up**: the 203 ms value is not the attended-stream peak |
| Listed as a TRF peak latency | The paper uses a backward decoder (stimulus reconstruction), not a forward TRF. ChatGPT's own notes say so, but the table still lists it as a TRF peak | **category error** |
| "No" open data | The same lab's Dryad record (doi:10.5061/dryad.070jc) contains a *Cocktail Party* experiment. Check its README before you rely on it | probably wrong |
| Wikman et al., *PLOS Biology*, 2022, N = 19, 128 channels, single-speaker audiobook | The only matching paper is Wikman et al., *PLOS Biology*, **2024**, which uses EEG together with fMRI and **audiovisual cocktail-party scenes** | **merged or invented row** |
| 0 citations | The report had no links, despite the instruction | instruction ignored |

Two short rows took 13 minutes and had at least five errors. This is the failure the
diagram warns about at step 4. The model knew the shape of the answer, wrote a
plausible table, and the details came from the wrong place.

### Gemini (free plan): long, careful, mostly right

I checked the existence of every paper in its table and the numbers for the ones I
could open.

* Crosse et al. 2016: components at about **50, 80 and 140 ms**, 32 of 128 channels
  analysed. **Correct.** It also correctly said the toolbox ships a 2-minute example
  recording on GitHub rather than the full dataset.
* Vanthornhout et al. 2019, Orf et al. 2023, Drennan & Lalor 2019 and Herrmann's *eLife*
  paper all exist with the stated journals. *eLife* now publishes reviewed preprints as
  numbered versions (version 1 in 2024, version 2 in 2025), so the year looks different
  depending on which version you cite. That is a real subtlety, not an error.
* It named the openly available Natural Speech dataset (19 adults, 128 channels, *The
  Old Man and the Sea*, on Dryad and as OpenNeuro **ds004408**). These are the numbers we
  measured ourselves from the files in Course C6. **Correct.**
* One study, "Zhang et al. 2023, *NeuroImage*", I could **not** find in Crossref. That
  doesn't make it false, but until you find it yourself, treat that row as unverified.

### Perplexity (signed out, plain search): small but honest

It verified one study fully (Crosse 2016: 50, 80 and 140 ms, again **correct**) and listed
Broderick et al. 2018 with 19 participants and data on Dryad (**correct**). It said it
could not confirm a data link for Crosse 2016, although the toolbox's GitHub page has
the example data, so it missed one thing it could have found. It invented nothing I
could find.

### The scorecard

| | ChatGPT deep research | Gemini deep research | Perplexity search | Claude Research |
|---|---|---|---|---|
| Plan shown before running | yes, editable, auto-starts | yes, editable | no | no |
| Time | 13 min | a few minutes | 20 s | stopped by me |
| Sources listed | 0 | 38 used, 117 browsed | 59 | 50+ in the first 21 s |
| Studies in the table | 2 | 5, plus more in the text | 1 full, 2 partial | – |
| Details I found wrong | at least 5 | 0 of those I checked; 1 study unverified | 0 wrong, 1 miss | – |
| Says when it doesn't know | rarely | yes ("not reported in retrieved text") | yes, in the first line | – |

**Don't turn this into a ranking of the companies.** It is one question, on free plans,
on one day. Paid plans use larger models and longer runs, and a different question could
reverse the order. Course C8 explains why one comparison on one task says very little
(look at the confidence interval for 1 out of 1). What *is* general is the pattern:
fluent tables can hide merged rows, and the tool that admits gaps is easier to trust
than the one that fills every cell.

## Hands-on · Check every reference with a script

Opening every link by hand is slow. The first check, *does this paper even exist with
this author, year and journal*, can be automated. [`code/check_refs.py`](../code/check_refs.py)
asks Crossref, the free registry behind DOIs, for each reference in a simple text file.

Write one reference per line, as the report gives it:

```text
# first author | year | journal | words from the title or topic
O'Sullivan | 2015 | Cerebral Cortex | attentional selection cocktail party decoded single-trial EEG
Wikman | 2022 | PLOS Biology | EEG temporal response function speech audiobook
```

Then run:

```bash
python check_refs.py refs_from_reports.txt
```

Here is the output for the papers named in the three reports
([`code/refs_from_reports.txt`](../code/refs_from_reports.txt)):

```text
FOUND     O'Sullivan | 2015 | Cerebral Cortex | ...
          -> O'Sullivan [2014, 2015] Cerebral Cortex: Attentional Selection in a Cocktail Party Environment ...  doi:10.1093/cercor/bht355
CHECK     Wikman | 2022 | PLOS Biology | ...
          -> Wikman [2024] PLOS Biology: Attention to audiovisual speech shapes neural processing through ...  doi:10.1371/journal.pbio.3002534
FOUND     Weissbart | 2020 | Journal of Cognitive Neuroscience | ...
FOUND     Crosse | 2016 | Frontiers in Human Neuroscience | ...
FOUND     Vanthornhout | 2019 | Frontiers in Neuroscience | ...
FOUND     Orf | 2023 | iScience | ...
MISMATCH  Herrmann | 2025 | eLife | ...
          -> Herrmann [2024] ?: Minimal background noise enhances neural speech tracking: Evidence of stochastic resonance  doi:10.7554/elife.100830.1
FOUND     Drennan | 2019 | eNeuro | ...
FOUND     Broderick | 2018 | Current Biology | ...

CHECK: 1, FOUND: 7, MISMATCH: 1
```

How to read it:

* **FOUND** means author, year and journal match a real record. The paper exists. You
  still have to open it to see whether it says what the report claims.
* **CHECK** caught the Wikman row: the author and journal exist, but the year is two
  years off and the title is about audiovisual speech. That is your cue to open it.
* **MISMATCH** on Herrmann is a false alarm worth understanding. *eLife* registers each
  reviewed-preprint version as its own DOI without a journal name, so the script can't
  match the journal. A tool's red flag is a reason to look, not a verdict.

Inside the script there are three things worth copying into your own tools. It retries
politely when Crossref answers *429 Too Many Requests*, using the same backoff idea as
the production service in Course C10. It waits two seconds between requests. And it
compares surnames after removing accents, so *Müller* matches *Muller*.

## A safe way to use deep research in a real project

1. **Use it to map, not to cite.** It is excellent for "which groups work on this, which
   methods, which datasets". It is not a source. Never cite the report; cite papers you
   opened.
2. **Make the question checkable.** Ask for a table with author, year, journal, N and a
   link. Vague questions get vague, uncheckable prose.
3. **Read and edit the plan.** Add your inclusion rules there (species, modality, years,
   peer-reviewed only). Gemini's plan separated forward and backward models; ChatGPT's
   didn't, and its answer mixed them.
4. **Run two tools and compare.** Disagreement between them tells you where to look.
5. **Check existence automatically, then claims by hand.** Run `check_refs.py`, then
   open every paper behind a number you will use and find the number in its text or
   figure.
6. **Keep a record.** Save the prompt, the plan, the report and your corrections. For a
   systematic review, deep research can help with scoping, but the search itself must
   still follow a documented, repeatable protocol (for example PRISMA). A deep research
   run is neither repeatable nor documented.
7. **Watch your data.** Don't tick Gmail or Drive as sources for a public-literature
   question, and never upload unpublished data or participant information to a
   consumer plan (Lesson A7.8).

## Common mistakes

* **Trusting the table because it has citations.** A citation proves a page exists,
  not that it supports the sentence.
* **Asking for "the latest research" without dates or criteria.** You get whatever was
  easiest to find.
* **Confusing web search with deep research.** In ChatGPT both are in the same **+**
  menu. Check for the blue *Deep research* label before you press Enter.
* **Letting the plan auto-start.** ChatGPT's countdown starts the run if you walk away.
  Read the plan first.
* **Spending your free runs on easy questions.** Free plans give a few runs and then a
  wait of several hours. Use plain search for simple facts.
* **Taking "not open data" at face value.** Data are often shared by the lab in a
  separate repository (Dryad, OSF, OpenNeuro) under a different title from the paper.

## Exercises

1. Run the same question in Gemini with one change to the plan: "exclude backward
   decoding and stimulus-reconstruction studies". Does the table change?
2. Ask any deep research tool for the sample size and channel count of OpenNeuro
   ds004408. Compare with the numbers you measured in Course C6.
3. Take a deep research report from your own field, put its references into a text
   file in the format above, and run `check_refs.py`. How many come back FOUND?
4. For one FOUND paper, find the exact sentence or figure that supports the report's
   claim. Write down whether it does.
5. Ask the same question twice in the same tool, in two new chats. Do you get the same
   studies? What does that mean for using deep research in a methods section?

## Read more

* Anthropic Engineering, *How we built our multi-agent research system*: the lead agent,
  sub-agents, citation step and token numbers used in this lesson.
* OpenAI, *Introducing deep research*, and the deep research system card: training and
  stated limitations.
* Google, *Gemini Deep Research agent* in the Gemini API documentation: background runs,
  tools and collaborative planning.
* Crosse et al. (2016), *The Multivariate Temporal Response Function (mTRF) Toolbox*,
  *Frontiers in Human Neuroscience*: the paper every tool found, and a good first read
  on TRFs.
* Crossref REST API documentation, for extending `check_refs.py`.

**Next:** [Lesson A2.2 · NotebookLM: research grounded in your own papers](02-notebooklm.md)
