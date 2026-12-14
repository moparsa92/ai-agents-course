# Lesson A2.2 · NotebookLM: research grounded in papers you choose

*The screens below come from a free personal Google account in Chrome on Windows. Google
has started calling the product **Gemini Notebook**; the old address,
notebooklm.google.com, still takes you there. My photo and the time stamps are hidden.*

## In plain words

In Lesson A2.1 the agents decided what to read. That was their strength, and it was also
where the errors came from. NotebookLM turns this around. **You** choose the sources: a
handful of PDFs, web pages or videos. The model answers only from those sources, and every
sentence carries a numbered citation that opens the exact passage it came from.

This setup is called **grounding**, or retrieval-augmented generation (Lesson C3). It
doesn't make the model smarter. It makes it checkable. For a scientist that is usually
the better trade: you already know which ten papers matter, and you want them compared
carefully, not a hundred more papers found carelessly.

I asked NotebookLM the same latency question as in Lesson A2.1, but gave it only three
papers. Then I opened every citation it gave.

**What you will learn:** how to build a notebook and what to do when a source fails to
load; how to ask grounded questions that keep the model honest; how to read and check
the inline citations; and what the Studio tools (mind maps, audio overviews, reports,
quizzes) are good for in research and teaching.

## The diagram

Use the C3 diagram of retrieval-augmented generation
([Lesson C3.2](../../C3-memory-and-retrieval/lessons/02-retrieval.md)) with one change: the document store
is the list of sources on the left of the screen, and you filled it by hand.

1. **Sources in.** Each source is turned into text. The text is split into passages,
   and each passage is indexed.
2. **Question in.** Your question is used to find the passages most likely to contain
   the answer.
3. **Answer out.** The model writes the answer with those passages in its context and
   tags each claim with the passage number it used.
4. **You click a number** and see the passage. This is the step that makes the tool
   trustworthy, so don't skip it.

The weak point is step 1. If a source is turned into the wrong text, everything after
it is grounded in the wrong text. You will see that happen in Step 2 below.

## Step 1 · The screen

![NotebookLM home](../images/a2_notebook_01_home.png)

1. **Add sources** opens the source picker (Step 2).
2. **Search the web for new sources.** NotebookLM can now look for sources itself.
   *Fast Research* runs a quick search and *Deep Research* runs a longer one, and both
   suggest pages to add. Use this for discovery, then judge each suggestion before you
   keep it.
3. **Studio**: tools that turn your sources into something else, such as an *Audio
   Overview* (a podcast-style conversation), *Video Overview*, *Slide Deck*, *Mind Map*,
   *Reports*, *Flashcards*, *Quiz* and *Infographic*.
4. **The question box.** The counter on the right shows how many sources the answer
   may use. Untick a source in the left panel to leave it out of the next answer.

## Step 2 · Adding sources, and a trap

![Add sources](../images/a2_notebook_02_add.png)

1. The same web search as before, inside the dialog.
2. Source types: **Upload files** (PDF, images, documents, audio), **Websites** (web
   pages and YouTube links), **Drive**, **Copied text**, and Google's own **Play Books**
   and **Textbooks**.
3. Or drag files onto the box.

![Website links](../images/a2_notebook_03_websites.png)

1. I pasted five links: three article pages and two DOI links (`https://doi.org/...`).
2. Read the small print. Only the *visible text* of a page is imported, and **paid
   articles are not supported**. For a paywalled paper, upload the PDF you have access
   to instead.
3. **Insert** imports them.

![Two sources called Just a moment](../images/a2_notebook_04_justamoment.png)

1. Two of the five came in with the title **"Just a moment..."**. Both were the DOI links.
2. The counter said 3 sources would be used, but nothing else warned me.

![The imported bot check page](../images/a2_notebook_05_bot_page.png)

1. Clicking one shows what was imported: the publisher's **bot-check page** ("Performing
   security verification... This website uses a security service to protect against
   malicious bots"). The DOI redirected to the publisher, the publisher answered
   NotebookLM's request with a bot check, and that bot check became my "paper".

