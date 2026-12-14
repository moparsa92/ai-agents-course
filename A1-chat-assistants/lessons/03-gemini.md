# Lesson A1.3 · Gemini, screen by screen

*The screens below come from a **free**, personal Google account in Chrome on
Windows. Gemini changes often, so if your screen looks a little different, look for the
same words. My profile photo is blurred in the screenshots.*

> **Use a personal Google account for this lesson.** Work and school accounts (for
> example a university account) are managed by an administrator, who may switch Gemini
> features off. Task mode needs a personal account.

## In plain words

Gemini is Google's assistant. Its two strengths come from Google itself: it searches
with **Google Search**, and it can connect to your **Google apps** (Gmail, Drive,
Calendar, Photos). On the free plan you don't choose the model. A router picks one of
three Gemini 4 models for each question.

Gemini also has two modes under the message box. **Chat** is the normal assistant.
**Task** is an agent that works through a multi-step job for you: it browses websites,
acts in your Google apps and creates files. It stops to ask before anything sensitive.

In this lesson you learn every part of the screen and run the same EEG research task as
in Lessons A1.1 and A1.2. Then you open Gemini's thinking steps and check every number
against the dataset files.

**Good for:** fast answers grounded in Google Search, anything inside Google Workspace,
quick tables with proper dataset citations. **Not good for:** checking numbers against
raw data. In our test it never opened a file or ran code, so it could only repeat what
web pages said.

## The diagram

![Gemini: a router, then a search loop](../figures/gemini-router-search.png)

Two decisions happen before you see an answer:

1. **Which model?** In Auto mode, a fast **router** reads your question and sends it to
   one of three models. On the free plan you can't override this. On paid plans you can
   pick one yourself (step 3).
2. **Search first?** The chosen model decides whether it needs fresh facts. For our
   question it ran **three Google searches**, read the snippets, and wrote the answer.

This is the agent loop from [Lesson 0.1](../../00-start-here/lessons/01-what-is-an-agent.md)
with a single tool, Google Search. Compare it with Claude's run in Lesson A1.2, which
used three kinds of tools (search, page fetch, code). The difference in tools explains
the difference in results (step 6).

## Step 1 · The main screen

![Gemini main screen](../images/a1_gemini_01_home.png)

