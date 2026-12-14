# Lesson A1.4 · Microsoft Copilot, screen by screen

*The screens below come from a **free**, personal Microsoft account in Chrome on
Windows, at copilot.com. Copilot changes often, so if your screen looks a little
different, look for the same words. My account name is blurred in the screenshots.*

> **Two products share the name.** *Microsoft Copilot* (copilot.com, the Windows and
> phone apps) is the consumer assistant in this lesson. *Microsoft 365 Copilot* is the
> work version inside Word, Excel, Outlook and Teams, run by your organisation's IT
> department. They look alike and share features, but the work version follows your
> organisation's rules and can see your organisation's files. If your university gives
> you Copilot, it is probably the work version.

## In plain words

Copilot is Microsoft's assistant. It runs on large language models from OpenAI and
from Microsoft itself, and it searches the web with Bing. Its strengths come from
Microsoft: it is built into Windows, Edge and Office, and it exports straight to Word,
Excel and PowerPoint.

The screen has two tabs at the top left. **Chat** is the normal assistant. **Cowork** is
an agent that plans and carries out multi-step jobs in your apps and in a browser,
asking you before sensitive actions. On a free account Cowork shows only an
*Upgrade to unlock* button, so this lesson explains it but can't run it.

In this lesson you learn every part of the screen, run the same EEG research task as in
Lessons A1.1 to A1.3, open the **Sources** panel to see what Copilot read, ask it to
check itself, and then check every number against the dataset files.

**Good for:** quick, well-sourced answers; sending a result to Word, Excel or
PowerPoint in one click; anything already in the Microsoft world. **Not good for:**
noticing what a dataset's README warns about. It reads metadata well but doesn't say
when a dataset fails your unstated criteria.

## The diagram

![Copilot: a router, a search loop and a two-part source list](../figures/copilot-research-run.png)

Three things happen before you see the answer:

1. **How long to think?** In *Auto* mode Copilot decides for itself whether to answer
   at once or to reason for longer (step 3).
2. **What to read?** The model searches and opens pages. For our question the Sources
   panel listed **32 entries**: GitHub copies of OpenNeuro datasets, EEGDash and NEMAR
   (two mirrors that index EEG datasets), OpenNeuro pages and a Hugging Face mirror.
3. **What to keep?** It looked at about ten candidate datasets and **dropped** an fMRI
   dataset, an ECoG dataset, an intracranial dataset, a Parkinson's resting-state
   dataset and a reading study. That filtering is the most important step, and the
   only evidence of it is the **More** list in the Sources panel (step 6).

This is the agent loop from [Lesson 0.1](../../00-start-here/lessons/01-what-is-an-agent.md)
with search and page reading as its tools. Like Gemini, it showed no sign of downloading
a data file or running code.

## Step 1 · The main screen

![Copilot main screen](../images/a1_copilot_01_home.png)

1. **Chat / Cowork.** The two modes. Chat is the assistant; Cowork is the agent
   (step 4).
2. **New chat, Search, Library, Notebooks.** *Search* finds old chats. *Library* keeps
   the files and images you made or uploaded. *Notebooks* are project spaces: you put
   files and notes in a notebook and every chat inside it can use them. For a thesis
   chapter, one notebook per chapter works well.
3. **Shopping, More.** Shopping is a product search. *More* opens Discover, Health and
   Learn (next picture).
4. **Chats.** Your history. Each chat gets a title from its first message.
5. **The mode picker** (*Auto*). See step 3.
6. **The message box.** The **+** on its left opens files and tools (step 2).
7. **Suggestion chips.** *Explore, Shop, Play*. The **⋯** opens the **Prompt Lab**, a
   library of example prompts and your saved prompts.
8. **Share, Upgrade, ⋯.** The **⋯** holds Settings, app downloads, help and feedback.
9. **Settings** (the gear). Step 7.

![More](../images/a1_copilot_04_more.png)

