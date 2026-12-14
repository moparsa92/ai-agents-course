# Lesson A1.2 · Claude, screen by screen

*The screens below come from a **Pro** Claude account in Chrome on Windows. Claude
changes often, so if your screen looks a little different, look for the same words.
Private items in my own sidebar are blurred in the screenshots; yours will show your
own chats and projects there.*

## In plain words

Claude is Anthropic's assistant. On the outside it is a chat box, like ChatGPT. On the
inside it is closer to a small worker with a computer: when a question needs it, Claude
searches the web, reads pages, and runs code in its own sandbox. Then it looks at what
came back and decides the next step. Chat and the old "Cowork" mode are now
one product, so you don't choose a mode first. You ask, and Claude picks the tools.

This lesson does three things. First, it walks through every part of the screen. Second,
it runs the same research task as Lesson A1.1 and opens the hidden steps so you can
watch the agent loop happen. Third, it checks the answer against the dataset files
themselves.

**Good for:** long documents and careful reading, writing, code, multi-step tasks where
the tool has to try, fail and try another way, and making files (documents, tables,
slides). **Not good for:** blind trust. Claude did careful work in our test and still
got two of its participant numbers wrong (step 5).

## The diagram: what Claude did with one question

![What Claude did with one question](../figures/claude-research-run.png)

This is not a made-up example. It is the real run from step 4, drawn from the activity
list Claude shows under its answer. Read it as eight turns of the agent loop from
[Lesson 0.1](../../00-start-here/lessons/01-what-is-an-agent.md):

1. **Web search.** The model wrote two search queries. The search tool ran them and
   sent the results back into the context.
2. **Read pages.** It fetched the OpenNeuro page and a Hugging Face page.
3. **Change of plan.** The OpenNeuro page came back almost empty, because that site
   builds its pages with JavaScript and a simple fetch only gets the empty frame. The
   model noticed this and decided to use the GitHub copies of the datasets instead.
4. **Two failures.** The GitHub page fetches failed. A simple script would stop here.
   An agent reads the failure as one more observation and picks another route.
5. **Run code.** Claude cloned the dataset file trees in its sandbox and counted the
   `sub-` folders itself. From here on, the number comes from
   the data, not from someone's web page.
6. **Search again** for a third dataset that fits better.
7. **Check.** It compared its own count with the number on EEGDash and found a
   difference (51 there, 52 subject folders in the dataset). It then trusted its own
   count. That was the wrong call: EEGDash was right (step 5 shows why).
8. **Answer.** A table, notes on the problems it found, citation chips and a source list.

So three kinds of tools were used: **web search**, **web fetch** and **code execution**.
Lesson C2 builds this same loop yourself in about 100 lines of Python.

## Step 1 · The main screen

![Claude main screen](../images/a1_claude_01_home.png)

1. **New.** Starts a fresh conversation with an empty context. Start a new chat for
   every new topic; long chats get slow and the model can mix up old and new details.
2. **The main menu.**
   - **Search** finds your old chats by words.
   - **Projects** are folders with their own files and instructions (step 6).
   - **Artifacts** lists the documents, tables, slides and small apps Claude made for
     you.
   - **Scheduled** holds tasks that run by themselves at set times, for example "every
     Monday, find new EEG papers on speech tracking".
   - **Plugins** adds skills and connectors (step 2).
   - **Claude Duet** is a separate app where Claude works in the background in your
     connected apps and messages you like a colleague (see "Read more").
   - **More** has the less used items.
3. **Pinned.** Projects and chats you pinned. (Mine are blurred.)
4. **Recents.** Your latest chats.
5. **Chat / Code switch.** The left icon is the normal assistant. The right icon
   (`</>`) opens Claude Code, the coding agent that Course A3 covers in full.
6. **Ghost icon: incognito chat.** Starts a chat that is not saved in your history and
   not used for memory (step 8).
7. **A notice.** Here, a reminder to check privacy settings. Don't ignore it; step 8
   says what to choose.
8. **The message box.** Type here. **Enter** sends, **Shift+Enter** makes a new line.
9. **+ button.** Adds files and tools (step 2).
10. **Microphone and voice.** The microphone turns speech into text in the box. The
    wave icon starts a spoken conversation.
11. **Project.** Puts this new chat inside one of your projects, so it gets that
    project's files and instructions.
12. **Model and effort.** Which model answers, and how hard it thinks (step 3).
13. **Permission mode** (step 3).
14. **Recent artifacts.** Your latest documents. (Blurred here because one of mine is my
    CV.)
15. **Your account and plan.** Click it for Settings, the plan, and help.

## Step 2 · The + menu: files, connectors and skills

![The + menu](../images/a1_claude_02_plus_menu.png)

