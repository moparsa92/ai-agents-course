# Lesson A1.1 · ChatGPT, screen by screen

*The screens below come from a **free** ChatGPT account in Chrome on Windows. ChatGPT
changes often, so if your screen looks a little different, look for the same words.*

## In plain words

ChatGPT is OpenAI's chat app. It looks like a chat window, but behind the window it is
the agent loop from [Lesson 0.1](../../00-start-here/lessons/01-what-is-an-agent.md).
When you switch on a tool such as **Web search**, the model can decide to search, read
the results, search again, and only then answer you. In this lesson you learn every
part of the screen, run one real research task, check the answer like a scientist, and
set up the privacy and memory settings properly.

**Good for:** quick questions, writing and editing, short web research with sources,
reading files you upload. **Not good for:** anything where a wrong number would hurt
you and you can't check it. Always check (see step 4 below).

## The diagram: what happens when you press send

![ChatGPT with web search](../figures/chatgpt-web-search-loop.png)

You typed one question, but OpenAI's servers ran several steps:

1. Your question was placed in a **context** together with text you never see. That
   text includes OpenAI's own system prompt, your custom instructions, and what ChatGPT
   remembers about you (its memory).
2. The model decided it needed facts, so it wrote **search queries**. It did not answer
   from memory.
3. The **search tool** ran those queries and fetched pages. That is the "Searching 6
   websites" line you see on the screen (screenshot 5).
4. The page text went **back into the context**, and the model decided again: search
   more, or answer.
5. It wrote the answer and attached a **citation** to each claim, pointing to the page
   it came from.

So ChatGPT with Web search is a real (small) agent. The tools are fixed by OpenAI, and
you choose which ones are switched on.

---

## Step 1 · The main screen

![ChatGPT main screen](../images/a1_chatgpt_01_home.png)

1. **New chat.** Starts an empty conversation. Do this when you change topic. The
   model sees the *whole* current chat every time, so old, unrelated messages take up
   space in the context and can confuse it.
2. **Images, Library, Plugins, Health, More.** These are extra areas. *Library* holds
   files you uploaded and images you made, so you can reuse them. *Plugins* connects
   ChatGPT to other services (for example Gmail or GitHub). *More* holds the rest,
   such as custom GPTs.
3. **Recents and Projects.** *Recents* is your chat history. A *Project* is a folder
   that keeps chats, files and instructions together for one piece of work. Every chat
   inside a project can use the project's files.
4. **Search chats, and hide sidebar.**
5. **+ (add).** Opens the tools menu. You will use this button more than any other for agent
   work, and Step 2 explains every item in it.
6. **The message box.** This is where you write your prompt. Press Enter to send and
   Shift+Enter for a new line.
7. **Think.** This switches on a *reasoning* mode. The model writes a long hidden chain
   of thinking before it answers. It is slower but better for maths, logic, code and
   multi-step questions. It is blue when on and grey when off. (Track B4 explains how
   reasoning models are trained.)
8. **Microphone.** Speak instead of typing (dictation). Your speech becomes text in
   the box.
9. **Voice mode.** A spoken conversation: you talk and it talks back.
10. **Upgrade.** Shows the paid plans.
11. **Temporary chat.** This opens a chat that is not saved in your history (Step 7).
12. **Your account.** Opens the menu with *Settings*, *Personalization* and *Log out*.
    It also shows your plan (here: Free).

## Step 2 · The + menu: tools you can give the model

Click **+** (number 5 above). The list scrolls, so there are two screenshots.

![The + menu, part 1](../images/a1_chatgpt_02_plus_menu.png)

1. **Add photos & files** (Ctrl+U). Upload a PDF, CSV, image, code file and so on. The
   file's text is put into the context, or the model reads it with a tool. Good for
   "summarise this paper" or "what is wrong in this table".
2. **Add from library.** Reuse a file you uploaded before.
3. **Create image.** Calls an image-generation model.
4. **Web search.** Lets the model search the internet and cite pages. Use it for
   anything recent or anything you need to verify. Without it, the model answers only
   from what it learned in training, which has a cut-off date.
5. **Work in a project.** Starts the chat inside one of your projects.
6. **Deep research.** This is the real long-running agent. It plans, runs many
   searches, reads dozens of pages for several minutes, and writes a long report with
   citations. Free accounts get only a few runs. Course A2 covers it in depth.
7. **Sketch.** Draw something and attach it.
8. **Thinking.** The same as the Think button.

![The + menu, part 2](../images/a1_chatgpt_03_plus_menu2.png)

9. **Finances** and 10. **Health.** These are special modes that connect to your
   financial or health data. Be careful: only connect accounts you really want an AI
   company to read.
