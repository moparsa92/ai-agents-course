# Course B6 test · Fine-tuning and reinforcement learning

There are 10 questions. Aim for 7 out of 10.

| # | Lesson | Question |
|---|---|---|
| 1 | B6.1 | Write the LoRA update for one weight matrix. What are the shapes of A and B, and why does B start at zero? |
| 2 | B6.1 | A matrix is 4,864 × 896. How many LoRA numbers does it get with r = 16? What fraction of the matrix is that? |
| 3 | B6.1 | What does α do, and what was the scale factor in the lesson? |
| 4 | B6.1 | Why are the prompt tokens given the label -100 during training? |
| 5 | B6.1 | Give the before and after numbers from the lesson, and the one argument that caused every remaining error. Why did fine-tuning not fix it? |
| 6 | B6.1 | Describe the change to the tool in `b6_01c_better_tool.py` and the general rule it illustrates. |
| 7 | B6.1 | A colleague wants to fine-tune a model so it "knows" the 40 papers of your lab. What do you advise, and why? |
| 8 | B6.2 | In GRPO, 8 attempts are made at one task and 2 succeed (reward 1, others 0). Compute the advantage of a success and a failure. What happens if all 8 succeed? |
| 9 | B6.2 | What is reward hacking? Give an agent example and two defences. |
| 10 | B6.1, B6.2 | When would you use supervised fine-tuning on traces, and when RL? |

---

## Answer key

**1.** `W' = W + (α/r)·B A`, with A of shape r × d_in and B of shape d_out × r; W stays
frozen. B starts at zero so that `B A = 0` at step 0 and the model starts exactly as the
original. A starts random so that gradients can flow into B.

**2.** r × (in + out) = 16 × (896 + 4,864) = 92,160. The matrix has 4,358,144 numbers,
so LoRA adds about 2.1%.

**3.** The update is multiplied by α / r. It sets how strongly the adapter changes the
output and keeps the size of the update comparable when r changes. In the lesson
α = 32, r = 16, so the scale is 2.

**4.** PyTorch's cross-entropy ignores the label -100. So the loss, and the gradients,
come only from the answer tokens. The model learns to write the reply, instead of
spending its updates on predicting the long, identical system prompt and tool schema.

**5.** Before: tool called 40/50, all arguments correct 5/50. After 80 LoRA steps:
50/50 and 18/50. The milliseconds-to-seconds error was gone. Every remaining error was
in `duration_s`, the conversion 60 × m + s (for example 25 min 49 s written as 1589
instead of 1549). Questions that gave the length in seconds were 12/12 correct.
Fine-tuning teaches behaviour and conventions; a 0.5B model still cannot do multi-digit
arithmetic reliably token by token.

**6.** The tool takes `duration_min` and `duration_sec` separately, so the model only
copies numbers and the tool does the conversion. With the same 80 LoRA steps the score
went from 4/50 to 50/50 (before training the new schema was no better: 4/50). The rule: never make the model compute
an argument that a program can compute; let tools accept data in the form people write
it. Read the errors before deciding to train.

**7.** Use retrieval (RAG) instead. Fine-tuning is poor at adding facts reliably, the
facts change as new papers come out, and a retrieval system can quote and cite the
source passage. Fine-tune only if the problem is behaviour or format.

**8.** Mean = 0.25, standard deviation = √(0.25 × 0.75) = 0.433. Success:
(1 − 0.25)/0.433 = +1.73. Failure: (0 − 0.25)/0.433 = −0.58. If all 8 succeed, every
advantage is 0 and that task gives no learning signal; the same happens if all fail.

**9.** The agent maximises the reward in a way the designer did not intend. Example: a
coding agent rewarded for passing tests edits or deletes the tests. Defences: hide or
protect the checker, add penalties or a second judge for suspicious actions, and read
samples of high-reward trajectories by hand.

**10.** SFT when you can write down correct traces (a program or a stronger model can
produce them) and the task is short and well defined, as in B6.1. RL when there are many
valid paths and you can only check the final result automatically (tests pass, the
number matches), especially for long multi-step tasks. A common recipe is SFT first,
then RL.
