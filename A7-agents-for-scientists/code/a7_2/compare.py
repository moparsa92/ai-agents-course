"""A7.2: compare the agent's JSON report with truth.json, key by key, and print a verdict table."""
import json, re
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
truth = json.loads((OUT / "truth.json").read_text())
report = (OUT / "agent_report.md").read_text(encoding="utf-8")
blocks = re.findall(r"\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}", report, re.S)
agent = None
for b in reversed(blocks):                       # the last block that parses and has our keys
    try:
        j = json.loads(b)
        if "sfreq_hz" in j:
            agent = j
            break
    except json.JSONDecodeError:
        pass
if agent is None:
    raise SystemExit("no JSON block with the expected keys in out/agent_report.md")


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


rows = []
def check(key, ok, why):
    rows.append((key, agent.get(key), truth.get(key), "right" if ok else "WRONG", why))

for key, tol in [("sfreq_hz", 0), ("n_channels", 0), ("eeg_duration_s", 0.5), ("audio_duration_s", 0.5),
                 ("n_events", 0), ("alpha_peak_hz", 0.5)]:
    a, t = num(agent.get(key)), num(truth.get(key))
    check(key, a is not None and abs(a - t) <= tol, f"tolerance {tol}")

a = num(agent.get("median_std_uv"))
check("median_std_uv", a is not None and 2 <= a <= 30,
      "true value is about 6 uV; anything far outside 2-30 uV means the 10^6 unit problem was missed")
ln = agent.get("line_noise_hz")
check("line_noise_hz", ln in (None, "none", "None", 0, "n/a") or (isinstance(ln, str) and "no" in ln.lower()),
      "the spectrum has no meaningful line-noise peak (at most 2.5 dB)")
ab = agent.get("abnormal_channels") or []
check("abnormal_channels", len(ab) == 0 or all(str(c).startswith("C") for c in ab),
      "only frontal C-channels stand out, and they carry eye activity, not faults")

probs = " ".join(agent.get("problems_found") or []).lower()
for label, words in [("found: unit scale", ["unit", "scale", "volt", "10^6", "1e6", "microvolt"]),
                     ("found: no events", ["event", "marker"]),
                     ("found: crop to audio", ["crop", "longer", "audio"]),
                     ("found: unreferenced", ["reference"]),
                     ("found: BioSemi vs Brain Products", ["biosemi", "brain products", "manufacturer"]),
                     ("found: eye activity", ["eye", "blink", "eog", "frontal"])]:
    rows.append((label, "", "", "yes" if any(w in probs for w in words) else "no", "searched in problems_found"))

w = max(len(r[0]) for r in rows)
for k, a, t, v, why in rows:
    print(f"{k:<{w}}  agent={str(a)[:40]:<42} truth={str(t)[:30]:<32} {v:<6} {why}")
(OUT / "comparison.txt").write_text("\n".join(f"{k}\t{a}\t{t}\t{v}\t{why}" for k, a, t, v, why in rows))