1. **Upload** (Ctrl+U). PDFs, Word files, spreadsheets, images, code. Claude reads
   them as part of the context. For a big CSV it will usually load it with code instead
   of reading every line.
2. **Your artifacts.** Reuse something Claude made before, for example a table from
   last week's chat.
3. **Add from Google Drive.** Pick a file from your Drive. **Connect** asks you to sign
   in to Google once.
4. **Design system.** Colours, fonts and logos that Claude should use when it makes
   slides or designs.
5. **Plugins** (next screenshot).
6. **Devices.** Lets Claude work with files or apps on your own computer, after you
   approve it on that computer.
7. **Research.** Turns on the long, deep research mode. Claude then runs many searches
   that build on each other and writes a long report with sources. It needs web search
   to be on, and it uses up your limits faster. Course A2 is all about research agents.

![The plugins list](../images/a1_claude_03_plugins.png)

1. **Search plugins.**
2. **Connectors.** Links to other services (Gmail, Calendar, GitHub, Notion and many
   more). A connector gives Claude new **tools**: "search my mail", "read this issue".
   Technically, most connectors are MCP servers. Lesson C5 explains MCP from the
   inside, and you build your own.
3. **Skills.** A skill is a folder of instructions (and sometimes scripts) that Claude
   loads only when a task needs it, for example `skill-creator` or `deep-research`.
   It is a way to teach Claude a procedure once and reuse it.
4. **Add or manage plugins.** Install more.

**Rule:** connect only what the task needs. Every connector is one more door into your
data, and one more place where a web page could try to trick the model (Lesson C9,
prompt injection).

## Step 3 · Model, effort and permission mode

![Choosing the model](../images/a1_claude_04_models.png)

1. **Fable 5.2.** The largest model, for the hardest problems. On Pro it needs extra
   usage credits; it is included in Max and Ultra.
2. **Opus 5.5.** The default here. Strong for complex work and fine for everyday use.
3. **Sonnet 5.5.** Cheaper and faster, good for simpler tasks.
4. **Haiku 5.5.** The fastest and cheapest, for quick answers.
5. **Effort** (next screenshot).
6. **More models.** Older models, if you need to repeat an old result.
7. **The plan note.** Which plans include which models.
8. **The button** that opened this menu.

Why several models? Bigger models have more parameters (Course B1) and do better on
hard reasoning, but each answer costs more and takes longer. Choosing the smallest model
that does the job well is a real engineering skill, and companies ask about it
(Lesson C10, cost).

![Effort levels](../images/a1_claude_05_effort.png)

1. **What effort means.** More effort means Claude thinks longer before answering. It
   writes out more reasoning steps that you don't see in full. This gives more
   thorough answers, but takes longer and uses your limits faster.
2. **Low.** Simple questions, reformatting, short replies.
3. **Medium (recommended).** Most work.
4. **High.** Statistics, careful code, planning.
5. **Extra.**
6. **Max.** Uses four times the usage or more. Keep it for problems that really need it.

![Permission mode](../images/a1_claude_06_permission.png)

1. **Manual.** Claude asks you before it uses a new tool or opens a new site.
2. **Auto.** Claude goes ahead on its own and stops to ask only if something looks
   unsafe.
3. **The button.**

You can see an old idea from agent design in this small menu:
**human in the loop.** In Manual mode you approve each new action. In Auto mode you trust
the agent more and approve less. Start with Manual for anything that touches your email,
files or accounts. Switch to Auto when you understand what the task will do. Lesson C9
covers how real systems decide which actions need approval.

## Step 4 · Ask a real research question

![The prompt](../images/a1_claude_07_prompt.png)

1. **The prompt.** The same task as in every A1 lesson:
   > Find three open EEG datasets on OpenNeuro that were recorded while people
   > listened to speech. For each one, give the dataset ID, the number of
   > participants, the task, and a link. Put the result in a table and cite your
   > sources.

   Notice that the prompt says exactly which fields we want, and asks for sources.
   A clear request for the output format is half of a good prompt.
2. **Send.**

You don't need to switch on web search first. Claude decides by itself that the
question needs fresh facts.

![Claude working](../images/a1_claude_08_working.png)

1. **The chat title.** Claude names the chat for you. Click the `...` next to it to
   rename, star or delete it.
2. **Your message.**
3. **Claude's plan,** in one line, before it starts.
4. **The activity summary:** "Read 4 pages, searched the web, ran a command". This is
   the agent loop running. Click it to open the list.
5. **Stop.** Stops the run at once. Use it if you see Claude going the wrong way, then
   tell it what to change.
6. **Share.** Makes a link to the chat. Anyone with the link can read it, so check it
   for private data first.
