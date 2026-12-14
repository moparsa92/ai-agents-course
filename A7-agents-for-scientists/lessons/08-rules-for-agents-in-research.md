# A7.8 · Rules for using agents in research

## In plain words

Everything in Course A7 is allowed, but not everywhere and not with any data. Four sets of
rules apply to a scientist who uses AI agents: the rules on **data** (what you may send to a
tool), on **publishing** (what journals require you to disclose), on **funding and review**
(what funders forbid), and the **law** (data protection and, in Europe, the AI Act). This
lesson collects what each says, where to find the current text, and a checklist you can
copy into a lab's methods handbook.

These rules change. Every rule below was checked against its source for this course, and
each section names the source, so check the current text before you rely on it for a real
submission.

## The diagram

```
            your data ──► is it identifiable, or covered by consent / ethics approval?
                              │ yes                               │ no
                              ▼                                   ▼
              local model, or an approved tool          any tool your lab allows
              under a data agreement (D0, Track E)              │
                              │                                  │
                              └──────────────┬───────────────────┘
                                             ▼
                      keep a record: tool, version, settings, prompts, outputs
                                             ▼
                  publish: disclose the use (where the journal asks), never as an author,
                   check every reference and number, no generated images of results
                                             ▼
                 review: never upload someone else's manuscript or grant to an AI tool
```

## 1. Data: what you may send to a tool

| Rule | What it means for you |
|---|---|
| **Your consent forms and ethics approval** | If participants were told their data stays in the institution, sending it to an outside AI service breaks that promise, even if the service doesn't train on it. Read the data section of your approval before you start. |
| **GDPR** (EU and EEA, and any data about people there) | Health data, which includes EEG from identifiable people, is a *special category* (Article 9). You need a legal basis, a processor agreement with the provider, and attention to transfers outside the EU. Pseudonymised data is still personal data under GDPR. |
| **HIPAA** (US, health data from covered entities) | Protected health information may go only to a vendor that has signed a business associate agreement. Consumer chat apps don't sign them. |
| **Institutional policy** | Most universities now list which AI tools are approved for which data class. Use that list; it is often stricter than the law. |
| **Vendor terms** | Consumer plans of the main assistants have a setting that decides whether chats can be used to improve models; business, enterprise and education plans don't use them for training by default (A6.2). That is necessary for sensitive data, not sufficient. |

The practical rule: **de-identify first, use a local model for anything you are not sure
about**, and treat raw EEG headers with care. The BrainVision marker format you met in A7.2 has a
date field for each marker, and EDF headers have fields for a patient name and birth date. Strip them before
any file leaves your machine.

## 2. Publishing: what journals require

