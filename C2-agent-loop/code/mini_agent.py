"""mini_agent.py: a complete agent harness in about 200 lines of plain Python (Course C2).

No framework. Every piece a framework hides is here, in the order it runs:

    tool registry   ->  JSON Schemas built from your Python functions (type hints + docstring)
    model backend   ->  one function: (system, messages, tools) -> (text, tool_calls, usage)
    the loop        ->  call model, validate each tool call, ask approval if needed,
                        run it, send the result (or the error) back, repeat
    guard rails     ->  step limit, unknown-tool and bad-argument checks, output truncation
    trace           ->  every step written to a JSONL file you can read, diff and cite

Two backends are included: a local Qwen model (runs on your CPU, no key) and Claude
(Anthropic API, needs ANTHROPIC_API_KEY). Swapping them changes nothing else.
"""
from __future__ import annotations
import inspect, json, re, time, typing
from dataclasses import dataclass, field
from pathlib import Path

# ============================================================================ 1. tools
PY_TO_JSON = {str: "string", int: "integer", float: "number", bool: "boolean", list: "array", dict: "object"}


@dataclass
class Tool:
    name: str
    description: str
    fn: typing.Callable
    schema: dict
    needs_approval: bool = False


def tool(needs_approval: bool = False):
    """Decorator: turn a typed, documented Python function into a Tool.

    The first paragraph of the docstring becomes the tool description. Lines of the form
    'name: text' under 'Args:' become the parameter descriptions.
    """
    def wrap(fn):
        doc = inspect.getdoc(fn) or ""
        desc, _, args_part = doc.partition("Args:")
        arg_docs = dict(re.findall(r"^\s*(\w+):\s*(.+)$", args_part, re.M))
        hints = typing.get_type_hints(fn)
        props, required = {}, []
        for p in inspect.signature(fn).parameters.values():
            props[p.name] = {"type": PY_TO_JSON.get(hints.get(p.name, str), "string"),
                             "description": arg_docs.get(p.name, "")}
            if p.default is inspect.Parameter.empty:
                required.append(p.name)
            else:
                props[p.name]["description"] += f" (default: {p.default!r})"
        schema = {"type": "object", "properties": props, "required": required}
        return Tool(fn.__name__, desc.strip(), fn, schema, needs_approval)
    return wrap


def validate(t: Tool, args: dict) -> str | None:
    """Return an error message if the arguments don't fit the schema, else None."""
    if not isinstance(args, dict):
        return "arguments must be a JSON object"
    missing = [k for k in t.schema["required"] if k not in args]
    unknown = [k for k in args if k not in t.schema["properties"]]
    if missing:
        return f"missing required argument(s): {missing}"
    if unknown:
        return f"unknown argument(s): {unknown}; allowed: {list(t.schema['properties'])}"
    for k, v in args.items():
        want = t.schema["properties"][k]["type"]
        ok = {"string": isinstance(v, str), "integer": isinstance(v, int) and not isinstance(v, bool),
              "number": isinstance(v, (int, float)) and not isinstance(v, bool), "boolean": isinstance(v, bool),
              "array": isinstance(v, list), "object": isinstance(v, dict)}[want]
        if not ok:
            return f"argument {k!r} should be {want}, got {type(v).__name__}"
    return None


# ============================================================================ 2. model backends
@dataclass
class ModelReply:
    text: str
    tool_calls: list          # [{"id": str, "name": str, "arguments": dict | str}]
    usage: dict               # {"input_tokens": int, "output_tokens": int}
    stop_reason: str
    raw: typing.Any = None    # what to append to the history for this backend


class LocalQwen:
    """A Qwen2.5 Instruct model on your own computer, through Hugging Face transformers."""

    def __init__(self, name="Qwen/Qwen2.5-3B-Instruct", max_new_tokens=600):
        import torch
        from transformers import AutoTokenizer, AutoModelForCausalLM
        self.torch, self.max_new = torch, max_new_tokens
        self.tok = AutoTokenizer.from_pretrained(name)
        self.model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.bfloat16).eval()
        self.name = name

    def __call__(self, system, messages, tools):
        schemas = [{"type": "function", "function": {"name": t.name, "description": t.description,
                                                       "parameters": t.schema}} for t in tools]
        text = self.tok.apply_chat_template([{"role": "system", "content": system}] + messages,
                                            tools=schemas, tokenize=False, add_generation_prompt=True)
        ids = self.tok(text, return_tensors="pt").input_ids
        with self.torch.no_grad():
            out = self.model.generate(ids, max_new_tokens=self.max_new, do_sample=False,
                                      stop_strings=["<tool_response>", "<|im_start|>"], tokenizer=self.tok)
        new = out[0, ids.shape[1]:]
        reply = self.tok.decode(new, skip_special_tokens=True)
        if "</tool_call>" in reply:                       # never let the model write a tool's result itself
            reply = reply[:reply.rfind("</tool_call>") + len("</tool_call>")]
        calls = []
        for i, block in enumerate(re.findall(r"<tool_call>\s*(.*?)\s*</tool_call>", reply, re.S)):
            try:
                c = json.loads(block)
                calls.append({"id": f"call_{i}", "name": c.get("name"), "arguments": c.get("arguments", {})})
            except json.JSONDecodeError:
                calls.append({"id": f"call_{i}", "name": None, "arguments": block})   # broken JSON: report it
        text_part = re.sub(r"<tool_call>.*?</tool_call>", "", reply, flags=re.S).strip()
        stop = "tool_use" if calls else ("max_tokens" if len(new) >= self.max_new else "end_turn")
        return ModelReply(text_part, calls, {"input_tokens": ids.shape[1], "output_tokens": len(new)}, stop,
                          raw={"role": "assistant", "content": text_part,
                               "tool_calls": [{"type": "function", "function": {"name": c["name"], "arguments": c["arguments"]}}
                                              for c in calls if isinstance(c["arguments"], dict)]})

    def tool_result_messages(self, results):
        return [{"role": "tool", "name": r["name"], "content": r["content"]} for r in results]


