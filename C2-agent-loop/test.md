# Test · Course C2 The agent loop, from scratch

Answer without looking first. The key is at the bottom.

1. A model "calls a tool". What physically happens inside the model, and what happens in your program?
2. Name the three parts of a tool definition, and say which one only the model reads.
3. `validate()` accepts `{"path": "../../.ssh/id_rsa"}` for `read_text`. Why is that not a bug in `validate()`, and where does the protection belong?
4. Why does `LocalQwen` cut the model's output after the last `</tool_call>` and stop at `<tool_response>`?
5. The loop ends when the model writes no tool call. Why is that not the same as "the task is done correctly"?
6. In run 1 the input tokens went from 576 at step 1 to 5,166 at step 10. Why does input grow every step, and roughly how does the total cost of a run grow with the number of steps?
7. The words tier of `audio01.TextGrid` has 654 intervals. Why is 581 the right word count, and why is 196.4 (not 254) the speech rate in words per minute?
8. Run 2 added "never count by eye, use run_python" to the prompt and scored 0 of 5. Give two things that run taught.
9. Which single change moved the score most for the 4B model, and what is the general rule behind it?
10. Run 6 fixed the duration and the arithmetic but got the word count wrong again. What should you conclude about judging a change from one run, and what do you do instead?

---

## Answer key

1. Inside the model nothing special happens: it predicts tokens that spell a structured request (for Qwen, JSON inside `<tool_call>` tags; for Claude, a `tool_use` block the server parses from its output). Your program reads that request, checks it, runs the real function, and sends the result back as text in the next message.
2. Name, description, input schema (JSON Schema). The description is read only by the model; the schema is read by the model and by your validator. (The result is the fourth thing that matters.)
3. `validate()` checks format: it is a string, as the schema says. Whether a path is *allowed* is a safety question. It belongs inside the tool (`inside()` resolves the path and refuses anything outside the dataset), in code, not in the prompt.
4. A small model often keeps writing after its call and invents the tool's result, then reasons from the invention. Only your code may write tool results.
5. "No tool call" is the model's own opinion that it has finished. Run 1 finished confidently with three wrong numbers. Correctness needs a check against data, tests or a known answer.
6. The provider keeps no state, so every call resends the system prompt, the tool list and the whole history, including old tool results (the 200-line TextGrid chunk stayed in every later step). Total input over a run grows roughly with the square of the number of steps.
7. 73 of the 654 intervals are pause markers written by the forced aligner (71 `sp`, 2 `sil`), so 581 are words. Speech rate uses the total audio duration, pauses included: 581 / 177.54 s × 60 = 196.4. Dividing by speaking time only (137.11 s) gives 254, which is articulation rate, a different measure.
8. Any two of: a prompt rule changes behaviour in unplanned ways (the model wrote code against files it had never looked at); the failure became honest ("not determined" instead of wrong numbers), which is a real gain for a research tool; warnings the model ignores don't help, so loop detection should be able to stop the run; the 3B model was below the capability the task needs.
9. Adding `table_summary` and `textgrid_summary` (2 → 3 right, and 13,082 → 2,309 input tokens). Rule: move anything that must be exact (counting, parsing, arithmetic, domain conventions such as pause labels) out of the model and into code, and return a summary that is hard to misread.
10. One run is a sample of one: a small change in the input changed a different answer, even with greedy decoding. Judge changes over many tasks and several runs each, with an automatic scorer against known answers (Course C8).
