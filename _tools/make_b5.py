import sys
sys.path.insert(0, sys.path[0])
from figlib import *
out = sys.argv[1]
W, H = 1600, 1060
s = S(W, H)
s.t(60, 66, "The agent loop at the level of text: what really goes in and out of the model", 32, 800, "#0f172a")
s.t(60, 100, "Real run of Qwen2.5-3B-Instruct on a BIDS EEG question. The model only writes text. Your program parses it, runs the tool and writes the result back.", 17, 400, "#475569")
# left column: model; right column: program
s.rect(60, 130, 700, 890, BLUE_L, BLUE, 2, 16)
s.t(90, 168, "The model (writes text)", 22, 800, BLUE)
s.rect(840, 130, 700, 890, TEAL_L, TEAL, 2, 16)
s.t(870, 168, "Your program, the harness (runs code)", 22, 800, TEAL)
def bub(x, y, w, h, lines, fill, stroke, mono=False):
    s.rect(x, y, w, h, fill, stroke, 1.5, 10)
    for i, l in enumerate(lines):
        s.o.append(f'<text xml:space="preserve" x="{x+16}" y="{y+28+i*22}" font-family="{"Consolas, monospace" if mono else FONT}" font-size="{14 if mono else 16}" fill="#0f172a">{__import__("html").escape(l)}</text>')
bub(870, 190, 640, 106, ["1  Build the prompt with the chat template:", "   system prompt + 3 tool schemas (JSON Schema)", "   + the user's question   → 484 tokens"], "#fff", "#cbd5e1")
s.arrow("M870 260 H770 V300 H740")
bub(90, 290, 640, 74, ['<tool_call> {"name": "read_eeg_sidecar",', '  "arguments": {"path": "data/sub-001_…_eeg.json"}} </tool_call>'], "#fff", BLUE, True)
s.t(90, 384, "turn 1: asks for the recording's metadata, then stops at </tool_call>", 15, 600, BLUE)
s.arrow("M740 330 H860")
bub(870, 312, 640, 96, ["2  Parse the JSON, check the tool name is allowed,", "   run read_eeg_sidecar(), append the result as a", "   tool message: SamplingFrequency 512, Duration 196.0 s"], "#fff", "#cbd5e1")
s.arrow("M870 380 H770 V440 H740")
bub(90, 420, 640, 52, ['<tool_call> {"name": "count_channels", …} </tool_call>'], "#fff", BLUE, True)
s.t(90, 492, "turn 2: 689 tokens in", 15, 600, BLUE)
s.arrow("M740 446 H860")
bub(870, 428, 640, 52, ["3  Run count_channels() → {\"EEG\": 128}"], "#fff", "#cbd5e1")
s.arrow("M870 470 H770 V560 H740")
bub(90, 520, 640, 150, ["Thinks aloud: 195.998 / 2 = 97.999 epochs,", "97.999 − 5 = 92.999 …  (wrong: whole epochs only)", "\"Let's calculate this now.\"",
    '<tool_call> {"name": "epoch_calculator", "arguments":', '  {"duration_s": 195.998, "sfreq": 512,', '   "epoch_s": 2, "rejected": 5}} </tool_call>'], "#fff", BLUE, True)
s.t(90, 690, "turn 3: its own arithmetic is off, but it calls the tool", 15, 600, BLUE)
s.arrow("M740 640 H860")
bub(870, 600, 640, 74, ["4  Run epoch_calculator() →", "   97 epochs, 92 kept, 1,024 samples each, 94,208 per channel"], "#fff", "#cbd5e1")
s.arrow("M870 660 H770 V760 H740")
bub(90, 730, 640, 96, ["\"There are 128 EEG channels … 92 epochs remain.", "Each remaining epoch contains 1024 samples.", "Therefore, each channel retains 94,208 samples.\""], "#fff", GRN)
s.t(90, 846, "turn 4: no tool call, so this is the final answer ✓", 15, 700, GRN)
s.arrow("M740 780 H860")
bub(870, 740, 640, 74, ["5  No <tool_call> in the output → stop the loop,", "   show the answer to the user"], "#fff", "#cbd5e1")
# bottom note
s.rect(90, 880, 1420, 120, "#fff7ed", "#ea580c", 1.5, 12)
s.t(114, 914, "The smaller Qwen2.5-1.5B-Instruct, same question, same tools:", 17, 800, "#9a3412")
s.t(114, 942, "• without a stop at </tool_call>, it wrote a fake tool result of its own: {\"num_channels\": 384}", 16, 500, "#334155")
s.t(114, 968, "• in the loop, it read the channels, then skipped the other tools and invented \"30 minutes\" and \"256 Hz\": answer 230,400 ✗", 16, 500, "#334155")
s.save(out + "/agent-loop-raw")
