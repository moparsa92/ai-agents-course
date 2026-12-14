# A7.1 · What agents already do in research labs

Ask most researchers what an AI agent can do for them and they will say "summarise papers".
That is the smallest part of it. In published, peer-reviewed work, agents have planned
chemistry experiments and run them on lab robots. They have proposed drug candidates that
then worked in cell assays, and found a better way to multiply matrices than the one
mathematicians had used since 1969. One system reached the same mechanism as a
microbiology lab whose results were still unpublished.

This lesson goes through these systems one by one. For each one I give what it was built
from, what it actually did, who checked the result, and where it failed. The failures
matter as much as the successes. If you plan to use agents in your own research, you
need to know which steps they can be trusted with and which they cannot.

## In plain words

A research agent is a language model that runs in a loop with tools (Course B5 explains
the loop). The tools decide what kind of science it can do:

- With **search and a PDF reader**, it reads literature.
- With **a Python sandbox**, it analyses data.
- With **databases and bioinformatics software**, it works like a computational biologist.
- With **an API to a liquid-handling robot**, it does wet-lab work.
- With **an evaluator that scores its output automatically**, it can search through
  thousands of candidate solutions without a human in the loop.

The model is the same kind of model in every case. The tools, and how carefully its
output is checked, make the difference.

## Diagram: five levels of autonomy

![Five levels of research agents](../figures/five-levels.png)

I sort research agents into five levels by how much of the research cycle they handle
without a person. Each level includes the ones below it. Level 1 is where most people
start. Level 5 exists in research prototypes, and every one of those prototypes still
needs people to check the output.

| Level | Name | The agent does | You still do | Example systems |
|---|---|---|---|---|
| 1 | Reader | Finds, reads and summarises papers and datasets; cites sources | Judge relevance, check every number against the source | ChatGPT/Claude/Gemini deep research (Course A1–A2), Elicit, BrainGPT |
| 2 | Analyst | Writes and runs code on your data; makes figures and statistics | Check the code, the preprocessing choices and the statistics | Claude analysis tool, ChatGPT data analysis, Biomni |
| 3 | Hypothesis generator | Proposes new hypotheses, ranks them, argues against its own ideas | Decide which hypotheses are worth testing | Google AI co-scientist, Robin |
| 4 | Lab operator | Plans an experiment and runs it on instruments | Safety, hardware set-up, sample handling | Coscientist, ChemCrow |
| 5 | End-to-end researcher | Idea, experiment, analysis and written paper | Everything that decides if the paper is true | Sakana AI Scientist v2, AlphaEvolve (in a narrow domain) |

## How it works inside: the systems one by one

### Level 1 · Reading: BrainGPT and BrainBench

Luo and colleagues (*Nature Human Behaviour*, 2024) asked a simple question: can a
language model predict the results of a neuroscience experiment better than
neuroscientists can?

They built **BrainBench**. They took abstracts from recent *Journal of Neuroscience*
papers and wrote a second version of each with the result changed, for example "increased"
became "decreased", with the rest of the abstract kept consistent. Then both people and
models had to pick the real abstract.

- 171 human neuroscientists averaged **63%**. The top experts averaged about **66%**.
- General-purpose language models averaged **81%**.
- **BrainGPT**, a Mistral model further trained on the neuroscience literature, reached
  **86%**.

The models were also *calibrated*. When a model was more confident, it was more often
right, which is what you need if you want to use its confidence to decide what to check.

What this does and doesn't show: the models are very good at spotting which result
*fits the pattern of the literature*. That is useful for planning (if a model says your
predicted result is very unlikely, find out why before you collect data). It is not the
same as knowing what is true. A result that goes against the literature is exactly the
kind of finding a model like this would rate as unlikely.

### Level 2 · Analysis: Biomni

**Biomni** came from Stanford (Huang, Leskovec and colleagues), and the peer-reviewed
version appeared in *Science* in 2026 under the title "Autonomous biomedical research with
an artificial intelligence agent". It is a general biomedical agent. Instead of a few
tools it has an "environment" the authors built by mining thousands of papers for the
tools biologists actually use:

- **150** specialised tools
- **105** software packages
- **59** databases

The agent writes code that calls these tools, runs it, reads the output, and keeps going.
In one test it analysed more than 450 wearable-sensor data files in about 40 minutes. The
authors estimated that the same work would take a person more than 60 hours. They also
report over 10,000 labs using it.