1. **New chat.**
2. **The main menu.**
   - **Library** collects everything Gemini made for you: images, documents, Canvas
     pages.
   - **Images** opens the image maker (Nano Banana 3, Google's image model).
   - **Scheduled** holds tasks that run by themselves at set times.
   - **Customize** sets how Gemini answers you.
   - **More** has the rest.
3. **Notebooks.** A notebook keeps sources and chats on one topic together, like a
   project folder. It works like NotebookLM, which Course A2 covers.
4. **Search your chats,** and hide the sidebar.
5. **Your account.** (Photo blurred.)
6. **Settings** (step 7).
7. **The message box.** Typing `@` here lets you call a connected app or a skill
   directly, for example `@Gmail`.
8. **+ button:** files and tools (step 2). The blue dot means something is new.
9. **Model picker.** "Auto" on the free plan (step 3).
10. **Microphone.** Speak instead of typing.
11. **Chat / Task.** The switch between the assistant and the agent (step 4).
12. **Get app.** Desktop and phone apps.
13. **Upgrade.** Paid plans (Google AI Plus, Pro, Ultra) unlock the model picker and
    higher limits.
14. **New chat,** as a shortcut.

## Step 2 · The + menu

![The + menu](../images/a1_gemini_02_plus.png)

1. **Upload files.** PDFs, images, spreadsheets, code, audio.
2. **Add from Drive.** Any file in your Google Drive, without downloading it first.
3. **More uploads** (next picture).
4. **Search Google.** Forces a web search. Gemini often searches anyway, but with
   this on it must.
5. **Create image.**
6. **More tools** (picture after next).

![More uploads](../images/a1_gemini_03_more_uploads.png)

1. **Google Photos.**
2. **Avatar.** A saved picture of you that image tools can use.
3. **Notebooks.** Use one of your notebooks as context.

![More tools](../images/a1_gemini_04_more_tools.png)

1. **Create video.** Locked on the free plan.
2. **Create music.**
3. **Canvas.** A side panel where Gemini writes a document or code that you can edit
   together, like Claude's artifacts.
4. **Deep research.** A long, multi-step research run that ends in a report with many
   sources. Course A2 compares it with ChatGPT's and Claude's versions.
5. **Guided learning.** A tutor mode that asks you questions instead of just giving
   answers.
6. **Personal Intelligence (Labs).** When on, Gemini may use your connected Google
   apps (Gmail, Photos, Calendar, Drive) to personalise answers. It was on by default
   here. Turn it off if you don't want your mail and photos in the context.

## Step 3 · The model picker

![The model picker](../images/a1_gemini_05_models.png)

1. **Auto.** "Adapts to your needs". The router chooses. This is the only choice on the
   free plan.
2. **Everyday help: Gemini 4 Hydrogen.** The fast model. Locked here.
3. **Deeper analysis: Gemini 4 Neon.** Locked here.
4. **Code & complex work: Gemini 4 Carbon.** The strongest. Locked here.

Routing is a real engineering pattern you will build yourself in Lesson C10: a cheap
step decides how much model each request needs, and that saves a lot of money at scale.
The cost for you as a user is that you don't know which model answered. Gemini tells
you afterwards in the thinking steps ("Used auto model selection").

## Step 4 · Task mode: Gemini as an agent

![Task mode](../images/a1_gemini_06_task.png)

1. **"Tag me in! What's next?"** You are in Task mode.
2. **"Describe a task."** Write a goal, not a question: "Every Monday, find new
   OpenNeuro EEG datasets with speech stimuli and add them to my sheet."
3. **The model.** Task mode shows the model it uses (Hydrogen here).
4. **The Chat / Task switch.**
5. **Example tasks.**

What Task mode can do, according to Google's help pages:

- browse websites, in your own Chrome or in a browser in Google's cloud;
- act in Gmail, Calendar, Docs, Sheets, Slides, Drive, Keep and Tasks, and in other
  connected apps;
- create PDFs, documents, spreadsheets and presentations;
- run on a schedule, and up to 15 tasks at the same time.

Before sending messages, deleting data, buying, submitting web forms or signing in to a
site, it **asks you first**. For passwords or payment details it hands the browser back
to you. It needs a personal account aged 18+, with Gemini History on, and it isn't
available in the EEA, the UK or Switzerland.

Google itself warns that Task mode is experimental and **vulnerable to prompt
injection**: a web page can contain hidden text that tries to give the agent new
orders. This is the same risk as Claude's Auto permission mode in Lesson A1.2.
Lesson C9 explains it and how to defend against it. Until then, don't give an agent
unattended tasks that touch money, email or private data.

## Step 5 · Ask the research question

![The prompt](../images/a1_gemini_07_prompt.png)

1. **The same prompt** as every A1 lesson, in **Chat** mode.
2. **Send.**
3. **Expand** the box for long prompts.

![Searching](../images/a1_gemini_08_searching.png)

1. **"Searching the web."** The model chose to search.
2. **The new chat** in the sidebar. Gemini renamed it to "OpenNeuro Speech Datasets".
3. **Stop.**
4. **"Gemini is AI and can make mistakes."**

![Connect your Google apps](../images/a1_gemini_09_connect_apps.png)

1. **An invitation to connect Gmail, Photos, Calendar and Drive.** It appeared while
   the answer was loading.
2. **Close.** I closed it. Connect apps only when a task needs them.

## Step 6 · Read the answer, and check it

![The answer](../images/a1_gemini_10_answer.png)

1. **The table.** It took about 15 seconds.
2. **Links** to each dataset page.
3. **The three-dots button** for this answer.
4. **Dataset citations.**

![Citations and follow-ups](../images/a1_gemini_11_citations.png)

1. **Formal dataset citations** with version numbers and DOIs, ready for a reference
   list. No other assistant in this course did this without being asked.
2. **Suggested follow-up questions.**
3. **Good / bad response, redo, copy, more.**
4. **Share** a link to the chat.
5. **More options** for the whole chat.

![The answer menu](../images/a1_gemini_12_more_menu.png)

1. **Branch in new chat.** Continues from this answer in a new chat and keeps the
   original.
2. **Listen.** Reads the answer aloud.
3. **Export to Docs.** Sends the answer to a Google Doc.
4. **Draft in Gmail.**
5. **Report legal issue.**
6. **Show thinking steps** (next picture).

![Thinking steps](../images/a1_gemini_13_thinking.png)

1. **The thinking-steps panel.**
2. **Three web searches.** That is the whole run: no page was opened directly, no code
   was run.
3. **The sources** of each search.
4. **"Used auto model selection."** The router decided which model answered.

**Now check it yourself.** I listed every dataset's files on GitHub
(`github.com/OpenNeuroDatasets/<id>`) and read the README and each recording's
`_eeg.json` file:

| Dataset | Gemini said | The dataset's own files show | Verdict |
|---|---|---|---|
| ds004408 | 19 participants; 20 audiobook segments; 512 Hz | 19 subjects, each with 20 EEG runs; `SamplingFrequency` 512 | correct |
| ds004718 | 52 participants; 4 sections of about 5 minutes; 20 yes/no questions | README says 52, but only **51** subjects have EEG files (`sub-HK031` has MRI only); the procedure details match the README | count wrong for EEG; details correct |
| ds006104 | 24 participants; phonemes, words and pseudowords; with TMS | 24 subjects (8 + 16 over two studies); TMS was applied during the task | correct, but is it a good fit? |

Every fact Gemini wrote is in the dataset's README. That is both its strength and its
limit. It got the details right, faster than the other two tools, and it added proper
citations. But it can't notice when the README disagrees with the data, because it
never looked at the data.

The third dataset raises a judgement question. Participants did listen to speech
sounds, but TMS pulses were applied to their motor cortex during the recording. In
Lesson A1.2, Claude found the same dataset and **left it out** for exactly that reason.
Gemini gave no warning. A tool can follow the words of your prompt and still miss what
you meant, so say your exclusion criteria out loud: *"no stimulation, no clinical
groups, healthy adults only"*.

### A second check: the follow-up question

I also clicked the suggested follow-up, *compare sampling rates, channel counts and
stimuli formats*, and checked that answer against the `_eeg.json` and `_channels.tsv`
files:

| Claim | Files | Verdict |
|---|---|---|
| ds004408: 512 Hz, 128 channels, BioSemi | 512 Hz and 128 channels. The README says BioSemi, but the JSON says "Brain Products" | correct; the dataset contradicts itself |
| ds004718: 1000 Hz, 64 channels, Neuroscan | 1000 Hz, 64 channels, Neuroscan cap | correct |
| ds006104: 2000 Hz, 61 channels, 83 in a few recordings | 2000 Hz; 53 recordings with 61 channels and 3 with 83 | correct, and a detail most people would miss |
| ds004718 annotation files `annotation/snts.txt`, `annotation/lppHK_word_information.txt`, `annotation/wav_acoustic.csv` | the files are in `sourcedata/annotation/`, and the word file is `lppHK_timing_word_information.xlsx` | partly wrong: one file name and the folder are wrong |

So for technical details that are written in the metadata, Gemini was excellent. Where
it had to guess a file path, it guessed wrong. If you write code from its answer, the
code will fail on that path.

## Step 7 · Settings and privacy

![Settings](../images/a1_gemini_14_settings.png)

1. **Usage limits.** How much you have left on your plan.
2. **Upgrade to Google AI Plus.**
3. **Personal Intelligence.** Which Google apps Gemini may use for personal answers.
4. **Gems.** Your own custom versions of Gemini, each with fixed instructions and
   files. For example: "EEG methods reviewer: always check reference, filter and
   epoch settings."
5. **Task settings.** Defaults for Task mode.
6. **Browser.** Which browser Task mode uses.
7. **Developer Mode.**
8. **Import memory to Gemini.** Bring your memory over from another assistant.
9. **Your public links.** Every chat you shared with a link. Check it now and then.

![More settings](../images/a1_gemini_15_settings2.png)

1. **Location.** Gemini uses your location for local answers.
2. **Gemini History.** The privacy page you should read first (next picture).

![Gemini History](../images/a1_gemini_16_history.png)

1. **History: On.** Your chats are saved, and you can continue them later.
2. **Auto-delete.** Chats older than 18 months are deleted. You can choose 3 or 36
   months, or keep them forever.
3. **"Help train generative AI models with chat content including text &
   attachments."** It was **ticked** on this account. That means Google may use these
   chats, including files you upload, to train its models.
4. **Audio and Gemini Live videos & screenshares.** Not ticked by default.

What Google's privacy page says:

- **A subset of chats is read by human reviewers.** Reviewed chats are disconnected
  from your account and kept **for up to three years**, even if you delete them. Google
  asks you not to enter anything you wouldn't want a reviewer to see.
- With History **off**, new chats still stay on Google's servers **for about two
  months**, to answer you and for safety.
- With training **off**, new chats are not used to train models, unless you send
  feedback (thumbs up or down).
- **Temporary chats** are not used for training, but are also kept for about two
  months.

For unpublished data or anything under an agreement: untick option 3 before you
upload, and remember that turning History off doesn't make a chat disappear at once.
University Workspace accounts often have different rules set by the institution, so
check them with your IT department.

## Every option, in one table

| Option | Where | Default (free) | When to change it |
|---|---|---|---|
| Model | model picker | Auto (only choice) | on a paid plan, Carbon for code and hard analysis |
| Chat / Task | under the box | Chat | Task for multi-step jobs in websites and Google apps |
| Search Google | + menu | Gemini decides | turn on for anything you will cite |
| Deep research | + → More tools | off | for a long report (Course A2) |
| Canvas | + → More tools | off | to write or edit a document or code together |
| Personal Intelligence | + → More tools, or Settings | on | off if you don't want mail and photos used |
| Gems | Settings | none | for a task you repeat often |
| Gemini History | Settings | on, 18-month auto-delete | shorter auto-delete, or off |
| Train on chat content | Gemini History | ticked here | untick for confidential or unpublished work |

## ChatGPT, Claude or Gemini for this task?

| | ChatGPT (A1.1) | Claude (A1.2) | Gemini (A1.3) |
|---|---|---|---|
| Time (roughly) | not timed | 1 to 2 minutes | about 15 seconds |
| Tools it used | web search | web search, page fetch, code | Google Search |
| Counts that match the EEG files | 1 of 3 | 2 of 3 (total for ds006434 right; one subgroup wrong) | 2 of 3 |
| Warned about problems | yes: sources disagree on counts | yes, in detail | no |
| Excluded unsuitable data | not asked | yes (TMS dataset) | no (included the TMS dataset) |
| Citations | source pills | chips + list of files read | formal dataset citations with DOIs |

No tool was perfect, and each was wrong in a different way. If you remember one thing
from Course A1, remember that. Lesson A6 builds on this table to decide which tool fits which job.

## Common mistakes

- **Using a university account** and wondering why features are missing.
- **Leaving "train on chat content" on** while uploading unpublished data.
- **Trusting file paths** an assistant writes from memory. Check them before you use
  them in code.
- **Leaving out your exclusion criteria.** Gemini included a TMS dataset because the
  prompt didn't say not to.
- **Running Task mode unattended** on anything involving money, email or private data.
- **Forgetting that Personal Intelligence is on.** Your Gmail and Photos may be part of
  the context.

## Exercises

1. Run the same prompt again, adding *"exclude datasets with brain stimulation or
   clinical groups"*. Does the third dataset change?
2. Open the thinking steps of your answer. How many searches did Gemini run? Which
   sites did it use?
3. Ask Gemini for MNE-BIDS code that loads one subject of ds004408. Run it (Course B
   sets up Python). Do the file paths work on the first try?
4. Make a Gem called "EEG dataset checker" whose instructions say: *"For every dataset,
   give the participant count from participants.tsv and say whether the README
   agrees."* Test it on ds004718. Can it do this without reading the files?
5. In Gemini History, find the setting that controls training. Write down what it is
   set to on your account, and decide whether to change it.

## Read more

1. Gemini Apps Help, [Gemini Apps Privacy Hub](https://support.google.com/gemini/answer/13594961?hl=en).
2. Gemini Apps Help, [Manage your tasks and workflows in Gemini Apps](https://support.google.com/gemini/answer/17094507).
3. Google Blog (17 November 2026), [How to use Tasks in Gemini](https://blog.google/innovation-and-ai/products/gemini-app/tasks-in-gemini-free-new-features/).
4. Gemini Apps Help, [Tips for creating custom Gems](https://support.google.com/gemini/answer/15235603?hl=en).
5. Moreira, J. P. C. et al. (2025). EEG dataset for speech decoding (ds006104).
   [doi:10.18112/openneuro.ds006104.v1.0.1](https://doi.org/10.18112/openneuro.ds006104.v1.0.1).

Next: [Lesson A1.4 · Microsoft Copilot, screen by screen](04-copilot.md).
