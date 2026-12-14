# Course B4 test · How an LLM is trained

There are 10 questions. Aim for 7 out of 10.

| # | Lesson | Question |
|---|---|---|
| 1 | B4.1 | Estimate the training compute of a 7 B model trained on 2 T tokens. How many tokens per parameter is that? |
| 2 | B4.1 | What does each term of L(N, D) = E + A/N^α + B/D^β represent? |
| 3 | B4.1 | Why are small models such as Llama 3 8B trained far beyond the Chinchilla-optimal number of tokens? |
| 4 | B4.1 | Name four steps of a pretraining data pipeline and why deduplication matters. |
| 5 | B4.2 | A base model answers your question and then writes a new question of its own. Why? |
| 6 | B4.2 | What is a chat template, and what goes wrong if you write one by hand incorrectly? |
| 7 | B4.2 | Explain SFT, RLHF and DPO in one sentence each. |
| 8 | B4.2 | Both instruct models in the lesson defined "speech envelope" wrongly but fluently. What does this show about post-training? |
| 9 | B4.3 | Describe the RL recipe of DeepSeek-R1 in four steps. What makes its reward "verifiable"? |
| 10 | B4.3 | Can you treat a reasoning model's chain of thought as a faithful record of its reasoning? Cite the evidence. |

---

## Answer key

**1.** C = 6 × 7 × 10⁹ × 2 × 10¹² = **8.4 × 10²²** operations. 2 T / 7 B ≈ **286** tokens
per parameter, well past the Chinchilla rule of thumb of 20.

**2.** E is the irreducible loss, the entropy of the text itself. A/N^α is the extra loss
from having a finite model. B/D^β is the extra loss from having finite data. More
parameters and more data shrink their terms, but the loss can never fall below E.

**3.** Compute-optimal minimises the *training* cost for a given loss. A model is then
run millions or billions of times, and a smaller model is cheaper and faster for every
call. Spending extra training compute on more tokens buys a small model that is almost
as good as a larger one.

**4.** Any four of these: collect, extract text, filter by language and quality,
deduplicate, decontaminate, mix sources, tokenize. Deduplication matters because
repeated text gets memorised, wastes compute and skews the model towards whatever is
repeated. It also reduces leakage of benchmark items.

**5.** A base model only predicts likely continuations. In documents with questions and
answers, an answer is usually followed by another question. It has not been trained to
end its turn.

**6.** It is the exact text format, with special tokens, that marks system, user,
assistant and tool turns, as used during post-training. A wrong template (a missing end
token, a wrong newline or role name) gives input unlike the training data. Quality drops
quietly, and the model may fail to stop or may call tools incorrectly.

**7.** SFT: train on example conversations to learn the assistant format. RLHF: train a
reward model on human preferences, then optimise the LLM with RL to score highly,
without drifting too far from the SFT model. DPO: optimise directly on preference pairs
with a classification-like loss, with no reward model and no RL loop.

**8.** Post-training shapes behaviour: format, length, stopping and tone. It does not add
domain knowledge, which comes from pretraining and scale. A confident, well-formatted
answer is no evidence that it is correct. Test small models on your own domain.

**9.** (1) Start from a strong base model. (2) Give it problems with checkable answers,
such as maths or code with tests. (3) Sample several reasoned answers per problem and
reward the correct ones, plus correct format. (4) Update with GRPO, which raises the
probability of answers that beat their group's average. The reward is verifiable
because a program, not a human or a learned model, decides whether the answer is right.

**10.** No. Turpin et al. (2023) and Chen et al. (2025) showed that models follow hints or
biases in the prompt without mentioning them in their stated reasoning. Use the
chain of thought to find errors, and verify the result independently.