For an EEG researcher, this is the level that matters most day to day. An agent at this
level can load a BIDS dataset, run a standard pipeline and show you the figures. Lesson
A7.2 does exactly that, and also shows where such an agent makes silent mistakes.

### Level 3 · Hypotheses: Google AI co-scientist

Google's **AI co-scientist** (Gottweis et al., arXiv 2502.18864, 2025) is a team of
agents built on Gemini 2.0. Each agent has one job:

| Agent | Job |
|---|---|
| Supervisor | Splits the research goal into tasks and gives out compute |
| Generation | Writes candidate hypotheses, partly through simulated scientific debate |
| Reflection | Reviews each hypothesis like a peer reviewer: correctness, novelty, testability |
| Ranking | Runs a tournament in which hypotheses are compared pair by pair and given **Elo** scores, like chess players |
| Evolution | Takes the top hypotheses and improves, combines or simplifies them |
| Proximity | Groups similar hypotheses so the tournament doesn't fill with duplicates |
| Meta-review | Looks for patterns across all reviews and feeds them back to the other agents |

The more compute it was given, the higher the Elo of its best hypotheses rose. Experts
also judged these hypotheses more novel and more useful than those from other systems.
That curve is the reason this design is interesting.

Three results were tested in real labs:

1. **Drug repurposing for acute myeloid leukaemia (AML).** Among its proposals was
   KIRA6, a drug not previously linked to AML, which reduced cancer cell viability at
   clinically relevant concentrations in lab tests.
2. **Liver fibrosis.** It proposed epigenetic targets, and drugs aimed at them showed
   anti-fibrotic activity in human liver organoids.
3. **Bacterial gene transfer.** Researchers at Imperial College had found, in unpublished
   work, how a family of mobile genetic elements (cf-PICIs) spreads between bacterial
   species: by using the tails of different phages. Given only the question and the
   published background, the co-scientist ranked this same mechanism as its top
   hypothesis.

The third result is the one I find most striking. The answer could not have been in the
training data, because it had not been published.

### Level 3 · Hypotheses plus data: Robin

**Robin**, from FutureHouse (arXiv 2505.13400, 2025), combines literature agents with a
data-analysis agent. It chains them together: read, hypothesise, design an assay, then
interpret the data that comes back.

Its target was dry age-related macular degeneration (dry AMD), a cause of blindness with
few treatments. Robin proposed that increasing **phagocytosis by retinal pigment
epithelium (RPE) cells** might help. It suggested candidate drugs, and people in the lab
ran the assays. Robin then analysed the results and proposed a follow-up. The result was
**ripasudil**, a ROCK inhibitor already approved for glaucoma in Japan, which increased
RPE phagocytosis. In a follow-up RNA-seq experiment, which Robin also designed and
analysed, ripasudil raised expression of **ABCA1**, a lipid efflux pump, which suggests a
mechanism.

The authors state that all the hypotheses, experiment plans, data analyses and figures in
the main text came from Robin. People did the bench work. This is still a cell-assay
result, not a treatment; ripasudil for dry AMD would need animal studies and clinical
trials.

### Level 4 · Running the lab: Coscientist and ChemCrow

**Coscientist** (Boiko, MacKnight, Kline and Gomes, *Nature* 624:570–578, 2023) gave GPT-4
four commands it could call:

| Command | What it does |
|---|---|
| `GOOGLE` | Searches the web |
| `DOCUMENTATION` | Reads instrument and API documentation, so it can learn hardware it has never seen |
| `PYTHON` | Runs code for calculations |
| `EXPERIMENT` | Sends code to real lab hardware: an Opentrons OT-2 liquid handler, or the Emerald Cloud Lab |

With these, Coscientist planned and ran palladium-catalysed **Suzuki and Sonogashira
coupling reactions** and confirmed the products. On reaction-optimisation problems
(with data from earlier experiments as a lookup table), it found good conditions in
fewer trials than a standard Bayesian optimisation baseline.

The details are worth reading. People still moved plates between instruments by hand. And
the authors did **not release their code and prompts in full**, because they worried the
same system could be used to make dangerous chemicals. That dual-use concern runs through
the whole field.