7. **The new chat** already appears under Recents.

![The activity list](../images/a1_claude_09_activity.png)

1. **The timer** ("Reckoning 25s"). How long Claude has been working.
2. **Web searches.** The exact words it searched for. Click `>` to see the results.
3. **Pages read.**
4. **A note from Claude to itself.** It says why it is changing plan.
5. **Two failed fetches.** Red "Failed" is normal in agent work. What matters is
   what the agent does next.
6. **Code steps.** Each line is one command run in Claude's sandbox: fetching the
   metadata, checking branches, listing participants.
7. **Thinking** between steps.

For a scientist, this list matters more than anything else on the screen. It is your **audit
trail**: you can see where every number came from and which steps failed. When an answer
looks odd, open this list before anything else.

## Step 5 · Read the answer, and check it

![The answer](../images/a1_claude_10_answer.png)

1. **How the counts were made.** Claude says it counted the `sub-` folders in each
   dataset itself. This tells you how to check it.
2. **The table** with the four fields we asked for.
3. **A citation chip.** It shows the site that supports the sentence next to it.
4. **Links** to the dataset pages.

![A citation](../images/a1_claude_11_citation.png)

1. **The citation card,** with the title of the source page.
2. **The chip.** The arrow opens the page in a new tab.

![Notes and sources](../images/a1_claude_12_sources.png)

1. **Notes.** Claude explains two oddities it found and names a fourth dataset it left
   out on purpose (ds006104, because TMS was applied during recording). This is good
   scientific behaviour: it shows its exclusion criteria.
2. **Sources,** listing exactly which files it read for each dataset.
3. **Copy, read aloud, thumbs up, thumbs down, retry.** Thumbs feedback goes to
   Anthropic; the privacy setting in step 8 controls whether it may be used for
   training.
4. **A suggested next step.** Claude offers to turn the table into a spreadsheet.
5. **"Claude is AI and can make mistakes."** Take this seriously:

**Now check it yourself.** I cloned each dataset's file list from
`github.com/OpenNeuroDatasets/<id>` and read the README and `dataset_description.json`:

| Dataset | Claude said | The files show | Verdict |
|---|---|---|---|
| ds004408 | 19 participants, `listening`, audiobook "The Old Man and the Sea" | 19 rows in `participants.tsv`; README matches | correct |
| ds006434 | 66 in total over 3 experiments; 28 in Exp. 1, 25 in Exp. 2 | 66 `sub-` folders (28 + 24 + 14). The README says 25 for Exp. 2, but only **24** subject folders have Exp. 2 files | total correct; Claude repeated the README's 25 |
| ds004718 | 52 "(EEG files present for all 52)", `lppHK`, Cantonese "Little Prince", older adults | 52 subject folders, but only **51** contain EEG files (`sub-HK031` has MRI only) | wrong: Claude counted folders, not EEG files |

I learned more from this row than from the rest of the test. Claude did the right kind of work:
it counted from the data, noticed that two sources disagreed, and told you. But it
counted the wrong thing (subject folders instead of folders with EEG in them), so it
picked the wrong side of the disagreement. It also passed on one number from a README
without counting it.

So the same rule holds for every tool: **a citation tells you where to look, not that
the claim is true.** And when an agent says "I counted it myself", ask what exactly it
counted. If a number goes into a paper, count it yourself.

## Step 6 · Projects: a workspace for one study

A project is a folder with three things: **files** (papers, protocols, your analysis
plan), **instructions** ("I work on EEG speech tracking; always report effect sizes")
and its own **memory**. Every chat started inside the project sees all of them.

When a project holds more files than fit in the model's context window, Claude switches
to **RAG** on its own: instead of reading everything, it searches the project files and
reads only the relevant parts. You will see a "project knowledge search" tool call
when this happens. Lesson C3 explains RAG from the inside and you build one.

For a PhD student, one project per paper or per chapter works well. Put the
preregistration, the methods text and the key papers in the project, and every chat
starts already knowing the study.

## Step 7 · Memory

Claude can remember facts about you between chats. With memory on, it saves short
notes by topic as you talk (for example "uses EEGLAB and MNE"), and finds the
relevant notes when you start a new chat. You can also say "remember this". On Pro,
memory is on by default.

- Each **project** has its own memory, kept apart from other projects.
- **Search and reference chats** is a separate switch. With it on, Claude can search
  your old chats when you ask ("what did we decide about the filter settings?").
- Look at and edit what Claude remembers in **Settings → Your Claude** (older layout:
  **Settings → Memory**). Delete anything wrong; a wrong memory affects every answer.

## Step 8 · Privacy, and incognito chat