11. **Gmail, GitHub (Connect).** These are **connectors**. After you connect one,
    ChatGPT can read (and sometimes act in) that service. This is the same idea as
    MCP in Course C5: a standard way to give a model new tools.
12. **Type to search plugins.** Find other connectors.

**What is missing on a free account:** *Agent mode*, where ChatGPT controls a browser
on its own servers to click, type and fill in forms, needs a paid plan. It is covered
in Course A4 with the other browser agents.

## Step 3 · Ask a real research question

Here we give ChatGPT a task that a researcher would really do: find open EEG datasets.

![Writing a prompt with Web search](../images/a1_chatgpt_04_websearch_prompt.png)

1. **The Web search chip.** This shows that the tool is switched on for this message.
2. **The prompt.** A good research prompt says *exactly* what you want back:

   > Find three open EEG datasets on OpenNeuro that were recorded while people
   > listened to speech. For each one, give the dataset ID, the number of
   > participants, the task, and a link. Put the result in a table and cite your
   > sources.

   It names the **source** (OpenNeuro), the **number** of items (three), the **fields**
   (ID, participants, task, link), the **format** (a table), and asks for
   **citations**. Each of these makes the answer easier to check.
3. **Think is off.** For a search-and-collect task you don't need reasoning mode.
4. **Send.**

![The agent working](../images/a1_chatgpt_05_searching.png)

1. ChatGPT gave the chat a **title** on its own.
2. **"Searching 6 websites".** This is the agent loop working: the model wrote queries
   and the search tool is fetching pages.
3. The chat now appears in **Recents**, with a spinner while it works.
4. **Stop.** Ends the run early if it is going in the wrong direction.

## Step 4 · Read the answer, and check it

![The answer table](../images/a1_chatgpt_06_answer_table.png)

1. **The table** with the fields we asked for.
2. **Links** to each dataset page.
3. **A citation pill.** It shows the site the claim came from, and "+1" means one more
   source.

![Sources and verification](../images/a1_chatgpt_07_sources.png)

1. **Sources and verification.** The model explains where each number came from.
2. **A note on counts.** The model noticed that different sources give different
   participant numbers. This is useful, but it is still the model's claim.

![Clicking a citation](../images/a1_chatgpt_08_citation.png)

1. **The citation card** shows the actual pages used: here the dataset's GitHub
   mirror and EEG Dash.
2. **The pill you clicked.**

**Now check it yourself.** I opened each dataset's files on GitHub
(`github.com/OpenNeuroDatasets/<id>`):

| Dataset | ChatGPT said | The dataset's own files show | Verdict |
|---|---|---|---|
| ds004408 | 19 participants, naturalistic English speech | "EEG responses to continuous naturalistic speech"; 19 rows in `participants.tsv`; 19 subject folders with EEG files | correct |
| ds004718 | 52 participants, Cantonese audiobook | the README and `participants.tsv` both say 52, but only **51** subject folders contain EEG files (`sub-HK031` has MRI only) | wrong for EEG: the usable number is 51 |
| ds005345 | 25 participants, multi-talker speech | the README says 25, but `participants.tsv` has **26** rows and 26 subject folders contain EEG files | off by one: ChatGPT repeated the README |

The answer looked good, and it even warned that sources disagree about counts. But
two of the three numbers only match the README text, not the data. You only find this
by opening the real files and counting. **A citation tells you where to look,
not that the claim is true.** For anything that goes into a paper, open the source.

**How I counted, so you can repeat it.** For each dataset I listed the subject folders
and kept only those with an `eeg/` folder inside. One trap caught me on the first try:
`participants.tsv` files often have no newline after the last row, so a quick
`wc -l` undercounts by one. Count rows with a tool that reads the table (pandas,
or `awk 'END{print NR-1}'`), and count the EEG files themselves.

## Step 5 · Memory and personalization

Open your account (number 12 in Step 1), then **Personalization**.

![Personalization: memory](../images/a1_chatgpt_09_personalization.png)

1. **Enable memory.** When this is on, ChatGPT saves facts about you from your chats
   and puts them into the context of future chats. That is why it can "remember" your
   field. Technically it is not the model remembering. The app stores notes and adds
   them to the context (Course C3 shows how to build this yourself).
2. **Memory summary → Manage.** See and delete what it has saved. Check this from time
   to time, because wrong memories cause wrong answers.
3. Memory can also be used to **personalise web searches**. If you don't want that,
   switch memory off.

![Style settings](../images/a1_chatgpt_10_style.png)

1. **Base style and tone.** The overall style of the replies.
2. **Warmth, Enthusiasm, Emoji.** Fine control of the tone. For scientific work, lower
   is usually better.
3. **Visual answers, Headers and lists.** Control the layout of the answers.

![Custom instructions and other settings](../images/a1_chatgpt_11_custom_and_tools.png)

