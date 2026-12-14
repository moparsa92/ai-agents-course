# Start here · How this series is organised

This series teaches AI agents from the ground up, for someone who has never built
one. I wrote it the way I wanted to learn it as a scientist. Every word is defined the
first time it is used, every option is explained, and every claim points to a paper or
to the official documentation. By the end you should be able to use the agent tools
well, explain what happens inside them, and build and test your own agents.

![Roadmap](figures/roadmap.png)

## The order, and why

0. **Start here.** These short lessons give you the words and the one picture
   (the agent loop) that everything else builds on. Don't skip them.
1. **Track A: Use AI agents.** Before you build something, use the best existing ones.
   This track takes each popular agent tool apart screen by screen, with numbered
   screenshots. It does real tasks with each tool and ends with a guide to which tool
   fits which job. If you only want to use agents, this track alone is enough.
2. **Track B: How agents work inside.** This is the science. It starts from a single
   artificial neuron and goes up through hidden layers, embeddings and the Transformer,
   to how a language model is trained and how it learns to use tools. You build a tiny
   network and a tiny Transformer yourself in NumPy, so nothing stays a black box.
3. **Track C: Build agents from scratch.** Here you use only the raw model API and plain
   Python, with no framework. You write the agent loop yourself, then add memory,
   planning, protocols, several agents working together, evaluation, safety and
   deployment. After this track a framework is no longer magic, because you know what
   it does for you.
4. **Track D: Agent frameworks.** These are the twelve frameworks companies use, one
   full course each. Every framework course builds the **same example agent**, so you
   can compare them fairly.
5. **Track E: Deploy and connect agents.** This track covers the cloud platforms
   companies run agents on (AWS, Microsoft, Google), and how to connect agents built in
   different frameworks through MCP and A2A.
6. **Specialisation S: Speech, audio and the brain.** Once the core tracks are done,
   this part ties agents to my own field. It shows how a machine turns sound into numbers, what each layer of
   wav2vec 2.0, HuBERT and Whisper learns, how audio LLMs and voice agents work, and why
   the layers of speech models line up with the hierarchy of the human auditory cortex.
   It covers decoding speech from EEG, MEG and ECoG, and ends with an agent that runs a
   speech-tracking analysis on open EEG data while you check every step.
7. **Final project.** This is a speech-neuroscience research agent. It finds and reads
   papers and speech EEG datasets, runs a real speech-tracking analysis in a safe sandbox,
   and writes a report. You also evaluate
   it and review its safety the way a company would.

## The lessons in this part

1. [What an AI agent is](lessons/01-what-is-an-agent.md): the agent loop, with one real
   example followed message by message
2. [The words you need](lessons/02-words-you-need.md): a glossary of over 200 terms, in the order of the stack
   that the rest of the series uses
3. [How to take this course](lessons/03-how-to-take-this-course.md): accounts, costs,
   installing Python, and how every lesson is built
4. [The AI agent stack](lessons/04-the-ai-agent-stack.md): one map of the whole field,
   layer by layer, from GPUs to cloud platforms, with every name placed on it
5. [What companies ask for](what-companies-ask-for.md): job-posting skills mapped to
   the lessons that teach them

Every track ends with a **hands-on test**: tasks, questions and a separate answer key.

## What each lesson looks like

1. **In plain words.** What the thing is and why it exists.
2. **A diagram.** Every tool, agent and model part gets its own figure.
3. **How it works inside.** What the model really receives and sends back, step by step.
4. **Every option, in a table.** What each setting does, its default value, when to
   change it, and what goes wrong if you set it badly.
5. **Hands-on.** Screenshots with numbered boxes (Track A), or code you run (Tracks B
   to D). Every number on a screenshot is explained under it.
6. **Common mistakes.** What usually goes wrong, and how to see it.
7. **Exercises**, with answers at the end of the course.
8. **Read more.** The original papers and the official docs.

## What you need

- A computer with a web browser, and free accounts for ChatGPT, Claude and Gemini.
  Some features need a paid plan, and each lesson says when.
- From Track B on: Python 3.11 or newer and a code editor (I use VS Code or Cursor).
- From Track C on: an API key for at least one model provider. Google's Gemini API has
  a free tier, so you can follow the whole series without paying anything.

Lesson 3 explains each of these step by step.
