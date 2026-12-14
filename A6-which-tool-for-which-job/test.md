# Course A6 · Test

Answer without looking back, then check with the key at the end.

1. Three of the four assistants in Course A1 said ds004718 has 52 participants. Why were
   they wrong for an EEG study, and what kind of tool could have noticed?
2. Copilot got all three counts right. Name two things it missed that matter more for a
   study plan.
3. You asked a tool to verify its own answer, and it reported a correction. What should you
   conclude, and what should you do instead?
4. Put these questions from the decision path in the right order, and say why the first
   one comes first: "Must it run code?", "Does the input contain data you may not share?",
   "Will you do this again and again?".
5. A colleague wants to paste interview transcripts from participants into a consumer chat
   app with training switched off. Is that enough? Give two reasons.
6. Name four different products that are all called "Copilot", and the kind of tool each
   one is.
7. Why is a chat app a poor choice for a result that goes into a paper, even if its answer
   is right?
8. Tool X scored 3 of 3 and tool Y 1 of 3. What is the 95% interval for X, and is X better?
9. Roughly how many checked items per tool do you need to tell a 90% tool from a 60% tool,
   and what does that mean for comparisons you read online?
10. List four things you must record about each tool when you test it, so that the test
    can be repeated.

---

## Answer key

1. One subject (`sub-HK031`) has an MRI scan but no EEG, so only 51 have EEG files. The
   README says 52, and tools that read only web pages repeat it. A tool that lists and
   counts the EEG files themselves (a coding agent, or an assistant that runs code on the
   file list) could notice. (A6.1)
2. Any two of: ds006104 applies TMS during the task; ds008892 includes participants aged 15
   and 17; ds008892's README says its event mapping is provisional and must be confirmed
   with the data owner. (A6.1)
3. A self-check is the same model reading the same pages, and it tends to find something to
   change even when the answer was right (A1.4 invented a correction). Check against the
   source files yourself. (A6.1)
4. Data you may not share; again and again; run code. Data comes first because a rule about
   participant data overrides every other consideration: if it can't leave the machine, the
   other choices must fit that. (A6.2)
5. No. Training switched off doesn't mean the data may be sent to an outside service at
   all: the ethics approval or consent may forbid it, the processing country may matter
   (GDPR, institutional policy), and identifiable data should be removed or kept on a local
   or approved tool. (A6.2)
6. Microsoft Copilot (chat assistant), Microsoft 365 Copilot (business agent over company
   data), GitHub Copilot (coding agent), Copilot Studio (agent and workflow builder). (A6.2)
7. It can't be repeated or audited: the model can change without notice, settings are not
   fixed, and there is no saved trace of inputs and outputs. A script or workflow with a
   fixed model version and a trace file can be. (A6.2)
8. About 44% to 100% (Wilson). No: Fisher's exact test gives p = 0.40, and the intervals
   overlap. Three items can't separate the tools. (A6.3)
9. About 30 per tool (p ≈ 0.015 at 30, 0.30 at 10). Most online comparisons use a handful
   of examples and can't support the rankings they claim. (A6.3)
10. Any four of: the product, the plan, the model name shown, the mode (search, thinking,
    research), the exact prompt and files, whether memory or personalisation was on, and
    the number of runs per item. (A6.3)