1. **Custom instructions → Edit.** Text that is added to *every* chat (see below).
2. **Fast answers.** Lets ChatGPT answer simple questions quickly from general
   knowledge, without memory.
3. **Personalized suggestions** and **Reference record history.** More places where
   your past data is used.
4. **Web search.** Lets ChatGPT search *on its own* when it thinks it should, even if
   you didn't choose the Web search tool.
5. **ChatGPT Voice.** Turns voice mode on or off.

![Custom instructions editor](../images/a1_chatgpt_12_custom_instructions.png)

1. **The instructions box.** This text is sent with every message, much like a system
   prompt that you write yourself. Here is an example for a researcher:

   > I am a neuroscience PhD student working on EEG and speech. Be precise and
   > technical. Cite sources for factual claims and say when you are unsure. Prefer
   > Python (MNE) for code. No emoji.

2. **Nickname**, 3. **Occupation**, 4. **More about you.** Extra context about you.
5. **Cancel / Save.**

Custom instructions are your first taste of *prompt engineering*. Because they are
included in every chat, a few good lines change every answer you get.

## Step 6 · Data controls (privacy)

Account → Settings → **Data controls**.

![Data controls](../images/a1_chatgpt_13_data_controls.png)

1. **Shared links.** Every chat you shared with a link. Delete the links you no longer
   want public.
2. **Improve the model for everyone.** When this is **on**, OpenAI may use your chats
   to train future models. **Switch it off** if you work with unpublished data,
   patient data or anything confidential. Even better, don't paste such data at all.
3. **Archived chats / Archive all.** Hides chats from the sidebar, and you can bring
   them back later.
4. **Delete all chats.** Permanent, and it cannot be undone.
5. **Export data.** Download a copy of all your chats.

## Step 7 · Temporary chat

Click the icon at the top right (number 11 in Step 1).

![Temporary chat](../images/a1_chatgpt_14_temporary.png)

1. **Temporary chat.** It **won't appear in your history**, it does **not create new
   memories**, and OpenAI says it is **not used to train models** while it stays
   temporary. OpenAI may still keep a copy for up to 30 days for safety checks. Use it
   for one-off questions you don't want saved.
2. **The temporary chat icon** (click it again to leave).
3. **Personalized / Unpersonalized.** Choose this *before* your first message.
   *Personalized* may use your existing memories, custom instructions and plugins;
   *Unpersonalized* uses none of them. You can't change it after the chat starts.

---

## Every option, in one table

| Option | Where | Default (free) | When to change it |
|---|---|---|---|
| Think | message box | off | turn on for maths, logic, code and planning; leave off for simple lookups |
| Web search | + menu | off (but ChatGPT may search on its own) | turn on for anything recent, or anything you will cite |
| Deep research | + menu | off, limited runs | for a full literature-style report (Course A2) |
| Files | + menu | none | to ask about your own PDF, CSV or code |
| Memory | Personalization | on | turn off if you want each chat to start clean |
| Custom instructions | Personalization | empty | fill in once; it affects every chat |
| Improve the model | Data controls | on | turn off for confidential work |
| Temporary chat | top right | off | for chats you don't want in the history |

## Common mistakes

- **Trusting the table without opening the sources.** In our test, two of three counts did
  not match the dataset's own files.
- **One very long chat for everything.** The context fills up with old messages.
  Start a new chat for a new topic.
- **Pasting confidential data** with "Improve the model" on.
- **Forgetting about memory.** If ChatGPT keeps assuming something wrong about you,
  check Memory → Manage.
- **Asking for "the latest" without Web search.** Without search, the model's knowledge
  stops at its training cut-off.

## Exercises

1. Turn on Web search and ask for three open EEG datasets recorded during *reading*
   (not listening). Check every participant count against the dataset's
   `participants.tsv`. How many were exactly right?
2. Ask the same question twice in two new chats. Are the answers the same? Why not?
   (Hint: sampling in Course C1.)
3. Write your own custom instructions (5 lines at most) and compare one answer before
   and after.
4. Ask one hard statistics question with Think off and then with Think on. Compare
   the answers and the time taken.

## Read more

1. OpenAI Help Center, [Searching the web with ChatGPT](https://help.openai.com/en/articles/9237897-searching-the-web-with-chatgpt).
2. OpenAI Help Center, [Memory in ChatGPT](https://help.openai.com/en/articles/8590148-memory-in-chatgpt).
3. OpenAI Help Center, [Data controls in ChatGPT](https://help.openai.com/en/articles/7730893-data-controls-in-chatgpt).
4. OpenAI Help Center, [Temporary chat in ChatGPT](https://help.openai.com/en/articles/8914046-temporary-chat-in-chatgpt).