**Training setting.** On Free, Pro and Max accounts, you choose whether your chats may
be used to train future models. The switch is in **Settings → Privacy**. If it is on,
new chats are kept for up to five years. If it is off, they are kept for 30 days after
you delete them. Old chats you never open again are not used. Team, Enterprise and API
use are never used for training by default.

For unpublished data, patient data or anything under an agreement, **turn training
off**, and check what your university or company allows before you upload anything.

**Incognito chat** (the ghost icon, number 6 in step 1):

- not saved in your chat history;
- does not use your memory, and is not added to it;
- not used for training;
- still kept for 30 days for safety checks;
- in the new Claude, it can't make files or run code.

Use it for one-off questions you don't want in your history. Don't use it for real
analysis, because it can't run code.

## Every option, in one table

| Option | Where | Default (Pro) | When to change it |
|---|---|---|---|
| Model | under the message box | Opus 5.5 | Sonnet or Haiku for simple, fast work; Fable for the hardest problems |
| Effort | model menu | Medium | High for statistics, code and planning; Low for simple replies |
| Permission mode | under the message box | Auto here | Manual whenever connectors touch your mail, files or accounts |
| Research | + menu | off | for a long report with many sources (Course A2) |
| Upload | + menu | none | for your own PDFs, CSVs and code |
| Connectors | + → Plugins | none | connect only what the task needs |
| Skills | + → Plugins | a few built in | to reuse a procedure you do often |
| Project | under the message box | none | one per study, paper or chapter |
| Memory | Settings → Your Claude | on | turn off or edit if Claude keeps assuming wrong things |
| Training on your chats | Settings → Privacy | your choice | off for unpublished or confidential work |
| Incognito | ghost icon, top right | off | for one-off questions you don't want saved |

## ChatGPT or Claude for this task?

Both found three suitable datasets. ChatGPT answered faster and gave links. Claude took
longer, used code to count the participants itself, and reported the conflicts it found.
Both still got some numbers wrong. Claude's way of working is easier to check, because
the activity list shows what it counted. For research, that matters more than speed. Lesson A6
compares all the tools on the same task.

## Common mistakes

- **Not opening the activity list.** The steps tell you how much to trust the answer.
  A number from a counted file is stronger than a number from a web page.
- **Using Max effort for everything.** It eats your limits and is no better for simple
  work.
- **Leaving Auto mode on with many connectors.** One bad web page can try to steer an
  agent that can also read your mail. Use Manual until you trust the task.
- **One giant chat for a whole project.** Use a Project instead, with the files in it,
  and short chats inside it.
- **Uploading unpublished data with training on.**
- **Trusting a README.** In our test, the README itself was off by one.
- **Trusting "I checked it".** Claude checked, and still counted the wrong thing.

## Exercises

1. Run the same prompt with **Sonnet 5.5, Low effort**, then with **Opus 5.5, High
   effort**. Compare the time, the number of steps in the activity list, and the
   accuracy of the counts.
2. Switch to **Manual** permission mode and run the prompt again. How many times does
   Claude ask you before it acts? What does it ask about?
3. Ask Claude to "turn the table into a spreadsheet". Open the file. Are the numbers
   the same as in the chat?
4. Make a project for one of your own studies with two papers and a short instruction
   ("I study EEG responses to speech; always say which dataset version you used"). Ask
   the same question inside and outside the project and compare.
5. Open ds006434 yourself (`github.com/OpenNeuroDatasets/ds006434`). Count the subjects
   that have Experiment 2 files and compare with the 25 in the README. Then write one
   sentence for a methods section that reports the number you would actually use.

## Read more

1. Claude Help Center, [Use research on Claude](https://support.claude.com/en/articles/11088861-use-research-on-claude).
2. Claude Help Center, [Use Claude's chat search and memory](https://support.claude.com/en/articles/11817273-use-claude-s-chat-search-and-memory-to-build-on-previous-context).
3. Claude Help Center, [Use incognito chats](https://support.claude.com/en/articles/12260368-use-incognito-chats).
4. Claude Help Center, [RAG for projects](https://support.claude.com/en/articles/11473015-retrieval-augmented-generation-rag-for-projects).
5. Claude Help Center, [Claude Cowork and chat are one Claude](https://support.claude.com/en/articles/16761823-claude-cowork-and-chat-are-one-claude).
6. Claude Help Center, [Get started with Claude Duet](https://support.claude.com/en/articles/17631495).
7. Anthropic, [Updates to Consumer Terms and Privacy Policy](https://www.anthropic.com/news/updates-to-our-consumer-terms) (the training choice and data retention).
8. Stoll et al. (2025), dataset [ds006434 on OpenNeuro](https://openneuro.org/datasets/ds006434).
