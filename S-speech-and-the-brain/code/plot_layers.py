"""Plot mean r per wav2vec 2.0 layer against the envelope, its null and the reversed-audio control."""
import json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = json.load(open("layer_encoding_results.json"))
layers = [R[f"layer {i}"]["mean_r"] for i in range(13)]
fig, ax = plt.subplots(figsize=(9, 4.5), constrained_layout=True)
ax.bar(range(13), layers, color="#2563eb", label="wav2vec 2.0 layer (16 PCs)")
ax.axhline(R["envelope"]["mean_r"], color="#059669", lw=2, label="speech envelope")
ax.axhline(R["envelope_null"]["null_p95"], color="#059669", lw=1, ls="--", label="envelope, 95th percentile of shifted null")
ax.axhline(R["layer 6, reversed audio (control)"]["mean_r"], color="#dc2626", lw=1.5, ls=":", label="layer 6, reversed audio (control)")
ax.axhline(0, color="#334155", lw=0.8)
ax.set_xticks(range(13)); ax.set_xlabel("layer (0 = CNN output)"); ax.set_ylabel("mean r over 128 channels, held-out")
ax.set_title("One listener, 178 s of speech: no layer beats the envelope")
ax.legend(fontsize=8, loc="lower left")
fig.savefig("layer_encoding.png", dpi=150)