1. **Discover** (news and ideas), **Health** (health questions with sources) and
   **Learn** (the learning tools in step 2).

## Step 2 · The + menu

![The + menu](../images/a1_copilot_02_plus.png)

1. **Add content, Upload files, Attach cloud files.** Upload a PDF, a table or an image
   from your computer, or attach one from OneDrive.
2. **Designer** makes and edits images. **Pages** is a shared document you write with
   Copilot, the same idea as ChatGPT's canvas or Gemini's Canvas.
3. **Learning tools** (next picture).
4. **Change data sources.** Connectors (two pictures down).

![Learning tools](../images/a1_copilot_06_learning.png)

1. **Guided Learning, Take a quiz, Create flashcards, Homework helper.** Guided Learning
   explains step by step and asks you questions instead of giving the answer. Useful
   when you learn a new method, such as mTRF models, and want to be tested.

![Select sources](../images/a1_copilot_07_sources.png)

1. **Search sources.**
2. **"0 sources enabled", Turn on all.** Nothing is connected by default. Don't press
   *Turn on all*.
3. **The list of connectors.** On this account there were 14: Atlassian Rovo, Canva,
   Cloudflare, GitHub, Gmail, Google Calendar, Google Contacts, Google Drive, Linear,
   LinkedIn Hiring Pro, LinkedIn Profile, Notion MCP, PayPal and Stripe. Note
   *Notion MCP*: at least one connector is an MCP server, the Model Context Protocol
   that you will build yourself in Course C.
4. **Manage sources.** Opens the same list in Settings.

A connector gives the agent new tools and new data. A GitHub connector lets it read
your repositories. A Gmail connector lets it read your mail. Each one widens what a
wrong step or a malicious web page could reach, so connect only what a task needs.

## Step 3 · The mode picker

![Modes](../images/a1_copilot_03_models.png)

1. **Auto** *(decides how long to think)*. The default. A router reads your question
   and picks a mode.
2. **Quick Response** *(answers right away)*. No visible reasoning. Fast and fine for
   simple questions.
3. **Think Deeper** *(think longer for better answers)*. A reasoning model (Lesson B4.3)
   that writes hidden reasoning tokens before answering. Microsoft's help pages say it
   uses OpenAI's reasoning models. Use it for planning an analysis or checking a
   calculation.

Unlike ChatGPT and Claude, the free plan doesn't let you name a specific model. You
choose *how much thinking*, and Microsoft chooses the model.

## Step 4 · Cowork: Copilot as an agent

![Cowork](../images/a1_copilot_05_cowork.png)

1. **The Cowork tab.**
2. **New task, My tasks, Automations, Customize.** *My tasks* lists running and finished
   jobs. *Automations* runs a prompt on a schedule, for example "every Monday, list new
   EEG datasets on OpenNeuro". *Customize* sets your preferences for the agent.
3. **Projects.** Folders that group tasks and files.
4. **PREVIEW.** The feature is still in preview.
5. **What it does.** Plans and schedules multi-step tasks, creates documents, sheets and
   slides, and works with your apps. The icons show OneDrive, Outlook, a calendar,
   Google Drive and Gmail.
6. **Upgrade to unlock.** On a personal account Cowork needs an eligible Microsoft 365
   subscription.

According to Microsoft's help page, Cowork can create and edit Word, Excel, PowerPoint
and PDF files, draft and send email, manage your calendar and OneDrive files, and use
websites "in a human like way, such as clicking, scrolling, and typing". You can watch a
task, stop it or take control, and it asks for approval before sensitive actions.

This is the same kind of agent as ChatGPT's agent mode, Claude's Cowork and Gemini's
Task mode. Course A4 is about browser and computer-use agents like these, and how to supervise them.

## Step 5 · Ask the research question

![The prompt](../images/a1_copilot_12_prompt.png)

1. **The same prompt** as every A1 lesson, in *Auto* mode:

   > Find three open EEG datasets on OpenNeuro that were recorded while people
   > listened to speech. For each one, give the dataset ID, the number of
   > participants, the task, and a link. Put the result in a table and cite your
   > sources.

