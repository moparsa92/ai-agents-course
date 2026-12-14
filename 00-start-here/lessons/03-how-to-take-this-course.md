# Lesson 0.3 · How to take this course

## 1. Accounts (Track A)

| Service | Free plan is enough for | Paid plan adds (check the current plans; these change often) |
|---|---|---|
| ChatGPT (chatgpt.com) | chat, files, basic search | agent mode, more Deep Research runs |
| Claude (claude.ai) | chat, files, Projects | Research, Claude in Chrome, Claude Code, higher limits |
| Gemini (gemini.google.com) | chat, Deep Research (limited) | higher limits, larger models |
| Cursor (cursor.com) | the editor and a limited number of agent requests | more agent requests and models |

Plans and limits change often, so each Track A lesson says which plan it used and on
what date. If a feature needs a paid plan, you can still follow the lesson with the
screenshots.

## 2. Python (Tracks B, C, D)

1. Install **Python 3.11 or newer** from [python.org](https://www.python.org/downloads/).
   On Windows, tick **"Add python.exe to PATH"** in the installer.
2. Install a code editor: [VS Code](https://code.visualstudio.com/) or
   [Cursor](https://cursor.com/), which you also use in Course A3.
3. Make one folder for the course and a *virtual environment* inside it. A virtual
   environment is a private set of Python packages for one project, so this course
   cannot break your other projects.

```bash
mkdir ai-agents-course && cd ai-agents-course
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install --upgrade pip
```

Each course has its own `requirements.txt` listing exactly which package versions it
was tested with.

## 3. API keys (Tracks C, D)

A chat subscription (ChatGPT Plus, Claude Pro) is **not** an API key. The API is a
separate service that bills per token. You need **one** of these:

| Provider | Where to get a key | Free option |
|---|---|---|
| Google Gemini | [aistudio.google.com](https://aistudio.google.com/) | yes, a free tier with rate limits |
| Anthropic Claude | [console.anthropic.com](https://console.anthropic.com/) | no, pay as you go |
| OpenAI | [platform.openai.com](https://platform.openai.com/) | no, pay as you go |

Keep the key in a file called `.env` in your course folder, and never in your code:

```
GEMINI_API_KEY=your-key-here
```

Add `.env` to your `.gitignore` file so it is never uploaded to GitHub. Bots scan
GitHub for leaked keys within minutes.

**Set a spending limit** in the provider's console before you start. Agent loops call
the model many times, and a bug can repeat a call hundreds of times. Every lab in this
series prints its token count and estimated cost when it finishes.

## 4. How to work through a lesson

1. Read "In plain words" and look at the diagram until you can explain it to someone
   else.
2. Read "How it works inside" slowly. This is the part that makes you different from
   someone who only uses the tools.
3. Do the hands-on part yourself. Don't just read it: type the code, and change one
   option at a time to see what it does.
4. Do the exercises before you look at the answers.

## 5. Versions

Agent tools change every few weeks. Each lesson gives the date it was tested and the
package versions it used. If a screen looks different for you, the idea is still the
same; check the "Read more" links for the current docs.
