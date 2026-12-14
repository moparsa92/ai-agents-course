"""Track D11: the common task with DSPy's ReAct module.

DSPy treats prompts as something to be compiled, not hand-written. You declare a SIGNATURE (typed inputs
and outputs), pick a MODULE (Predict, ChainOfThought, ReAct, ...), and DSPy writes the actual prompt.
Later, an OPTIMIZER can rewrite instructions and choose examples to raise a metric on your training set
(C8: you need an eval first). Here: the signature and ReAct, then the exact prompt DSPy produced.

    python d11_dspy.py
"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "D0-framework-setup" / "code"))
import common

import dspy

# "openai/<name>" tells DSPy (through LiteLLM) to speak the OpenAI protocol to api_base
lm = dspy.LM(f"openai/{common.MODEL}", api_base=common.BASE_URL, api_key=common.API_KEY, temperature=0,
             max_tokens=600, cache=False,
             model_type="chat")          # "auto" picks the Responses API for openai/..., which most local servers lack
dspy.configure(lm=lm)


class StimulusQuestion(dspy.Signature):
    """Answer questions about the speech stimuli of an EEG dataset. Use the tools; never guess numbers."""
    question: str = dspy.InputField()
    stimuli: list[str] = dspy.OutputField(desc="all stimulus file names")
    words: int = dspy.OutputField(desc="number of words in audio01")
    words_per_minute: float = dspy.OutputField(desc="speech rate of audio01")


agent = dspy.ReAct(StimulusQuestion, tools=[common.list_stimuli, common.word_stats], max_iters=6)

if __name__ == "__main__":
    t0 = time.time()
    pred = agent(question=common.TASK)
    print("TRAJECTORY:")
    for k, v in (getattr(pred, "trajectory", None) or {}).items():   # older and newer DSPy versions differ here
        print(f"  {k}: {str(v)[:160]}")
    print("PREDICTION FIELDS:", list(pred.keys()))
    print("\nOUTPUT:", pred.stimuli, pred.words, pred.words_per_minute)
    ok = pred.words == 581 and abs(float(pred.words_per_minute) - 196.35) < 0.06
    print(f"correct: {ok}   lm calls: {len(lm.history)}   seconds: {time.time() - t0:.0f}")
    print("\nTHE PROMPT DSPY WROTE (last call):")
    dspy.inspect_history(n=1)
