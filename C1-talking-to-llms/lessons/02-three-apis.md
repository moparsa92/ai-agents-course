# Lesson C1.2 · Claude, GPT and Gemini from Python

## In plain words

In Lesson C1.1 the model ran on your laptop. Most agents in companies and labs call a
model in the cloud instead: Anthropic's Claude, OpenAI's GPT or Google's Gemini. Each
company sells access through an **API**, a web address your program sends JSON to,
with a secret **API key** that identifies you and is billed for every token.

This lesson shows the same question sent to all three through their official Python
libraries, explains every field, and covers what you need before you build on them:
keeping keys safe, reading errors, estimating cost, and the services that sit in front
of many models at once.

The three APIs differ in names, not in ideas. Once you know one, you can read the
others, and the diagram's table maps the names.

![One call, three APIs](../figures/one-call.png)

## How it works inside

### 1. An API call is a web request

Without any library, a call to Claude is one HTTPS POST:

```bash
curl https://api.anthropic.com/v1/messages \
  -H "Content-Type: application/json" \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2026-10-21" \
  -d '{
    "model": "claude-opus-5-5",
    "max_tokens": 16000,
    "messages": [{"role": "user", "content": "What is a TRF in speech EEG research?"}]
  }'
```

- The **URL** names the endpoint: `/v1/messages`.
- The **headers** carry your key and the **API version**, a date that fixes how the
  API behaves, so your code doesn't break when the company changes something.
- The **body** is the JSON you met in C1.1: model, limit, messages.

OpenAI and Google work the same way with different URLs, header names and field names.
The SDKs (software development kits) below build this request for you, retry when the
network fails, and turn the JSON reply into Python objects.

### 2. The same question, three SDKs

`code/c1_02_three_apis.py` asks each provider the TRF question from C1.1 with the same
system prompt. The core of each function:

**Claude (Anthropic)**

```python
import anthropic
client = anthropic.Anthropic()                    # reads ANTHROPIC_API_KEY
r = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    system=SYSTEM,
    messages=[{"role": "user", "content": QUESTION}],
    output_config={"effort": "low"},
)
text = "".join(b.text for b in r.content if b.type == "text")
print(r.stop_reason, r.usage.input_tokens, r.usage.output_tokens)
```

**GPT (OpenAI), Responses API**

```python
from openai import OpenAI
client = OpenAI()                                 # reads OPENAI_API_KEY
r = client.responses.create(model="gpt-5.5", instructions=SYSTEM, input=QUESTION)
print(r.output_text, r.usage.input_tokens, r.usage.output_tokens)
```

**Gemini (Google)**

```python
from google import genai
from google.genai import types
client = genai.Client()                           # reads GEMINI_API_KEY
r = client.models.generate_content(
    model="gemini-3.8-flash",
    contents=QUESTION,
    config=types.GenerateContentConfig(system_instruction=SYSTEM),
)
print(r.text, r.usage_metadata.prompt_token_count, r.usage_metadata.candidates_token_count)
```

What to notice:

- **The system prompt has a different name in each**: `system`, `instructions`,
  `system_instruction`. Same idea.
- **Claude's answer is a list of content blocks**, not one string. A reply can hold text,
  thinking and tool calls side by side (Course C2). Always loop over the blocks and check
  their `type`.
- **OpenAI has two APIs.** The newer **Responses API** (`client.responses.create`) is the
  one OpenAI recommends for new work, and it can keep conversation state on OpenAI's
  servers if you ask it to. The older **Chat Completions API**
  (`client.chat.completions.create`, with `messages=[...]` and
  `choices[0].message.content`) is still supported, and almost every other provider and
  local server copies its format. You will see it everywhere.
- **Reasoning settings differ.** The newest Claude models always think a little, and you
  set how much with `effort` (`low` to `max`). On Anthropic's current API version,
  `temperature`, `top_p` and `top_k` are not accepted at all. OpenAI and Google have
  their own reasoning-effort and thinking settings. When a parameter from an old tutorial
  returns an error, this is usually why.
