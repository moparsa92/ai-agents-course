# Course B5 test · From LLM to agent

There are 10 questions. Aim for 7 out of 10.

| # | Lesson | Question |
|---|---|---|
| 1 | B5.1 | In one paragraph, explain how a model that can only write text can "use a tool". |
| 2 | B5.1 | What three things does a tool schema contain, and why is the description so important? |
| 3 | B5.1 | Why must the harness stop generation after `</tool_call>`? Give the example from the lesson. |
| 4 | B5.1 | The model's input grew from 484 to 858 tokens in four turns. Why, and what does this mean for long agent runs? |
| 5 | B5.1 | Name two checks a harness should run before executing a tool call, and what to do when a tool raises an error. |
| 6 | B5.1 | What is constrained decoding (strict mode), and what does it guarantee? |
| 7 | B5.2 | What is the difference between a workflow and an agent? Give one research example of each. |
| 8 | B5.2 | Describe ReAct, Reflexion and plan-and-execute in one sentence each. |
| 9 | B5.2 | When does a multi-agent system beat a single agent, and at what cost? Cite the evidence. |
| 10 | B5.2 | You must screen 3,000 abstracts against fixed inclusion criteria. Which architecture would you choose, and how would you check its accuracy? |

---

## Answer key

**1.** The model is trained to write a structured piece of text, such as a JSON object
inside `<tool_call>` tags, naming a tool and its arguments, and then stop. The harness,
an ordinary program, parses that text, runs the real function, and adds the result to
the conversation as a tool message. It then calls the model again. The model never
executes anything itself.

**2.** A name, a natural-language description and a JSON Schema for the parameters
(types, descriptions, required fields). The description is the model's only guide for
when and how to use the tool. In effect it is part of the prompt.

**3.** Otherwise the model keeps writing and can invent tool results. In the lesson, the
1.5 B model wrote a fake result, `{"num_channels": 384}`, after its own call. The real
answer is 128.

**4.** Every call resends the whole conversation, including all earlier tool calls and
results. In long runs input tokens (cost and latency) grow with each step, and
eventually the context window fills up. That calls for context management: summarising,
trimming and sub-agents (Lesson C3).

**5.** Check that the tool name is in the allowed set, and that the arguments match the
schema (types, required fields, allowed values or paths). Catch exceptions and return
the error message to the model as the tool result, so it can correct itself. Don't crash,
and don't hide the error.

**6.** The provider restricts sampling so that only tokens that keep the output valid
under the given JSON Schema (or grammar) can be chosen. The output is guaranteed to
parse and to match the schema. It is not guaranteed to be *correct*.

**7.** In a workflow, the developer's code fixes the sequence of LLM calls, for example
extract methods → validate → summarise for each paper. In an agent, the model decides
which actions to take and when to stop, for example "find and summarise all open speech
EEG datasets", where the number of searches and downloads isn't known in advance.

**8.** ReAct alternates thoughts, tool actions and observations in a loop. Reflexion
writes a short lesson after a failed attempt and uses it on the next try.
Plan-and-execute writes a full plan first, then carries out its steps, re-planning when
something fails.

**9.** When the work splits into independent parts that each need a lot of reading, and
parallel separate contexts help. Anthropic's research system scored 90% higher than a
single agent on its internal evaluation, using about 15× the tokens of a chat. It helps
less for tightly coupled work such as coding, where subagents lose shared context
(Cognition, 2025).

**10.** A workflow: parallelisation (sectioning across abstracts, possibly with voting),
using a fixed prompt that contains the criteria, plus structured output (include /
exclude / unsure, and the reason). No agent is needed, because the steps are known. To
check accuracy, have two people label a random sample of a few hundred abstracts, and
measure sensitivity (missed relevant studies matter most) and specificity against that
sample, with confidence intervals. Send every "unsure" abstract to a person.