The big publishers and the ICMJE (the medical journal editors' committee) now agree on the
core points. Details differ, so read the journal's own page.

| | ICMJE | Springer Nature (incl. *Nature* journals) | Elsevier |
|---|---|---|---|
| Can an AI tool be an author? | no: it can't take responsibility | no: authorship needs accountability | no |
| Where to disclose use | at submission, in the cover letter and the appropriate section of the paper | in the Methods (or a suitable section if there are none) | a separate AI declaration in the paper; AI used *in the research methods* goes in Methods, with tool, version and developer |
| What needs no declaration | | | basic grammar, spelling and punctuation checks |
| Generated images | authors must be able to assert no plagiarism in text and images | generative AI images are not permitted, with narrow exceptions | AI may not create or alter images of research results; diagrams allowed with disclosure in the caption |
| Who is responsible | the human authors, for everything | the authors | the authors, who must check all output (references can be fabricated) |
| Citing an AI as a source | not acceptable as a primary source | | |

Two consequences for the work in this course:

- **Agent-produced analysis is a method.** If an agent ran your preprocessing (A7.2) or your
  extraction (A7.3), describe it in Methods like any other software: which tool and model,
  which version, what it did, how you checked it. Keep the trace file; it is your lab book.
- **Every reference and number is yours.** A7.4's checkers exist because a fabricated
  reference in a published paper is now treated as the authors' failure, not the tool's.

## 3. Funding and peer review

| Rule | Source | What it says |
|---|---|---|
| NIH peer review | notice NOT-OD-23-149 | reviewers may not use generative AI to analyse or write critiques of applications; uploading them would breach confidentiality |
| NIH applications | notice NOT-OD-25-132 | applications "substantially developed by AI" are not considered the applicant's original ideas; AI use found after award can be referred to the Office of Research Integrity; at most six applications per principal investigator per calendar year |
| Journal peer review | ICMJE, Springer Nature, Elsevier | don't upload a manuscript you are reviewing into an AI tool unless the journal explicitly allows it and confidentiality is assured; disclose any AI use in your report |

The review rule is the one people break without noticing. Pasting a manuscript you are
reviewing into a chat app to "summarise the methods" is uploading it.

## 4. The law on AI systems: the EU AI Act

The EU AI Act (Regulation (EU) 2024/1689) regulates AI systems by risk. Two exclusions in
Article 2 matter to researchers:

- **Article 2(6):** it does not apply to AI systems or models, including their output,
  developed and put into service *solely* for scientific research and development.
- **Article 2(8):** it does not apply to research, testing and development of AI systems
  before they are placed on the market or put into service, though other EU law still
  applies, and testing in real-world conditions is not covered by this exclusion.

So an agent you build to analyse your own EEG data for a paper is, in most cases, outside the
Act. A tool you build and then offer to clinics is not. If your work may turn into a medical
product, talk to your institution's regulatory office early; medical device rules apply on
top.

## 5. Reproducibility: a rule you set yourself

No regulator requires it yet, but reviewers increasingly ask, and your future self will too:

| Record | Why |
|---|---|
| tool, model name and version, settings (temperature, effort, mode) | the same prompt on another model is another experiment |
| the exact prompts and briefs | they are part of the method |
| the trace: every tool call and result | it is how you find out, later, what the agent actually did (A5, A7.2) |
| what a person checked, and how | the checks are what make the output trustworthy |
| code the agent wrote, saved as files | so it can be rerun without the agent (A7.2 saves every script) |

## A checklist for a lab handbook

1. Before using a tool: which data class is this, and is the tool approved for it?
2. De-identify; strip headers; prefer a local model when unsure.
3. Keep the trace, the prompts and the code the agent wrote.
4. Check every number against the data and every reference against Crossref or PubMed.
5. Describe agent use in Methods (tool, version, what it did, how it was checked) and in the
   AI declaration the journal asks for.
6. Never list an AI as an author; never cite it as a source.
7. No generated images of results.
8. As a reviewer: no uploading of manuscripts or grants to AI tools unless the journal or
   funder explicitly allows it.

## Common mistakes

| Mistake | Better |
|---|---|
| "training is off, so participant data is fine" | check consent, ethics approval and institutional policy first |
| disclosing AI use only in the acknowledgements | follow the journal: Methods, a declaration section, or the cover letter |
| summarising a manuscript under review with a chat app | it is a confidentiality breach under ICMJE and NIH rules |
| assuming the EU AI Act forbids research agents | research-only systems are excluded; products are not |
| keeping only the final answer | keep the trace and the code; they are the method |

## Exercises

1. Find your institution's list of approved AI tools and the data classes each may receive.
   Which tool in this course would you be allowed to use with raw EEG from your own study?
2. Write the Methods paragraph for the A7.2 analysis as if you were submitting it: tool,
   model, what it did, what you checked, and what you corrected.
3. Pick a journal you want to publish in. Find its AI policy and note where it wants the
   disclosure and what it says about images.

## Read more

- ICMJE Recommendations, section V, *Use of Artificial Intelligence in Publishing* (authors,
  reviewers, editors).
- Springer Nature editorial policy, *Artificial Intelligence (AI)*.
- Elsevier, *Generative AI policies for journals*.
- NIH notices NOT-OD-23-149 (peer review) and NOT-OD-25-132 (applications).
- Regulation (EU) 2024/1689 (AI Act), Article 2 and Recital 25.
- GDPR, Article 9 (special categories of personal data).

**Back to:** [Course A7 overview](../README.md) · **Next:** [A8 · Business agents](../../A8-business-agents/README.md)
