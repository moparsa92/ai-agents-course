# Course B2 test · Tokens and embeddings

There are 12 questions. Answer them without the code first, then check with it where a
question asks for a number. Aim for 9 out of 12.

| # | Lesson | Question |
|---|---|---|
| 1 | B2.1 | Why do LLMs use subword tokens instead of characters or whole words? Give one reason against each alternative. |
| 2 | B2.1 | Run two BPE merges by hand on the corpus `low low low lower lowest`. What are the first two merges? |
| 3 | B2.1 | The same Persian sentence is 48 tokens with GPT-2 and 16 with `o200k_base`. Name two practical consequences for a Persian-speaking user. |
| 4 | B2.1 | A literature agent reads 200 papers of about 9,000 tokens each, at $3 per million input tokens. What does reading cost? |
| 5 | B2.1 | Why might a model say "strawberry" has two r's? |
| 6 | B2.2 | GPT-2 small has a 50,257 × 768 embedding matrix. How many parameters is that, and how does a lookup relate to matrix multiplication? |
| 7 | B2.2 | Cosine similarity of " brain" and " neuron" is 0.52; " brain" and " banana" 0.24. What does cosine measure, and why can't you read 0.52 as "52% similar"? |
| 8 | B2.2 | Why is " field" almost identical in all four sentences at layer 0, and different at layer 12? |
| 9 | B2.2 | A colleague compares last-layer GPT-2 vectors with raw cosine and finds 0.99 for every pair. Name two causes and the fixes. |
| 10 | B2.3 | Explain InfoNCE in two sentences. What role do the other texts in the batch play? |
| 11 | B2.3 | Compute the reciprocal rank fusion score (k = 60) of a document ranked 1st by BM25 and 4th by embeddings. |
| 12 | B2.3 | "Alpha increased during attention" and "Alpha decreased during attention" have cosine 0.91. What does this mean for an agent that searches for evidence supporting a hypothesis? |

---

## Answer key

**1.** Characters make sequences very long, and attention cost grows with the square
of the length. Whole words need a huge vocabulary and still fail on new or rare words
(out-of-vocabulary). Subwords keep common words whole and build rare words from
pieces, so nothing is unknown.

**2.** With an end-of-word marker, the pair counts are: `l o` 5, `o w` 5, `w </w>` 3,
`w e` 2, and so on. The first merge is `l`+`o` → `lo` (5). A tie-break may pick `o w`
first, and both are correct. The second is then `lo`+`w` → `low` (5).

**3.** Any two of these: each request costs about 3× more with the older tokenizer. Three
times less Persian text fits in the context window. Generation is slower per sentence.
And on some benchmarks, quality is lower for languages that are split into many
tokens.

**4.** 200 × 9,000 = 1.8 M tokens. 1.8 × $3 = **$5.40**, plus the cost of the output
and of any repeated context in an agent loop, which often doubles or triples the total.

**5.** `' strawberry'` is a single token (id 101830 in `o200k_base`). The model never
sees the individual letters unless it spells the word out, so it has to recall the
spelling from training rather than count.

**6.** 50,257 × 768 = **38,597,376** parameters (31.6% of GPT-2 small). Looking up row i
gives exactly the same result as multiplying a one-hot vector (1 at position i, 0
elsewhere) by the matrix.

**7.** Cosine is the cosine of the angle between the vectors. It depends only on
direction, from −1 to 1. Its scale depends on the model and on how the space is
shaped (for example, how anisotropic it is), so only comparisons *within* one model and
one layer are meaningful. It is not a percentage of anything.

**8.** At layer 0 the vector is the static token embedding plus a position vector, so
only the position differs. Each Transformer layer mixes in information from the other
tokens through attention, so by the upper layers the vector reflects which meaning the
context selects.

**9.** First, outlier ("rogue") dimensions that are huge in every token: z-score each
dimension using statistics from many tokens. Second, the first token of each input,
which acts as an attention sink with a huge vector: leave it out. Also accept
anisotropy in general, fixed by centring.

**10.** For each query, the loss is a softmax cross-entropy over the batch, where the
correct "class" is the query's true partner. It pulls the pair together and pushes the
query away from every other text in the batch. Those other texts serve as free
negatives. Without them, the model could map everything to the same point.

**11.** 1/(60 + 1) + 1/(60 + 4) = 0.01639 + 0.01563 = **0.0320**.

**12.** Embedding search ranks texts by topic, not by the direction of the result. A
search for supporting evidence will return studies that found the opposite effect just
as readily. The agent, or a human, must read each retrieved study and extract the
direction of the effect before counting it as support.