**ChemCrow** (Bran, Cox, Schilter, Baldassari, White and Schwaller, *Nature Machine
Intelligence*, 2024) went a different way. It gave GPT-4 18 expert chemistry tools
(retrosynthesis, molecule properties, safety checks, patent lookup) and connected it to
IBM's RoboRXN cloud lab. It planned and executed syntheses of an insect repellent and
three organocatalysts, and helped find a new chromophore. The paper found something
useful for anyone evaluating agents. When chemists graded the answers, they preferred
ChemCrow. When GPT-4 graded the same answers, it preferred plain GPT-4, whose answers
read more fluently but were less correct. **A model is not a reliable judge of
scientific correctness, including its own.**

### Level 5 · The whole paper: Sakana AI Scientist v2

Sakana's **AI Scientist v2** (Yamada et al., arXiv 2504.08066, 2025) tries to do the
whole cycle for machine-learning research. It proposes an idea, writes and runs the
experiments through a tree search over code versions, makes the figures (and checks them
with a vision model), and writes the paper.

The team submitted three fully generated papers to a workshop at ICLR 2025, with the
organisers' agreement. One got reviewer scores above the average acceptance threshold. It
was withdrawn before publication, as planned.

Read that result carefully:

- Workshop papers are accepted much more often than main-conference papers.
- The humans chose which three of the generated papers to submit.
- The authors' own review found citation errors and other mistakes in the papers.
- The accepted paper reported a negative result, which is honest but makes the bar lower.

So the system can produce something that passes a quick review. Whether the content is
correct is a separate question, and here the answer was "partly".

### Level 5 in a narrow domain: AlphaEvolve

DeepMind's **AlphaEvolve** (2025, arXiv 2506.13131) is different from everything above,
and it shows what agents can do when the result can be checked *automatically*.

AlphaEvolve uses Gemini models to propose changes to a program. An evaluator runs each
new program and scores it. The best programs are kept and mutated again, in an
evolutionary loop that can run for days. Because the score comes from running code, not
from a model's opinion, the loop can explore thousands of ideas without drifting into
nonsense.

Results:

- A procedure that multiplies two **4×4 complex-valued matrices with 48 scalar
  multiplications**, one fewer than Strassen's 1969 algorithm needs for this case.
- On **more than 50** open problems in mathematics (analysis, geometry, combinatorics),
  it matched the best known solution in about **75%** and improved it in about **20%**.
- At Google, a better scheduling heuristic recovers on average **0.7%** of the company's
  worldwide compute, and a faster matrix kernel (23% speed-up) cut Gemini's overall
  training time by about 1%.

The lesson for scientists is that **an agent can search much further than a person
can, but only when you can write down what "better" means as a number a computer can
calculate**. In EEG work that might be the cross-validated accuracy of a decoder on held-out
participants, or the fit of a source model. It will never be "is this hypothesis
interesting".

## Things most people don't know agents can do

These are less famous capabilities. You can use all of them today with the assistants
from Course A1 or the frameworks from Course D:

| Capability | What it looks like in practice | Lesson |
|---|---|---|
| Read instrument documentation and drive the device | Coscientist learned the OT-2 API from its manual. Same idea: an agent reads the docs for your amplifier's SDK or LSL and writes the acquisition script | C7, A7.5 |
| Recompute a paper's statistics | Give it the reported means, SDs and n; it recomputes t, F and p, and flags values that don't match (the same check the statcheck tool runs on reported statistics) | A7.4 |
| Check every reference | Resolves each DOI, compares title and authors, and finds citations that don't exist or don't say what the text claims | A7.4 |
| Extract methods from 100 papers into one table | Sampling rate, reference, filter settings, ICA use, number of participants, effect sizes | A7.3 |
| Translate old code and prove it matches | Converts EEGLAB MATLAB to MNE-Python and writes tests that compare outputs on the same file | A7.5 |
| Argue against your hypothesis | A "reviewer" agent finds the strongest alternative explanation before you run the study | A7.7 |
| Work on a schedule | Checks OpenNeuro, bioRxiv and PubMed every week and emails you a filtered list | A7.6 |
| Search with a computed score | AlphaEvolve-style loops for preprocessing parameters or decoder design, scored on held-out data | C8, A7.7 |

## Where agents fail in science

Every system above has failure modes, and they are the same ones you will meet:

1. **Plausible but wrong numbers.** In Course A1 all three assistants reported participant
   counts. Each got at least one wrong, and each wrong answer was stated confidently. An
   agent's "I verified this" is not verification.
