# Course C1 test · Talking to a language model in code

There are 10 questions. Aim for 7 out of 10.

| # | Lesson | Question |
|---|---|---|
| 1 | C1.1 | What are the three message roles, and who writes each? |
| 2 | C1.1 | What does the chat template do? What text did Qwen actually receive for a system and a user message? |
| 3 | C1.1 | In the memory test, why did the second call fail without the history, and what did resending it cost in tokens? |
| 4 | C1.1 | Describe what happened to the paper titles at temperature 0, 0.7 and 1.5. When would you use each? |
| 5 | C1.1 | With `max_tokens=25` the answer stopped mid-word. How does your program detect this, and why is it worse for an agent? |
| 6 | C1.2 | Name the field that holds the system prompt in the Anthropic, OpenAI Responses and Gemini SDKs. |
| 7 | C1.2 | Why must you loop over the blocks in a Claude response instead of reading `content[0].text`? |
| 8 | C1.2 | Which HTTP errors should you retry, and which not? Give the reason for each. |
| 9 | C1.2 | Estimate the cost of screening 2,000 abstracts at 600 input and 150 output tokens each, at $4 and $20 per million tokens. Name two ways to make it cheaper. |
| 10 | C1.2 | Give four safe-handling rules for API keys. |

---

## Answer key

**1.** `system`: the developer, for standing rules. `user`: the person or the program, for
requests. `assistant`: the model's replies (resent by your program in later calls). Tool
results are a fourth kind of content, added in C2.

**2.** It turns the list of messages into one text with special marker tokens, ending with
an open assistant turn for the model to continue. For Qwen:
`<|im_start|>system ... <|im_end|> <|im_start|>user ... <|im_end|> <|im_start|>assistant`.

**3.** A model keeps nothing between calls; each call sees only what is in its request.
Without the history it had no participant code to report. With the history the input grew
from 56 to 139 tokens: every call pays again for the whole conversation.

**4.** At 0, all five titles were identical (greedy). At 0.7, five different, sensible
titles. At 1.5, five different titles, and one fell apart into fragments of other
languages. Use 0 (or low effort) for extraction, labels and tool calls; moderate values
for brainstorming; avoid very high values.

**5.** Check `stop_reason`: it is `max_tokens` instead of `end_turn`. No error is raised, so
unchecked code uses half an answer. For an agent, a tool call cut in half is invalid JSON
and the step fails.

**6.** Anthropic: `system`. OpenAI Responses: `instructions`. Gemini:
`config=types.GenerateContentConfig(system_instruction=...)`.

**7.** A Claude response is a list of content blocks of different types (text, thinking,
tool use). The first block may not be text. Filter by `block.type == "text"`.

**8.** Retry 429 (rate limit) and 5xx/529 (provider overloaded or failing), with growing
pauses, because they are temporary. Don't retry 400 (malformed request), 401/403 (key or
permission) or 404 (model name): they fail the same way until you fix the request.

**9.** 1,200,000 input tokens × $4/10⁶ = $4.80; 300,000 output tokens × $20/10⁶ = $6.00;
total about $10.80. Cheaper: the Batch API (about half price), a smaller model if it is
accurate enough on a test set, prompt caching for the shared instructions, lower effort.

**10.** Keep keys in a `.env` file or a secrets manager, never in code. Add `.env` to
`.gitignore` before the first commit. Set a spending limit in the console. Delete and
replace a key at once if it leaks. (Also: one key per project, so you can revoke one
without breaking the rest.)
