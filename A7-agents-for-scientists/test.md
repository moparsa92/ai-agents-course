# Course A7 · AI agents for scientists · Test

1. In A7.2, the agent that wrote its own code never produced a result, and the agent with tested tools got every number right. What kind of mistake did the second agent still make, and how would you change the tools to prevent it?
2. The EEG recording stores microvolts with a volt label. Why is this more dangerous than a recording that will not load at all?
3. Why must you write the ground truth before you read an agent's report?
4. In a systematic extraction, why run the same papers through two differently worded briefs, and what do you do with papers where they disagree?
5. A manuscript reports t(23) = 1.48, p = .015. What does a statistics checker do with this line, and what is the right verdict?
6. A reference has a real DOI that resolves. Why can it still be wrong, and how does `check_refs.py` catch that?
7. When translating a MATLAB script to Python, which differences are acceptable and which are not, and how do you decide?
8. A scheduled monitor's keyword filter passed four irrelevant datasets and missed the one relevant one. What two changes fixed it?
9. In an agent team that ranks hypotheses, why swap the order of each pair before the judge decides, and what can no agent check for you?
10. Name three rules from A7.8 that apply before you paste a draft manuscript or participant data into an AI tool.

---

## Answer key

1. Interpretation: it called frontal eye channels "central and parietal" electrode faults and called 2.5 dB of line noise significant, though the tool gave it the positions. Put the meaning into the tool output (front is +y; frontal plus 1–4 Hz excess suggests eye activity; a dB threshold) and require it to read the README.
2. A loading error stops you. A wrong unit gives plausible-looking numbers; code that "converts to µV" by multiplying by 10^6 produces millions of µV, or the agent silently relabels the value and never reports the problem.
3. Otherwise the agent's confident report becomes the reference you check against, and its mistakes become invisible.
4. Two briefs show which fields are robust to wording; agreement (kappa) measures it. Disagreements and items that fail code checks (for example a quoted N that is not in the abstract) go to a person: the adjudication queue.
5. It recomputes p from t and df: p ≈ .152, two-tailed. Reported as significant but not: a decision error.
6. The DOI can belong to a different paper (in A7.4 a speech-tracking citation pointed to a telerehabilitation paper). The checker compares the title, first author and year in Crossref with the citation.
7. Differences that do not change the conclusions you draw (small filter-edge differences within a stated tolerance) are acceptable; anything that changes indices, latencies or counts is not. Decide by measuring each difference against a test written before the translation, as `which_differences_matter.py` does.
8. Send every dataset with the right modality to the model to score from its README instead of a keyword list, and filter papers by title and abstract instead of sorting a broad search by date. Also log every score so the rejects can be audited.
9. Judges prefer whichever comes first or second more often than chance; swapping and counting both orders removes position bias. No agent can tell you whether a hypothesis has already been tested: check the literature yourself (the lesson uses an OpenAlex count as a first pass).
10. For example: reviewers must not upload manuscripts they review; identifiable participant data are special-category data under GDPR Article 9 and need a legal basis and an approved tool; disclose AI use in the Methods or as the journal requires; AI is never an author.