This is the most important thing in this lesson. **A grounded tool is only as good as the
text it actually ingested.** If you had asked about the Orf et al. paper now, the answer
would have been "grounded" in a security notice. Always open each source once after
adding it and look at the first lines. Fix it by using the article's own page (the
PubMed Central or journal full-text page) or by uploading the PDF.

![Removing a source](../images/a2_notebook_06_remove.png)

1. The **⋮** menu next to a source has **Remove source** and **Rename source**. I removed
   both broken sources. Removing deletes them from the notebook for good, which is fine
   here because they contained nothing useful.

![Three good sources](../images/a2_notebook_07_three_sources.png)

1. Three real papers remain: O'Sullivan et al. (cocktail-party decoding), Vanthornhout
   et al. (task and attention), and Crosse et al. (the mTRF Toolbox).
2. NotebookLM writes a short summary of the whole notebook. It is a useful first check
   that the sources are what you think they are.

## Step 3 · Asking a grounded question

I asked the same question as in A2.1, made stricter:

> *Using only these sources, build a table with one row per study: first author and
> year, number of participants, EEG channels, stimulus, the peak latencies reported
> (ms), and whether each latency comes from a forward TRF or a backward decoder. For
> O'Sullivan, give the latencies for attended and unattended speech separately. If a
> source does not state something, write 'not stated'.*

Three parts of that prompt do real work. *Using only these sources* stops it from
filling gaps from memory. *Forward TRF or backward decoder* forces the distinction
ChatGPT missed. *Write 'not stated'* gives the model a safe answer when the paper is
silent, so it has no reason to guess.

![The grounded answer](../images/a2_notebook_08_answer.png)

1. **Thoughts** shows the model's reasoning summary. You can open it to see how it
   searched the sources.
2. The O'Sullivan row: **40 participants**, 128 channels, dichotic speech, attended
   reconstruction peak about **218 ms**, unattended a *negative* peak about **203 ms**,
   and correctly labelled **backward decoder**. All of these match the paper. ChatGPT's
   deep research got the participant count and the latency label wrong on the same
   paper (Lesson A2.1).
3. Every cell has small numbered chips. Each is a citation.
4. The answer used all **3 sources**.

![Opening a citation](../images/a2_notebook_09_citation.png)

1. Hovering over chip 6 shows the passage behind the latency numbers, with the section
   title. You can read the sentence with "a peak at ~218 ms" and "a negative peak at
   ~203 ms" yourself.
2. Clicking opens the source on the left with the passage highlighted, in context.
3. **View source** goes to the full source.

### What I checked, and one honest disagreement

| Cell | NotebookLM said | The paper says | Verdict |
|---|---|---|---|
| O'Sullivan N | 40 | 40 (34 at 128 channels, 6 at 160 remapped) | correct |
| O'Sullivan latencies | attended 218 ms, unattended negative peak 203 ms, backward decoder | the same | correct |
| Vanthornhout latencies | P1 50, N1 80, P2 160 ms, forward TRF; attention effect 141–188 ms | the same | correct |
| Vanthornhout N | 19 | 19 recruited, but 17 in the sentence analysis and 9 in the story analysis | **incomplete** |
| Crosse | 1 example subject, 32 of 128 channels, ~50, ~80 (78) and ~140 ms | the same | correct |

The Vanthornhout row shows a subtle problem that grounding doesn't solve. "Number of
participants" has three honest answers in that paper. Gemini's deep research (A2.1)
reported the 9, NotebookLM reported the 19, and neither mentioned the others. When a
number matters, ask for it precisely: *"how many participants were included in each
analysis?"*

## Step 4 · Studio: turning sources into study material

![Mind map options](../images/a2_notebook_10_mindmap_dialog.png)

Each Studio tool opens a small dialog first.

1. **What should the topic be?** Steer the output. I asked for forward vs. backward
   models, latencies and attention effects.
2. **AI Usage** shows how much of your plan's allowance this will use (dark blue: already
   used; light blue: this job's estimate).
3. **Generate now**, or **Generate later** to queue it.

![Mind map](../images/a2_notebook_12_mindmap_expanded.png)

1. Each branch expands. Under *Latencies and Neural Sources* it listed early responses
   below 75 ms that attention barely changes, the 170–250 ms window that matters for
   attentional selection, and decoding at about 200 ms.