- **Model names change several times a year.** They are constants at the top of the
  script. Check each provider's model list before you run it.

The Claude function in the script also sets `fallbacks="default"` with the beta flag
`server-side-fallback-2026-07-01`. If a safety classifier declines a request, which can
happen to legitimate science questions about, say, pathogens, the API re-runs it on a
fallback model inside the same call instead of returning nothing. Remove the two lines if
you would rather handle a refusal yourself; then check for `stop_reason == "refusal"`.

### 3. API keys: get one, keep it secret

1. Create a key in the provider's console: Anthropic Console, OpenAI Platform, or Google
   AI Studio. These are separate from your ChatGPT, Claude or Gemini chat subscriptions,
   which do not include API access. Each console also has a billing page, where you can
   set a monthly spending limit. Do that first.
2. Put the key in a file called `.env` next to your code:

   ```
   ANTHROPIC_API_KEY=...
   OPENAI_API_KEY=...
   GEMINI_API_KEY=...
   ```

3. Add `.env` to `.gitignore` **before** your first commit. The course repository already
   does. Keys pushed to GitHub are found by bots within minutes and used to run up bills.
4. The script loads `.env` with `python-dotenv`, and each SDK reads its own variable. The
   key never appears in the code.
5. If a key leaks, delete it in the console at once and make a new one.

For Claude there is also `ant auth login`, a browser sign-in for the Anthropic Console
that the SDK picks up without any key in a file.

In a company, keys usually come from a secrets manager (AWS Secrets Manager, Azure Key
Vault, Google Secret Manager; Track E), or the cloud identity of the machine replaces
keys entirely.

### 4. Reading errors

These are real error messages, produced by running the script with fake keys:

| Provider | What came back |
|---|---|
| Claude | `AuthenticationError: 401 invalid x-api-key ... type: authentication_error` |
| Gemini | `ClientError: 400 INVALID_ARGUMENT ... 'API key not valid. Please pass a valid API key.' ... 'reason': 'API_KEY_INVALID'` |

Note that Gemini answers a bad key with **400**, not 401. Don't rely on the number alone;
read the error type and message.

The errors you will meet, and what to do:

| HTTP code | Meaning | What to do |
|---|---|---|
| 400 | your request is malformed: a wrong parameter, a field the model doesn't accept, a prompt longer than the context window | read the message; fix the request. Retrying won't help. |
| 401 / 403 | bad key, or no permission for this model | check the key and the account |
| 404 | model name doesn't exist (often a typo, or a retired model) | check the model list |
| 429 | rate limit: too many requests or tokens per minute | wait and retry with growing pauses ("exponential backoff"). The SDKs retry twice by default. |
| 500 / 529 / 503 | the provider is overloaded or failing | retry later; for important runs, have a second model ready |

The SDKs raise a different Python exception class for each (`anthropic.RateLimitError`,
`anthropic.NotFoundError`, and so on). Catch the specific ones you can handle, not a bare
`except Exception`.

### 5. What it costs

You pay per token, with separate prices for input and output, per million tokens. At the
list price for Claude Opus 5.5 ($4 per million input tokens, $20 per million output
tokens; check the current price page, as prices change):

| Job | Tokens | Cost |
|---|---|---|
| The two-turn memory test from C1.1 (second turn) | 139 in, 60 out | 139 × $4/10⁶ + 60 × $20/10⁶ ≈ **$0.0018** |
| Screening 1,000 abstracts (about 600 tokens in, 150 out each) | 600,000 in, 150,000 out | $2.40 + $3.00 = **$5.40** |
| An agent run with 30 steps, history growing to 40,000 tokens | about 600,000 in (history resent each step), 20,000 out | $2.40 + $0.40 ≈ **$2.80** |

Three things change the bill a lot:

- **Thinking tokens are output tokens.** A reasoning model that thinks for 3,000 tokens
  before a 100-token answer bills 3,100 output tokens. Lower effort, smaller bill.
- **Resent history dominates agent costs** (the third row). **Prompt caching** cuts this:
  the provider stores the unchanged beginning of your request, and you pay a small
  fraction for those tokens the next time. Course C10 shows how.
- **Batch APIs** run large non-urgent jobs, like the 1,000 abstracts, at about half price,
  with results within hours.

Smaller models in each family (Claude Haiku, GPT mini models, Gemini Flash) cost a
fraction of the largest ones, and are often good enough for extraction and
classification. Measure on your own task before deciding (Course C8).

### 6. One interface for many models

You don't have to call each company directly:

| Option | What it is | When it fits |
|---|---|---|
| **Amazon Bedrock** | AWS's service: Claude, Llama, Mistral, Amazon Nova and others through your AWS account | your university or company already uses AWS (Track E1) |
| **Google Vertex AI** | Google Cloud's service: Gemini, Claude and open models | Google Cloud users (Track E3) |
| **Microsoft Foundry** | Azure's service: OpenAI models, Claude and many others | Azure users (Track E2) |
| **OpenRouter** | a hosted service with one key and one bill for hundreds of models | trying many models quickly |
| **LiteLLM** | an open-source Python library and proxy that gives every provider the same `completion()` call | switching providers by changing one string; a shared gateway with budgets for a team |
| **Ollama, llama.cpp, vLLM** | run open models yourself; they expose an OpenAI-style HTTP API | private data, no per-token bill (C1.1) |

Each provider's SDK also has a client for the clouds (for example `AnthropicBedrockMantle`,
`AnthropicVertex` and `AnthropicFoundry` in the `anthropic` package), so the code changes
in one line. The cloud versions sometimes get new features a little later.

## Hands-on

```bash
pip install anthropic openai google-genai python-dotenv
cd C1-talking-to-llms/code
python c1_02_three_apis.py
```

Providers without a key are skipped, so you can start with one. The output shows, for
each provider, the stop reason, the token counts, the time and the answer. Compare the
three answers with the TRF definition in Lesson C1.1. Which one mentions regression and
time lags?

## Common mistakes

- **Using a chat subscription and expecting API access.** They are billed separately.
- **Committing `.env`.** Add it to `.gitignore` before the first commit.
- **No spending limit.** A loop with a bug can make thousands of calls overnight.
- **Copying a parameter from an old tutorial.** `temperature` on a model that refuses it,
  or a retired model name, gives a 400 or a 404. Read the current docs.
- **Reading `content[0].text` blindly.** On Claude the first block may be thinking or a
  tool call. Filter by type.
- **Retrying a 400.** It will fail the same way. Only retry 429 and 5xx.

## Exercises

1. Run the script with one key. Write down the input and output tokens, then compute the
   cost from the provider's price page.
2. Change the question to one with a single right answer ("At 512 Hz, how many samples
   are in 2.5 seconds?") and compare the providers' answers and token counts.
3. Rewrite `ask_gpt` with the Chat Completions API. Which fields change?
4. Ask the same question at `effort` `low` and `high` (Claude) and compare output tokens
   and time.
5. Install LiteLLM and send the TRF question to two providers through one `completion()`
   call each. What did you have to change between them?

## Read more

1. Anthropic, [Messages API](https://platform.claude.com/docs/en/api/messages) and
   [Python SDK](https://github.com/anthropics/anthropic-sdk-python).
2. OpenAI, [Python SDK](https://github.com/openai/openai-python) (Responses and Chat
   Completions).
3. Google, [Google Gen AI Python SDK](https://github.com/googleapis/python-genai).
4. LiteLLM, [docs.litellm.ai](https://docs.litellm.ai).
5. OpenRouter, [openrouter.ai/docs](https://openrouter.ai/docs).

Next: Course C2 · The agent loop from scratch.