2. **Fluency mistaken for correctness.** ChemCrow's evaluation showed that GPT-4 preferred
   the fluent wrong answer. Don't let a model grade a model on facts.
3. **Silent analysis choices.** An analysis agent picks a filter, a reference and an
   epoch window without asking. Each choice can change the result. You must read the
   code, not only the figure.
4. **Leakage.** Agents split data by trials rather than by participants unless you tell
   them otherwise (Course B1.3 shows why this inflates accuracy).
5. **Hypotheses that follow the literature too closely.** BrainBench shows that models are
   excellent at predicting what the literature expects. That is also a bias against
   surprising findings.
6. **Dual use.** Coscientist's authors held back code. A model that can plan a synthesis
   can plan a dangerous one; agent providers filter for this, and so should you.
7. **Accountability.** No journal accepts an AI as an author. The human authors answer
   for every claim. Lesson A7.8 covers disclosure rules.

## Hands-on

Pick one of your own past results (a figure from your thesis or a paper you know well) and
try three levels with an assistant from Course A1:

1. **Level 1.** Ask the assistant to find the five most relevant papers and summarise
   what they predict for your result. Check each citation exists, and check that each one
   says what the summary claims.
2. **Level 3.** Write a BrainBench-style test of your own. Give it your abstract and a
   version with the main result reversed, without saying which is real. Ask which is more
   likely and why. If it picks the wrong one, read its reasons. That tells you how
   surprising your finding is relative to the literature.
3. **Reviewer agent.** Ask it to act as a hostile reviewer and give the three strongest
   alternative explanations for your result. Score each one yourself: did you already
   control for it?

Keep the transcript. You will reuse it in A7.7.

## Common mistakes

- **Reading the headline, not the methods.** "AI wrote an accepted paper" turns into a
  workshop, a hand-picked submission and a withdrawn paper once you read the methods.
  Read research-agent papers the way you would read any paper.
- **Assuming level 5 means level 1 is solved.** Systems that run whole projects still
  make citation errors.
- **Thinking autonomy is the goal.** In the successes above (co-scientist, Robin,
  Coscientist) people designed the checks and did or supervised the bench work. The
  useful pattern is agent speed plus human verification.
- **Giving an agent identifiable patient or participant data in a consumer chat app.**
  Check your IRB protocol and data-use agreement first (A7.8).

## Exercises

1. For each of the five levels, name one task in your own research that an agent could do
   at that level, and the check you would need before trusting the output.
2. Why could AlphaEvolve run for days without human review, while the AI co-scientist's
   hypotheses needed lab tests? Answer in terms of what the evaluator measures.
3. BrainBench compared models with 171 neuroscientists. Suggest one way the benchmark
   could overstate the models' advantage, and one way it could understate it.
4. ChemCrow's chemists and GPT-4 disagreed about which answers were better. Design a
   small evaluation for an EEG-analysis agent that does not rely on a model as judge.
5. Coscientist's authors withheld part of their code. Find one tool or dataset in your
   field that could be misused, and write two sentences on how you would handle it.

## Read more

- Luo, X. et al. (2024). Large language models surpass human experts in predicting
  neuroscience results. *Nature Human Behaviour*. doi:10.1038/s41562-024-02046-9
- Huang, K. et al. (2026). Autonomous biomedical research with an artificial intelligence
  agent. *Science*. doi:10.1126/science.adz4351 (earlier preprint: bioRxiv 2025, "Biomni")
- Gottweis, J. et al. (2025). Towards an AI co-scientist. arXiv:2502.18864
- Ghareeb, A. E. et al. (2025). Robin: A multi-agent system for automating scientific
  discovery. arXiv:2505.13400
- Boiko, D. A., MacKnight, R., Kline, B. & Gomes, G. (2023). Autonomous chemical research
  with large language models. *Nature* 624, 570–578. doi:10.1038/s41586-023-06792-0
- Bran, A. M. et al. (2024). Augmenting large language models with chemistry tools.
  *Nature Machine Intelligence*. doi:10.1038/s42256-024-00832-8
- Yamada, Y. et al. (2025). The AI Scientist-v2: Workshop-level automated scientific
  discovery via agentic tree search. arXiv:2504.08066
- Novikov, A. et al. (2025). AlphaEvolve: A coding agent for scientific and algorithmic
  discovery. arXiv:2506.13131

Next: [A7.2 · An agent analyses an EEG recording for you, and you check it](02-agent-analyses-eeg.md)
