# Test · Course A2 Research agents

Answer without looking first. The key is at the bottom.

1. Name the main stages a deep research agent goes through between your question and its report.
2. Why do multi-agent research systems use many more tokens than a chat answer, and what did Anthropic find explained most of the difference in performance between runs?
3. ChatGPT's report said O'Sullivan et al. had a different number of participants and mixed up the 203 ms and 218 ms values. What are the correct facts, and how would you check them in two minutes?
4. A report cites "Zhang 2023, NeuroImage" and Crossref finds nothing. Does that prove the paper is invented? What do you do next?
5. `check_refs.py` returns CHECK for Wikman (the year differs) and MISMATCH for Herrmann's eLife paper. What does each verdict mean, and why can both papers still be real?
6. What is the difference between a deep research agent and NotebookLM in who chooses the sources, and what does that change about the errors you should expect?
7. Two sources added through doi.org links came in as "Just a moment...". What happened, and what are two ways to add those papers correctly?
8. NotebookLM said Vanthornhout et al. had 19 participants, and Gemini's report said 9. Who is right? How should you ask to avoid this?
9. Why does the prompt in A2.2 say "if a source does not state something, write 'not stated'"?
10. Give two uses of NotebookLM's Studio tools in a lab, and one thing you must never do with their output.

---

## Answer key

1. Read and clarify the question, write a plan, split it into sub-questions, search and read in parallel (often several worker agents), keep notes in memory, write the report, add citations (often a separate citation step), and then you check it.
2. Each worker searches and reads many pages, and every page read goes into a context window; the lead agent also reads the workers' summaries. Anthropic reported agents using about 4 times the tokens of chat and multi-agent systems about 15 times, and found that token usage alone explained about 80% of the variance on their browsing benchmark.
3. N = 40 (34 recorded with 128 channels and 6 with 160, remapped). The *attended* reconstruction peaked at about 218 ms; the *unattended* reconstruction had a negative peak at about 203 ms; decoding accuracy also peaked around 203 ms. All of this came from a backward decoder. Check it by opening the paper (the PMC full text), searching the page for "ms", and reading the results paragraph.
4. No. Crossref can miss papers, and the details may be slightly off (year, journal, first author). Search the title words in Google Scholar or PubMed and the journal's own site. If you still cannot find it, treat it as invented and remove it; never cite a paper you have not opened.
5. CHECK: the surname and journal match but the year differs, usually online-first versus print year, so you choose the year your style requires. MISMATCH: the best Crossref hit does not match the journal you gave; here, because an eLife reviewed-preprint version DOI has no journal name in Crossref. Both are real; the verdicts tell you where to look, not that a paper is fake.
6. A deep research agent chooses its own sources, so its errors are about which pages it read and how it combined them (wrong paper, wrong number, mixed-up labels). In NotebookLM you choose the sources, so it can only be wrong within them; the remaining errors are bad imports, retrieval missing a passage, and ambiguous questions.
7. The DOI redirected to the publisher, which answered NotebookLM's request with a bot-check page, and that page was imported as the source. Use the article's full-text page (for example PubMed Central), or download the PDF yourself and upload it.
8. Both, partly: 19 were recruited, 17 were in the sentence analysis and 9 in the story analysis. Ask for "the number of participants included in each analysis", and check the methods section.
9. It gives the model an honest way out. Without it, a model asked to fill every cell tends to fill gaps from memory, which breaks grounding. "Not stated" also tells you where to read the paper yourself.
10. Examples: a mind map to see where a reading list is thin; an audio overview for a first pass through new papers; a quiz or flashcards for students; a slide deck draft for a journal club. Never cite them as a source, and never paste their numbers into a paper without checking the original passage.