2. **View prompt and 3 sources** shows exactly what it was built from.
3. Share, open in a new window, or full screen.

A mind map is a good way to see whether a set of papers covers a topic evenly. If one
branch has a single leaf, that is where your reading list is thin.

![Audio Overview options](../images/a2_notebook_13_audio_options.png)

1. Four formats: **Deep Dive** (two hosts talk through the sources), **Brief**,
   **Critique** (an expert-style review of the sources) and **Debate**. I chose
   *Critique*.
2. **Length**.
3. **What should the AI hosts focus on?** I asked them to say which latencies across the
   three papers are directly comparable and which are not.
4. **Generate now**.

![Audio Overview generating](../images/a2_notebook_14_audio_generating.png)

1. Audio takes a few minutes. You can keep working, and it appears in the Studio list
   when it is ready.

![Audio Overview player](../images/a2_notebook_15_audio_player.png)

1. The finished overview: a 13-minute *Critique* built from 3 sources. NotebookLM gave
   it a title on its own ("Forward TRFs and Backward EEG Decoders").
2. The player starts as soon as you click the item, so turn your volume down first in a
   shared office.
3. Speed (1.0x) and skip back or forward 10 seconds. The **⋮** menu above the bar has
   **Download**, **Share**, **Rename**, **Delete** and **View prompt and 3 sources**, so
   you can always see what the hosts were told to focus on.

Thirteen minutes from three papers is a lot of talk. If you want a quick orientation,
choose *Brief*; keep *Critique* for when you want the weaknesses argued out loud.

Audio overviews are excellent for a first pass through a reading list on a commute, or
for students who learn better by listening. Treat them like a lecture by someone who
read the papers quickly: good for orientation, never a source to cite.

## When to use which tool

| Your situation | Use |
|---|---|
| "I don't know the field yet" | deep research (A2.1), then move the best papers into a notebook |
| "I have 5–50 papers and need them compared" | NotebookLM |
| "I need a number for my paper" | NotebookLM to find the passage, then read the passage in the PDF |
| "I am preparing a lab meeting or a class" | NotebookLM Studio: mind map, slide deck, quiz |
| "I need a systematic review" | neither alone; a documented search protocol, with these as helpers (A7.3) |

## Common mistakes

* **Adding DOI links.** They often go through redirects and bot checks. Use the
  article's full-text page or upload the PDF.
* **Never opening a source after adding it.** A source titled "Just a moment..." or
  "Access denied" is not your paper.
* **Adding paywalled pages.** Only the visible text is imported. If you see only the
  abstract, the model knows only the abstract.
* **Asking vague questions.** "What do these papers say about latency?" invites a
  summary. Ask for a table, name the columns, and allow "not stated".
* **Citing the notebook.** Cite the papers. The notebook is your reading assistant.
* **Uploading unpublished or identifiable data** to a personal account. Check your
  institution's rules first (Lesson A7.8).

## Exercises

1. Build a notebook with three to five papers from your own area. Open each source and
   check that its first lines are the paper.
2. Ask for a table with *N per analysis*, not just *N*. Compare it with each paper's
   methods section.
3. Ask a question that the sources cannot answer ("What did these authors find in
   children?"). Does the notebook say the sources don't cover it, or does it guess?
4. Generate a **Critique** audio overview of your papers. Write down one point it makes
   that you agree with and one you would challenge.
5. Put the same three papers into ChatGPT or Claude as uploaded files and ask the same
   question. Compare the answer with NotebookLM's, cell by cell.

## Read more

* Google's NotebookLM help pages: source types and limits, and Audio Overview formats.
* Lesson C3 of this course: how retrieval and grounding work in code, so you can build
  your own notebook over your lab's papers.
* O'Sullivan et al. (2015), *Cerebral Cortex*; Vanthornhout et al. (2019), *Frontiers in
  Neuroscience*; Crosse et al. (2016), *Frontiers in Human Neuroscience*: the three
  sources used here.

**Next:** [Lesson A3.1 · Coding agents](../../A3-coding-agents/lessons/01-coding-agents.md)