2. **Send.**

![Working](../images/a1_copilot_13_working.png)

1. **"Just a sec…"** Copilot is searching. It shows no step-by-step progress.
2. **Stop generating.**
3. **"Copilot is an AI and may make mistakes."**

## Step 6 · Read the answer, and check it

![The answer](../images/a1_copilot_14_answer.png)

1. **The table** started to appear after about 15 seconds and was finished in about 20.
2. **Citation pills.** Grey words such as *eegdash +1* after each claim. Hover to see the
   page; *+1* means a second page supports the same claim.
3. **The link** to each dataset on OpenNeuro.

![The rest of the table](../images/a1_copilot_15_answer2.png)

1. **The second and third datasets.** ds006104 (speech sounds) and ds008892 (an
   auditory attention task).

![The end of the answer](../images/a1_copilot_16_end.png)

1. **Copy, thumbs up, thumbs down, regenerate, ⋯.**
2. **Sources.** Opens the Sources panel (next picture). Always open it.
3. **Suggested follow-ups.** Clicking one only puts the text in the message box. You
   still press send.
4. **Share** the chat.

![The Sources panel](../images/a1_copilot_17_sources.png)

1. **References / Personalization.** *Personalization* lists memories or past chats used
   for this answer. Here it was empty.
2. **Citations.** The 7 pages the answer cites: EEGDash, NEMAR, two GitHub pages for
   ds004408, two for ds006104 and the OpenNeuro page of ds008892.
3. **More.** 25 more entries that Copilot found but didn't cite. This list shows what it
   *rejected*: six entries for ds003020 (fMRI), six for ds002778 (Parkinson's resting
   state), two for ds005574 (the "Podcast" ECoG dataset), ds004703 (intracranial EEG),
   ds007058 (a reading study), a Chinese inner-speech dataset and a multimodal language
   dataset.

The More list is the closest Copilot comes to showing its work. Claude showed the files
it read, and Gemini showed its searches. Copilot shows the pages, without the order or
the queries.

![The answer menu](../images/a1_copilot_18_answer_menu.png)

1. **Share response.** A link to this one answer.
2. **Edit in Pages.** Moves the answer into a Pages document.
3. **Export to.**
4. **Word, Excel, PowerPoint, PDF.** The table goes straight into Excel. No other
   assistant in this course does this from the answer itself.

![The top menu](../images/a1_copilot_19_top_menu.png)

1. **Settings, Download apps, Help and tips, Send feedback.**

**Now check it yourself.** For each dataset I listed the subject folders on OpenNeuro's
public storage and read the README, `participants.tsv` and an `_eeg.json` file:

| Dataset | Copilot said | The dataset's own files show | Verdict |
|---|---|---|---|
| ds004408 | 19 participants; audiobook *The Old Man and the Sea*; 128-channel EEG | 19 subjects; README: audiobook segments, 128-channel BioSemi, 512 Hz | correct |
| ds006104 | 24 participants (8 + 16); speech sounds, phonemes, words, pseudowords; button presses | README: 8 (P01–P08) + 16 (S01–S16); "listened to speech sounds and identified stimuli with a button-press response"; **TMS** to motor cortex and Broca's area during the task | correct, but TMS not mentioned |
| ds008892 | 30 EEG participants; cue-masked bimodal auditory attention task with speech | EEG for sub-01 to sub-30 (12 files each), fNIRS only for sub-31 to sub-40; 32-channel Enobio, 500 Hz, 69.5-second trials; listeners attend to one of two mixed speakers | correct |

All three counts were right, which no other assistant in Course A1 managed. Copilot also
noticed that ds008892 has 40 subject IDs but only 30 with EEG, a trap that a quick look
at `participants.tsv` (40 rows) would miss.

But three things a careful scientist would want to know were missing:

