# Test · Course C3 Memory and retrieval

Answer without looking first. The key is at the bottom.

1. A chat assistant "remembers" what you said ten messages ago. Where is that memory, physically?
2. Name three costs that grow with the length of the context.
3. In C3.1 the sliding window saved 54% of the tokens of run 1. What did it throw away that mattered?
4. Why does editing old messages at every step make prompt caching useless?
5. Explain BM25 in two sentences. What can it find that a small embedding model often misses, and what can it not find?
6. Why does reciprocal rank fusion use ranks instead of adding the two scores?
7. On title lookup keyword search won (55% vs 45% at rank 1); on researcher questions hybrid won (62%). Explain both results.
8. Query rewriting with a 4B model lowered the score from 62% to 49%. Give the mechanism, with one example from the lesson.
9. The research agent reported two datasets that were not in the labels. What did we do, and why is that the right procedure?
10. Session 2 recalled 0 of 6 ids in run A and 6 of 6 in run B. What was the one difference, and what is the general rule?

---

## Answer key

1. In the prompt. The application stores the conversation and sends all of it again with every call; the model itself keeps nothing between calls.
2. Money (input tokens are billed on every call), time (the model must read every input token before writing), and attention quality (relevant facts get lost in long contexts, especially in the middle).
3. Old tool results that held answers. At step 10 the window no longer contained the `SamplingFrequency: 512.0` line read at step 4, the one fact run 1 got right.
4. A cache reuses the computation for an identical prefix. Changing an early message changes the prefix, so everything after the change must be recomputed and billed in full.
5. BM25 scores a chunk by the query words it contains, giving more weight to rare words and less to repeated ones, and correcting for chunk length. It finds exact names, codes and rare terms (dataset ids, "Prosodylab", "cEEGrid"); it cannot match different words with the same meaning ("imagine speaking" vs "covert speech").
6. The two scores are on unrelated scales (BM25 values vs cosine similarities), so adding them lets one method dominate arbitrarily. Ranks are comparable, and 1/(60 + rank) rewards documents that either method ranks high.
7. Titles share rare, exact words with their README, which is what BM25 does best, while a 384-number embedding blurs those details. Researcher questions use plain words that often differ from the README's terms, so meaning (dense) helps, and fusing it with exact matching (BM25) beats either alone.
8. The model added terms the person never asked for, and four rewrites outvoted the original question in the fusion. Example: for two competing talkers it wrote "auditory oddball task" and "HRTF stimuli and MEG", which pulled in wrong datasets; that question fell from 5/5 to 2/5. For imagined speech it added fMRI and resting state and still never used "inner speech".
9. We read the READMEs of ds004196 and ds007591 (and ds008809, which its searches surfaced). All were relevant, so the labels were wrong. We corrected the labels, said so, and rescored every method. A system's apparent errors must be checked before they are counted; otherwise you penalise the system for the evaluator's mistakes.
10. In run A the model was asked to call `remember` and didn't; in run B the harness saved the task and answer in code. Rule: decide in code what must always be remembered and write it in code; let the model add optional notes.
