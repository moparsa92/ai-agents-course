"""Track D: a local, OpenAI-compatible chat server for a Hugging Face model, with tool calling.

Almost every agent framework can talk to "an OpenAI-compatible endpoint": a server that accepts
POST /v1/chat/completions in the format OpenAI defined. Ollama, vLLM, LM Studio, llama.cpp's server,
and most cloud providers offer one. This file is a small, readable version of that idea, so you can see
exactly what crosses the wire, and so every framework in Track D runs on your own computer with no key.

    python llm_server.py                                   Qwen3-4B-Instruct-2507 on http://127.0.0.1:8001/v1
    python llm_server.py --model Qwen/Qwen2.5-0.5B-Instruct --port 8001

Then, in any framework:  base_url="http://127.0.0.1:8001/v1", api_key="local", model="local"

What it does with each request:
  1. converts the OpenAI messages (system, user, assistant with tool_calls, tool results) and tool
     schemas into the model's own chat template, the same text the model was trained on (B5);
  2. generates greedily (temperature 0) so runs are repeatable;
  3. parses <tool_call>{...}</tool_call> blocks out of the text into OpenAI tool_calls;
  4. returns the OpenAI response shape, or the same thing as a server-sent-events stream if asked.
"""
import argparse, json, re, threading, time, uuid
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
import uvicorn

app = FastAPI(title="local OpenAI-compatible server")
STATE = {}
LOCK = threading.Lock()            # one generation at a time: the model is not thread-safe
LOG = []                           # the last requests, for the lessons (GET /debug/last)


def text_of(content):
    """OpenAI content can be a string or a list of parts; the template needs a string."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    return "".join(p.get("text", "") for p in content if isinstance(p, dict))


def to_template_messages(messages):
    out = []
    for m in messages:
        role = m["role"]
        if role == "developer":                          # newer OpenAI name for "system"
            role = "system"
        if role == "assistant" and m.get("tool_calls"):
            calls = []
            for c in m["tool_calls"]:
                args = c["function"].get("arguments") or "{}"
                try:
                    args = json.loads(args) if isinstance(args, str) else args
                except json.JSONDecodeError:
                    pass
                calls.append({"type": "function", "function": {"name": c["function"]["name"], "arguments": args}})
            out.append({"role": "assistant", "content": text_of(m.get("content")), "tool_calls": calls})
        elif role == "tool":
            out.append({"role": "tool", "content": text_of(m.get("content"))})
        else:
            out.append({"role": role, "content": text_of(m.get("content"))})
    return out


def generate(body):
    tok, model, torch = STATE["tok"], STATE["model"], STATE["torch"]
    tools = [t for t in body.get("tools") or [] if t.get("type") == "function"]
    if body.get("tool_choice") == "none":
        tools = []
    prompt = tok.apply_chat_template(to_template_messages(body["messages"]), tools=tools or None,
                                     tokenize=False, add_generation_prompt=True)
    ids = tok(prompt, return_tensors="pt").input_ids
    max_new = int(body.get("max_completion_tokens") or body.get("max_tokens") or STATE["max_new"])
    with LOCK, torch.no_grad():
        out = model.generate(ids, max_new_tokens=min(max_new, STATE["max_new"]), do_sample=False,
                             stop_strings=["<tool_response>", "<|im_start|>"], tokenizer=tok)
    new = out[0, ids.shape[1]:]
    reply = tok.decode(new, skip_special_tokens=True)
    if "</tool_call>" in reply:
        reply = reply[:reply.rfind("</tool_call>") + len("</tool_call>")]
    calls = []
    for block in re.findall(r"<tool_call>\s*(.*?)\s*</tool_call>", reply, re.S):
        try:
            c = json.loads(block)
            calls.append({"id": "call_" + uuid.uuid4().hex[:8], "type": "function",
                          "function": {"name": c.get("name"), "arguments": json.dumps(c.get("arguments", {}))}})
        except json.JSONDecodeError:
            pass                                          # broken call: left in the text for the framework to see
    text = re.sub(r"<tool_call>.*?</tool_call>", "", reply, flags=re.S).strip() if calls else reply.strip()
    finish = "tool_calls" if calls else ("length" if len(new) >= max_new else "stop")
    usage = {"prompt_tokens": ids.shape[1], "completion_tokens": len(new), "total_tokens": ids.shape[1] + len(new)}
    LOG.append({"prompt": prompt, "reply": reply})
    del LOG[:-5]
    return text, calls, finish, usage


@app.get("/v1/models")
def models():
    return {"object": "list", "data": [{"id": "local", "object": "model", "owned_by": "you", "root": STATE["name"]}]}


@app.get("/debug/last")
def last():
    """The exact prompt text the model saw for the last request, and its raw reply."""
    return LOG[-1] if LOG else {}


@app.post("/v1/chat/completions")
async def chat(request: Request):
    body = await request.json()
    t0 = time.time()
    text, calls, finish, usage = generate(body)
    rid, created = "chatcmpl-" + uuid.uuid4().hex[:12], int(time.time())
    message = {"role": "assistant", "content": text or None}
    if calls:
        message["tool_calls"] = calls
    print(f"[{time.time() - t0:5.1f} s] {usage['prompt_tokens']} in, {usage['completion_tokens']} out, "
          f"{'tools: ' + ', '.join(c['function']['name'] for c in calls) if calls else 'text'}", flush=True)
    if not body.get("stream"):
        return JSONResponse({"id": rid, "object": "chat.completion", "created": created, "model": body.get("model", "local"),
                             "choices": [{"index": 0, "message": message, "finish_reason": finish}], "usage": usage})

    def events():                                         # the whole reply as a short stream of chunks
        base = {"id": rid, "object": "chat.completion.chunk", "created": created, "model": body.get("model", "local")}
        delta = {"role": "assistant", "content": text or ""}
        if calls:
            delta["tool_calls"] = [{"index": i, **c} for i, c in enumerate(calls)]
        yield f"data: {json.dumps({**base, 'choices': [{'index': 0, 'delta': delta, 'finish_reason': None}]})}\n\n"
        yield f"data: {json.dumps({**base, 'choices': [{'index': 0, 'delta': {}, 'finish_reason': finish}], 'usage': usage})}\n\n"
        yield "data: [DONE]\n\n"
    return StreamingResponse(events(), media_type="text/event-stream")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen3-4B-Instruct-2507")
    ap.add_argument("--port", type=int, default=8001)
    ap.add_argument("--max-new-tokens", type=int, default=600)
    a = ap.parse_args()
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    STATE.update(torch=torch, name=a.model, max_new=a.max_new_tokens, tok=AutoTokenizer.from_pretrained(a.model),
                 model=AutoModelForCausalLM.from_pretrained(a.model, dtype=torch.bfloat16).eval())
    print(f"serving {a.model} at http://127.0.0.1:{a.port}/v1  (model name: local)")
    uvicorn.run(app, host="127.0.0.1", port=a.port, log_level="warning")
