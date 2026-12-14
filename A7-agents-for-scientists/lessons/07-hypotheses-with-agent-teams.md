# A7.7 · Generating and criticising hypotheses with a team of agents

## In plain words

Research systems such as Google's AI co-scientist and FutureHouse's Robin (A7.1) use a team of
agents to propose hypotheses, criticise them and rank them in a tournament. The idea is sound:
generating many ideas is cheap, and the hard part is choosing. This lesson builds the smallest
version of that team, runs it on a real puzzle from the speech-tracking literature, and checks each
step. The most useful thing it shows is how to tell when a ranking is meaningless.

![The hypothesis team](../figures/hypothesis-team.png)

## The question

Several EEG and MEG studies report that older adults with normal hearing show **stronger** cortical
tracking of the speech envelope than younger adults, even though they understand speech in noise
less well (for example Presacco, Simon and Anderson, Journal of Neurophysiology 2016; Decruy,
Vanthornhout and Francart, Journal of Neurophysiology 2019). Why?

## The team

[`hypotheses.py`](../code/a7_7/hypotheses.py): one model (Qwen3-4B), four roles, about 20 calls.

| Role | Brief | Output |
|---|---|---|
| Generator | propose exactly 4 distinct, testable hypotheses, each with a mechanism and an EEG test | `hypotheses.json` |
| Critic | for each: the strongest weakness, an alternative explanation, testability 1–5 | `critiques.json` |
| Judge | for each pair: which is more specific, more testable with EEG, less easily explained away; answer A or B | `matches.json` |
| Ranking | Elo over the pairs; **only pairs where the judge picks the same winner with the order swapped count** | `ranking.md` |
| Literature check | the model writes a 3–6 word query; code asks OpenAlex how many papers match and lists the most cited | `ranking.md` |

The order swap is the one design decision that matters. LLM judges are known to prefer the first
(or sometimes the second) option; asking twice with A and B exchanged is the cheapest way to find
out whether a verdict is about content or position.

## The run

All of it took 485 s on CPU ([`hypotheses.log`](../code/a7_7/hypotheses.log)).

The four hypotheses, in short:

| Id | Hypothesis | Critic's testability |
|---|---|---|
| H1 | enhanced neural gain in auditory cortex amplifies the envelope | 4 |
| H2 | increased cortical inhibition enhances the envelope at the expense of spectral detail | 3 |
| H3 | greater phase-locking to envelope modulations | 4 |
| H4 | more top-down attentional modulation from higher-order areas | 4 |

The tournament ([`matches.json`](../code/a7_7/out/matches.json)):

| Pair | Winner, original order | Winner, order swapped | Same? |
|---|---|---|---|
| H1 vs H2 | H1 | H2 | no |
| H1 vs H3 | H1 | H3 | no |
| H1 vs H4 | H1 | H4 | no |
| H2 vs H3 | H2 | H3 | no |
| H2 vs H4 | H2 | H4 | no |
| H3 vs H4 | H4 | H4 | yes |

The judge answered "A" in 11 of 12 verdicts, each time with a fluent reason ("A is more specific and
testable with EEG because..."). Only one pair survived the swap, so the Elo ratings run from 984 to
1016 and the ranking says almost nothing. Without the swap, the same run would have produced a
confident ranking with H1 winning all three of its matches. That is the result to remember: **a
tournament without an order check can be pure position bias, and the reasons the judge writes will
not tell you.**

## What a specialist sees in the hypotheses

The critic found reasonable generic weaknesses (each hypothesis ignores attention, or gain, as an
alternative). It did not find the errors a person in the field sees at once:

- **H3 puts theta at "10–15 Hz".** Theta is roughly 4–8 Hz; 10–15 Hz is alpha to low beta. A small
  factual slip, but it makes the proposed test wrong.
- **H2's test is to "apply TMS to GABAergic interneuron-rich regions".** TMS cannot target a cell
  type, and stimulating auditory cortex with TMS is hard because of its depth in the lateral
  sulcus.
- **H2 runs against the main account.** The leading explanation in the ageing literature is a
  *loss* of inhibition in the central auditory system with age (reviewed by Caspary and colleagues,
  2008), which increases central gain. The generator proposed the opposite without saying so.
- **H1 proposes measuring "primary auditory cortex, A1" with EEG.** Scalp EEG cannot isolate A1;
  MEG source modelling gets closer (Brodbeck and colleagues reported that the over-representation in
  older adults arises early in higher-order auditory cortex, 2018).

## The literature check

| Id | Query the model wrote | Papers | Most cited match |
|---|---|---|---|
| H1 | eeg speech envelope aging auditory cortex | 8 | a study of cortical responses to sound envelopes across age |
| H2 | EEG older adults cortical inhibition envelope processing | 1 | a study of neural tracking of music in older adults |
| H3 | eeg auditory cortex aging phase locking | 20 | a study of fragile X syndrome (irrelevant) |
| H4 | eeg older adults attention envelope tracking | 2 | a study of audiovisual speech tracking in infants (irrelevant) |

The counts are too small and depend too much on the wording to say anything. A query with one word
changed can return ten times as many papers. "Has this been tested already?" is the question no
agent in this team can answer reliably; it is the job of a literature search you design and read
(A2, A7.3).

## What to take from this

- **Use agent teams to widen the list, not to choose from it.** Four hypotheses in two minutes is a
  useful brainstorm. The ranking was not.
- **Always run the judge in both orders and report how many verdicts survived.** If few survive, the
  judge is not judging. Larger models are less biased, not unbiased; check every time.
- **Give the critic domain facts** (frequency bands, what EEG can localise, the main published
  accounts), or use a person as the critic.
- **The novelty check is yours.** Read the literature for the top candidates before anyone runs an
  experiment.

## Hands-on

```bash
cd A7-agents-for-scientists/code/a7_7
python ../../../D0-framework-setup/code/llm_server.py --port 8001 --max-new-tokens 2000   # another terminal
python hypotheses.py
```

Change `QUESTION` to a puzzle from your own field. Then count how many judge verdicts survive the swap.

## Exercises

1. Run the judge with a stronger model through `LLM_BASE_URL`. How many of the six pairs now survive
   the swap?
2. Ask the judge for a score from 1 to 10 for each hypothesis separately instead of a pairwise choice.
   Is the ranking more stable across two runs?
3. Add the four specialist corrections above to the critic's brief as facts. Does the critic now find
   them in a new run?
4. Write the literature query for H1 yourself, run it on OpenAlex, and read the five most cited
   results. Has H1 been tested?

## Read more

- Gottweis and colleagues. Towards an AI co-scientist. arXiv 2025.
- Zheng and colleagues. Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. NeurIPS 2023 (position bias).
- Presacco, Simon, Anderson. Evidence of degraded representation of speech in noise, in the aging
  midbrain and cortex. Journal of Neurophysiology 2016.
- Decruy, Vanthornhout, Francart. Evidence for enhanced neural tracking of the speech envelope
  underlying age-related speech-in-noise difficulties. Journal of Neurophysiology 2019.
- Caspary, Ling, Turner, Hughes. Inhibitory neurotransmission, plasticity and aging in the mammalian
  central auditory system. Journal of Experimental Biology 2008.

**Next:** [A7.8 · Rules for agents in research](08-rules-for-agents-in-research.md)