- **ds006104 applies TMS during the task.** Claude excluded this dataset for that reason
  in Lesson A1.2. Copilot, like Gemini, didn't mention it.
- **ds008892's README warns that its trial-to-event mapping is provisional.** It says
  the mapping "must be confirmed with the data owner before scientific analyses".
  Anyone planning an analysis needs to know this, and Copilot cited the page that says
  it.
- **ds008892 includes participants aged 15 and 17.** If you meant healthy adults,
  `participants.tsv` shows this in a second.

"Bimodal" in that dataset's title means EEG plus fNIRS, not a two-modality task.
Copilot copied the title into the task column, which reads as if the task were bimodal.

### A second check: ask it to check itself

![Verify](../images/a1_copilot_20_verify.png)

1. **The suggested follow-up "Verify the participant counts"**, sent as is.
2. **A new table** with evidence for each count: subject folders, README text and
   mirror sites. The ID in the third row is cut to *ds008*, a small formatting slip.

![The correction](../images/a1_copilot_21_correction.png)

1. **The ID cut short** again in this view.
2. **"Correction to my previous answer"**. It says its first answer called ds008892
   "30 participants" and should have said "30 EEG participants". But the first answer
   *already said* "30 EEG participants" (see the table above). The correction corrects
   nothing.

This is a known behaviour. When you ask a model to verify, it often feels it must find
*something* to fix, even when its answer was right. A self-check is not an independent
check. It's the same model reading the same pages. The real check is the table above:
files you opened yourself.

## Step 7 · Settings and privacy

![General](../images/a1_copilot_11_general.png)

1. **Name and Theme.**
2. **Copy with sources.** On by default. When you copy an answer, the sources come
   with it. Keep it on.

![Personalization](../images/a1_copilot_09_personalization.png)

1. **Customize Copilot.** Your standing instructions, such as *"I am an EEG researcher.
   Always give dataset IDs and say where each number comes from."*
2. **Saved memories.** Facts Copilot remembers about you. *Manage* shows and deletes
   them.
3. **Chat history.** Copilot may use your past chats to personalise answers.
4. **One shared experience.** Your activity may be shared across Microsoft products.
5. **Ads personalization.** Microsoft may show you personalised ads based on data
   about you.

All five were **on** on this new account.

![Data controls](../images/a1_copilot_10_data.png)

1. **Shared prompts, Shared links.** Everything you have shared with a link. Check it
   now and then.
2. **Diagnostic data for Microsoft 365.**

What Microsoft's privacy help says about consumer Copilot:

- **Model training.** Conversations, including uploaded files, may be used to train
  Microsoft's models unless you opt out. The help pages name the switches *Training on
  conversation activity* and *Training on voice conversations*, under **Privacy** in your
  profile settings. Some users are excluded by default: users under 18, users signed in
  with a work or school account, and users in some countries. The settings screens
  shown above had no switch with that name, so if you can't find it, search the
  Copilot help for "privacy controls" and follow the current steps for your app.
- **Before training**, names, contact details, account IDs and similar data are
  removed, and faces in uploaded images are blurred.
- **Retention.** Conversation history is kept for 18 months by default. You can delete
  single chats or your whole history.
- **Human review.** Some conversations are reviewed by people, for product improvement
  and safety.
- **Ads.** Turning training off doesn't stop conversations from being used for ads.
  That is a separate setting (item 5 above).

For unpublished data or anything under a data-use agreement: switch training off before
you upload, and remember that the work version, Microsoft 365 Copilot, is usually the
better choice because your organisation's agreement with Microsoft covers it.

## Every option, in one table

