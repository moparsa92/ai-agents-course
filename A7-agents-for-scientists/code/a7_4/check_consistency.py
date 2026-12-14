"""A7.4 part 3: is the sample size the same everywhere? A model finds the statements, code checks them.

The model's job is the part code is bad at: finding every sentence that states or implies how many
participants were analysed, in any wording. Code then does the part the model is bad at: checking
that each quote is really in the text, and working out the N implied by every degree of freedom
(paired t: N = df + 1; correlation: N = df + 2; one-way repeated-measures F(k-1, d2): N = d2/(k-1) + 1).

    python check_consistency.py manuscript.md        # needs the local model server from Course D0
"""
import json, re, sys
import httpx

URL = "http://127.0.0.1:8001/v1/chat/completions"
BRIEF = """You check manuscripts for internal consistency. List every sentence that states how many
participants were recorded, excluded, or analysed. Return only JSON: a list of objects with keys
"quote" (the exact words from the text, copied character for character), "number" (an integer),
and "meaning" (one of "recorded", "excluded", "analysed")."""


def model_statements(text):
    body = {"model": "local", "max_tokens": 600,
            "messages": [{"role": "system", "content": BRIEF}, {"role": "user", "content": text}]}
    out = httpx.post(URL, json=body, timeout=900).json()["choices"][0]["message"]["content"]
    m = re.search(r"\[.*\]", out, re.S)
    return json.loads(m.group(0)) if m else [], out


def implied_n(text):
    flat = re.sub(r"\s+", " ", text)
    rows = []
    for m in re.finditer(r"\bt\((\d+)\)", flat):
        rows.append((m.group(0), int(m.group(1)) + 1, "paired t: df + 1"))
    for m in re.finditer(r"\br\((\d+)\)", flat):
        rows.append((m.group(0), int(m.group(1)) + 2, "correlation: df + 2"))
    for m in re.finditer(r"\bF\((\d+), (\d+)\)", flat):
        d1, d2 = int(m.group(1)), int(m.group(2))
        rows.append((m.group(0), d2 / d1 + 1, f"repeated-measures F: {d2}/{d1} + 1"))
    return rows


if __name__ == "__main__":
    text = open(sys.argv[1] if len(sys.argv) > 1 else "manuscript.md", encoding="utf-8").read()
    body = text.split("## References")[0]
    flat = re.sub(r"\s+", " ", body)
    statements, raw = model_statements(body)
    print("Statements the model found:")
    for s in statements:
        found = re.sub(r"\s+", " ", str(s.get("quote", ""))) in flat
        print(f"  {s.get('number')!s:>4} {s.get('meaning', ''):<9} {'quote found' if found else 'QUOTE NOT IN TEXT'}: {s.get('quote')}")
    print("\nN implied by the degrees of freedom (code):")
    for test, n, rule in implied_n(body):
        print(f"  {test:<12} N = {n:g}   ({rule})")
    analysed = {int(s["number"]) for s in statements if s.get("meaning") == "analysed" and str(s.get("number", "")).isdigit()}
    implied = {n for _, n, _ in implied_n(body)}
    print(f"\nanalysed N stated: {sorted(analysed)}; N implied by the statistics: {sorted(implied)}")
    if len(analysed | implied) > 1:
        print("INCONSISTENT: the sample size differs between places. A person must find out which is right.")
