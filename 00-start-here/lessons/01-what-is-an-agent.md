# Lesson 0.1 · What an AI agent is

## In plain words

A language model on its own can only do one thing: read some text and write the text
that should come next. It cannot open a file, search the web or run code. It cannot
check whether what it wrote is true.

An **AI agent** is a language model that is given **tools** and allowed to run in a
**loop**. At each turn it looks at everything so far and decides on one next step,
which is either "use this tool with these inputs" or "I am done, here is the answer".
Your program carries out the tool call and gives the result back to the model. Then the
model decides again. This repeats until the goal is reached or a limit stops it.

That is the whole idea. Everything else in this series, from memory to multi-agent
systems, is a way to make this loop work better, more safely or more cheaply.

The idea of an "agent" is older than language models. In the classic AI textbook,
Russell and Norvig define an agent as anything that *perceives its environment* and
*acts on it* [1]. An LLM agent fits that definition. It perceives through the text it
is given (your request and the tool results), and it acts through tool calls.

## The diagram

![The agent loop](../figures/agent-loop.png)

Here is each box in the diagram, in order:

1. **You** give a goal in normal language. A good goal says what "done" looks like,
   for example "five papers, each with a two-line summary".
2. **The context window** is everything the model can see on this turn. It holds the
   *system prompt* (the rules and the role, written by whoever built the agent), your
   goal, a description of each tool, and every earlier step and result. The model has
   **no other memory**. If something is not in the context window, the model does not
   know it.
3. **The language model** reads the whole context and writes one next step. It does
   not "run" anything. It only writes text, in a structured form that says which tool
   to call and with which inputs.
4. **The decision.** If the model wrote a tool call, the loop continues. If it wrote a
   final answer, the loop stops.
5. **The tool runs.** This is ordinary code written by a person: a web search, a file
   reader, a Python interpreter, a database query. **The tool is run by your program,
   not by the model.** This point matters a lot for safety (Course C9), because your
   program decides what the agent is actually allowed to do.
6. **The observation** is the tool's result, turned into text. It can be useful data
   or an error message. Both go back into the context.
7. **Back to step 2.** The context is now longer by one tool call and one result, and
   the model decides again.

The sentence under the diagram is also important. A real agent always has a **stop
rule**, such as a maximum number of steps, a maximum cost, or a point where a human
must approve the next action. Without one, a confused model can loop for a long time
and spend a lot of money.

## How it works inside: one real example, message by message

Let's follow one small agent. It can use one tool, `read_eeg_header`, which reads the
header of an EEG file and returns the sampling rate, the number of channels and the
length of the recording.

The messages below are in the format of Anthropic's Messages API, shortened a little.
OpenAI and Google use the same idea with different field names. Course C2 shows all
three side by side.

**Step 1. The program sends the first request.** It contains the tool description,
the system prompt and your question.

```json
{
  "model": "claude-sonnet-5-5",
  "max_tokens": 1024,
  "system": "You help researchers check EEG files. Use the tools; never guess numbers.",
  "tools": [{
    "name": "read_eeg_header",
    "description": "Read the header of an EEG file. Returns sampling rate (Hz), number of channels and duration (s).",
    "input_schema": {
      "type": "object",
      "properties": { "path": { "type": "string", "description": "Path to the .set or .edf file" } },
      "required": ["path"]
    }
  }],
  "messages": [
    { "role": "user", "content": "Does sub-01_eeg.set need resampling to 250 Hz?" }
  ]
}
```

Notice that the model is never shown the tool's code. It only sees the **name**, the
**description** and the **input schema** (a JSON Schema that says which inputs are
allowed). The model chooses tools only from these descriptions, so a vague description
gives a confused agent. Course C2 is about writing them well.

**Step 2. The model answers with a tool call, not with text for you.**

```json
{
  "role": "assistant",
  "stop_reason": "tool_use",
  "content": [
    { "type": "text", "text": "I'll read the file header first." },
    { "type": "tool_use", "id": "toolu_01A", "name": "read_eeg_header",
      "input": { "path": "sub-01_eeg.set" } }
  ]
}
```

`stop_reason: "tool_use"` tells your program that the model stopped because it wants a
tool. The `id` connects this request to its result in the next message.

**Step 3. Your program runs the real function** (for example with MNE-Python) and
sends the result back. It is added to the conversation as a new message.

```json
{ "role": "user", "content": [
  { "type": "tool_result", "tool_use_id": "toolu_01A",
    "content": "{\"sfreq\": 1000.0, \"n_channels\": 64, \"duration_s\": 1812.4}" }
]}
```

**Step 4. The program calls the model again with the whole conversation,** meaning
steps 1, 2 and 3 together. The model is **stateless**. It does not remember step 2 on
its own, so the program sends everything every time. This is why long agent runs get
slower and more expensive: every turn re-sends a longer history.

**Step 5. The model now has what it needs and writes a final answer.**

```json
{
  "role": "assistant",
  "stop_reason": "end_turn",
  "content": [{ "type": "text", "text": "Yes. The file is sampled at 1000 Hz, so resampling to 250 Hz would make it 4 times smaller..." }]
}
```

`stop_reason: "end_turn"` means "I'm done", so the loop stops.

This was a loop with two model calls and one tool call. A research agent might make 50
tool calls in one run, but every one of them follows exactly this pattern.

## Chat, workflow or agent?

![Chat, workflow, agent](../figures/chat-workflow-agent.png)

Not every problem needs an agent. Anthropic's engineering guide makes a useful
distinction [2]. A **workflow** is when your code fixes the steps and calls the model
at each one. An **agent** is when the model itself decides the steps and which tools
to use.

| | Chat | Workflow | Agent |
|---|---|---|---|
| Who decides the next step | you | your code | the model |
| Number of model calls | one | fixed | unknown in advance |
| Cost and time | low and predictable | predictable | can vary a lot |
| Easy to test? | yes | yes | harder (Course C8) |
| Use it when | one answer is enough | the steps are always the same | the steps depend on what is found along the way |

A good rule is to use the simplest one that works. Many problems that look like agent
problems are really workflows, and a workflow is cheaper, faster and easier to test.

## Common mistakes

- **Thinking the model runs the tools.** It only asks for them. If a tool deletes
  files, the model didn't do it; the code you gave it did.
- **Thinking the model remembers.** It sees only the current context window. A fact
  from yesterday's session is gone unless your program puts it back (Course C3).
- **Vague tool descriptions.** The model picks tools by reading their descriptions.
  "Gets data" is useless. "Returns the sampling rate in Hz of an EEG file" works.
- **No stop rule.** Always set a maximum number of steps.
- **Using an agent when a workflow would do.** If you can write the steps down in
  advance, write them as code.

## Exercises

1. Draw the agent loop from memory, with all seven parts.
2. In the example above, how many times was the model called, and how many messages
   did the last call contain?
3. Name a task from your own work that fits a chat, one that fits a workflow, and one
   that really needs an agent. Explain why for each.

## Read more

1. S. Russell and P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed.,
   Chapter 2, "Intelligent Agents". Pearson, 2020.
2. Anthropic, ["Building effective agents"](https://www.anthropic.com/engineering/building-effective-agents), 2024.
3. S. Yao et al., ["ReAct: Synergizing reasoning and acting in language models"](https://arxiv.org/abs/2210.03629), ICLR 2023. This is the paper that made the "think, act, observe" loop popular.
4. Anthropic, [Tool use documentation](https://docs.claude.com/en/docs/agents-and-tools/tool-use/overview).
