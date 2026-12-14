"""Figure for the Track D comparison: prompt tokens the model read to solve the same task, per framework.
Numbers are from the local server's log (llm_server.py prints tokens per request)."""
import sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
out = sys.argv[1]
rows = [("C2 loop, no framework*", None), ("LangGraph", 1128), ("CrewAI (2 agents)", 1083), ("MS Agent Framework", 1212),
        ("OpenAI Agents SDK", 1269), ("Google ADK", 1242), ("LlamaIndex", 1269), ("AWS Strands", 1131),
        ("PydanticAI (typed output)", 2389), ("DSPy ReAct", 3731), ("smolagents", 4278)]
rows = [r for r in rows if r[1]]
names, vals = zip(*rows)
fig, ax = plt.subplots(figsize=(9, 4.6), constrained_layout=True)
cols = ["#2563eb" if v < 1500 else "#d97706" for v in vals]
ax.barh(names, vals, color=cols)
for i, v in enumerate(vals):
    ax.text(v + 40, i, f"{v:,}", va="center", fontsize=9)
ax.invert_yaxis(); ax.set_xlabel("input tokens summed over all model calls")
ax.set_title("Same task, same model, same two tools: what each framework sends to the model")
ax.set_xlim(0, 4900)
fig.savefig(f"{out}/framework-tokens.png", dpi=150)