class Claude:
    """Claude through the Anthropic Messages API (needs ANTHROPIC_API_KEY)."""

    def __init__(self, name="claude-opus-5-5", effort="medium"):
        import anthropic
        self.client, self.name, self.effort = anthropic.Anthropic(), name, effort

    def __call__(self, system, messages, tools):
        r = self.client.messages.create(
            model=self.name, max_tokens=16000, system=system, messages=messages,
            tools=[{"name": t.name, "description": t.description, "input_schema": t.schema} for t in tools],
            output_config={"effort": self.effort})
        calls = [{"id": b.id, "name": b.name, "arguments": b.input} for b in r.content if b.type == "tool_use"]
        text = "".join(b.text for b in r.content if b.type == "text")
        return ModelReply(text, calls, {"input_tokens": r.usage.input_tokens, "output_tokens": r.usage.output_tokens},
                          r.stop_reason, raw={"role": "assistant", "content": r.content})

    def tool_result_messages(self, results):        # all results go back in ONE user message
        return [{"role": "user", "content": [{"type": "tool_result", "tool_use_id": r["id"], "content": r["content"],
                                              "is_error": r["is_error"]} for r in results]}]


# ============================================================================ 3. the loop
@dataclass
class Agent:
    model: typing.Any
    tools: list
    system: str
    max_steps: int = 12
    max_result_chars: int = 4000
    approve: typing.Callable[[str, dict], bool] = lambda name, args: input(f"Run {name}({args})? [y/N] ").lower() == "y"
    trace_file: str | None = None
    warn_repeats: bool = False          # tell the model when it repeats a call it already made
    log: list = field(default_factory=list)

    def _trace(self, **event):
        event["t"] = round(time.time() - getattr(self, "_t0", time.time()), 1)   # seconds since the run started
        self.log.append(event)
        if self.trace_file:
            with open(self.trace_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(event, default=str) + "\n")

    def run(self, task: str, verbose=True) -> str:
        self._t0 = time.time()
        by_name = {t.name: t for t in self.tools}
        seen = set()                                                  # (tool, arguments) pairs already run
        messages = [{"role": "user", "content": task}]
        self._trace(event="task", task=task, model=getattr(self.model, "name", "?"))
        for step in range(1, self.max_steps + 1):
            t0 = time.time()
            reply = self.model(self.system, messages, self.tools)
            self._trace(event="model", step=step, text=reply.text, tool_calls=reply.tool_calls,
                        usage=reply.usage, stop_reason=reply.stop_reason, seconds=round(time.time() - t0, 1))
            if verbose:
                print(f"\n--- step {step}  ({reply.usage['input_tokens']} in, {reply.usage['output_tokens']} out, "
                      f"{time.time() - t0:.0f} s)")
                if reply.text:
                    print("model says:", reply.text[:600])
            messages.append(reply.raw)
            if not reply.tool_calls:                                  # no tool call: the model is done
                self._trace(event="final", step=step, answer=reply.text)
                return reply.text
            results = []
            for c in reply.tool_calls:
                t = by_name.get(c["name"])
                if isinstance(c["arguments"], str) and c["name"] is None:   # the call itself was not valid JSON
                    out, err = (f"Error: your tool call is not valid JSON, so nothing was run: {c['arguments'][:200]!r}. "
                                'Write it again as {"name": "<tool>", "arguments": {...}} with every key in double quotes.'), True
                elif t is None:
                    out, err = f"Error: unknown tool {c['name']!r}. Available tools: {list(by_name)}", True
                elif (problem := validate(t, c["arguments"])) is not None:
                    out, err = f"Error: {problem}. Fix the arguments and call {t.name} again.", True
                elif t.needs_approval and not self.approve(t.name, c["arguments"]):
                    out, err = "The user declined this action. Do not retry it; continue another way or explain.", True
                else:
                    try:
                        out, err = str(t.fn(**c["arguments"])), False
                    except Exception as e:                            # the error goes back to the model, as text
                        out, err = f"Error: {type(e).__name__}: {e}", True
                key = (c["name"], json.dumps(c["arguments"], sort_keys=True))
                if self.warn_repeats and key in seen:
                    out = ("Note: you already made this exact call earlier and got the result below. "
                           "Repeating it will not give new information.\n" + out)
                seen.add(key)
                if len(out) > self.max_result_chars:                  # protect the context window
                    out = out[:self.max_result_chars] + f"\n... [truncated, {len(out)} characters in total]"
                if verbose:
                    print(f"  tool {c['name']}({json.dumps(c['arguments'])[:300]})")
                    print("   ->", out[:500].replace("\n", "\n      "))
                self._trace(event="tool", step=step, name=c["name"], arguments=c["arguments"], result=out, is_error=err)
                results.append({"id": c["id"], "name": c["name"], "content": out, "is_error": err})
            messages += self.model.tool_result_messages(results)
        self._trace(event="stopped", reason="max_steps")
        return f"[stopped after {self.max_steps} steps without a final answer]"