| Option | Where | Default (free) | When to change it |
|---|---|---|---|
| Mode | top left | Auto | Think Deeper for planning and calculations |
| Chat / Cowork | top of sidebar | Chat | Cowork (paid) for multi-step jobs in apps and websites |
| Upload / cloud files | + menu | none | to ask about your own PDF or table |
| Pages | + menu | off | to write a document together |
| Learning tools | + menu | off | to be taught and tested on a new method |
| Data sources (connectors) | + menu or Settings → Sources | 0 enabled | connect one only when a task needs it |
| Notebooks | sidebar | none | one per project, with its files |
| Customize Copilot | Settings → Personalization | on, empty | add your field and how you want answers |
| Memories, chat history | Settings → Personalization | on | off for sensitive work |
| Ads personalization | Settings → Personalization | on here | off if you prefer |
| Training on conversations | Privacy controls (see above) | on for most adults | off for confidential or unpublished work |

## ChatGPT, Claude, Gemini or Copilot for this task?

| | ChatGPT (A1.1) | Claude (A1.2) | Gemini (A1.3) | Copilot (A1.4) |
|---|---|---|---|---|
| Time (roughly) | not timed | 1 to 2 minutes | about 15 seconds | about 20 seconds |
| Tools it used | web search | web search, page fetch, code | Google Search | web search and page reading |
| Counts that match the EEG files | 1 of 3 | 2 of 3 | 2 of 3 | **3 of 3** |
| Warned about problems | yes: sources disagree on counts | yes, in detail | no | no (missed TMS, minors, provisional mapping) |
| Excluded unsuitable data | not asked | yes (TMS dataset) | no | no (included the TMS dataset) |
| Shows what it read | source pills | files read | search steps | Citations + More list |
| Self-check | | | | invented a correction |

Copilot got every number right and still missed what mattered most for a study plan.
The tools differ less in accuracy than in what they *notice*. That is why the exclusion
criteria belong in your prompt.

## Common mistakes

- **Confusing Microsoft Copilot with Microsoft 365 Copilot.** Different products,
  different privacy rules.
- **Pressing "Turn on all" in Data sources.** Each connector is a new door into your data.
- **Treating "Verify" as verification.** It is the same model rereading the same pages.
  Open the files yourself.
- **Never opening the Sources panel.** The More list shows what the answer is based on
  and what it ignored.
- **Copying a dataset title into a table** without reading it. "Bimodal" here was about
  the recording, not the task.
- **Leaving training, memory and ads on** for research chats with private data.

## Exercises

1. Run the prompt again with *"healthy adults only, no brain stimulation, no clinical
   groups"*. Which datasets change?
2. Switch to **Think Deeper** and ask the original question. Is the table different? Is
   it slower?
3. Export the table to Excel from the ⋯ menu. Add a column with the sampling rate from
   each dataset's `_eeg.json`, which you look up yourself.
4. Open the Sources panel of your answer. Pick two entries from *More* and decide whether
   Copilot was right to leave them out.
5. Find the model-training setting for your own account, write down how it is set, and
   decide whether to change it.

## Read more

1. Microsoft Support, [Get started with Microsoft Copilot Cowork for personal accounts](https://support.microsoft.com/en-us/Microsoft-365-Copilot/get-started-with-cowork-frontier).
2. Microsoft Support, [Conversation modes in Microsoft Copilot](https://support.microsoft.com/en-US/microsoft-copilot/conversation-modes-in-microsoft-copilot).
3. Microsoft Support, [Microsoft Copilot privacy controls](https://support.microsoft.com/en-us/microsoft-copilot/microsoft-copilot-privacy-controls)
   and [Privacy FAQ for Microsoft Copilot](https://support.microsoft.com/en-us/topic/privacy-faq-for-microsoft-copilot-27b3a435-8dc9-4b55-9a4b-58eeb9647a7f).
4. Shi, K. et al. CuBiAAD: a cue-masked bimodal auditory attention dataset based on EEG
   and fNIRS (ds008892). [doi:10.18112/openneuro.ds008892.v1.0.0](https://doi.org/10.18112/openneuro.ds008892.v1.0.0).
5. Huang, J. et al. (2024). Large language models cannot self-correct reasoning yet.
   [arXiv:2310.01798](https://arxiv.org/abs/2310.01798).

Next: Course A2 · Deep research agents.
