# Lesson 0.2 · The words you need: a glossary of the field

You don't need to learn this page by heart. Read it once from top to bottom, because
the order follows the [AI agent stack](04-the-ai-agent-stack.md), from the basic ideas
to the model, then the agent, then production. After that, come back whenever a word
is unclear. The course code in brackets shows where each term is taught in depth.

**How to use it:** press Ctrl+F and search for the word.

---

## 1. Core ideas

| Term | Meaning |
|---|---|
| **Artificial intelligence (AI)** | Computer systems that do tasks we normally connect with intelligence, such as understanding language, recognising images or making decisions. |
| **Machine learning (ML)** | AI that learns its behaviour from examples (data) instead of being programmed rule by rule. [B1] |
| **Deep learning** | Machine learning with neural networks of many layers. [B1] |
| **Generative AI** | Models that create new content: text, images, audio, code. |
| **Language model (LM)** | A model that gives a probability for the next piece of text, given the text before it. [B4] |
| **Large language model (LLM)** | A language model with billions of parameters trained on a huge amount of text. [B4] |
| **Foundation model** | A large model trained on broad data that can be adapted to many tasks. LLMs are one kind. [B4] |
| **Multimodal model** | A model that takes in or produces more than one kind of data: text, images, audio or video. [C11] |
| **Agent** | A language model that uses tools in a loop until a goal is reached. [0.1] |
| **Agentic** | Describes a system where the model decides its own next steps. A system can be more or less agentic. [0.1] |
| **Autonomy** | How much an agent may do without asking a human. More autonomy means more speed and more risk. [C9] |
| **Environment** | Everything the agent can observe and act on: files, websites, APIs, a computer screen. [0.1] |
| **Workflow** | Model calls in a fixed order chosen by your code, not by the model. [0.1] |
| **Assistant / copilot** | An AI that helps a person who stays in control. "Copilot" is also a Microsoft and GitHub product name. [A1, A3] |

## 2. Neural networks and the maths underneath  [Track B]

| Term | Meaning |
|---|---|
| **Neuron (unit)** | The basic element of a neural network: it takes a weighted sum of its inputs, adds a bias, and applies an activation function. [B1] |
| **Weight** | A number that sets how strongly one input affects a neuron. Training changes the weights. [B1] |
| **Bias** | A number added to a neuron's weighted sum, which shifts its output. [B1] |
| **Parameters** | All the weights and biases of a model together. "8B" means about 8 billion parameters. [B1] |
| **Layer** | A group of neurons that all get the same input and pass their outputs on together. [B1] |
| **Input layer / output layer** | The first layer receives the data; the last layer gives the result. [B1] |
| **Hidden layer** | Any layer between the input and the output. It is "hidden" because you never set or see its values directly; the network learns what to represent there. [B1] |
| **Activation function** | A non-linear function applied to a neuron's sum (for example ReLU or GELU). Without it, many layers would act like one. [B1] |
| **Softmax** | A function that turns a list of scores into probabilities that add up to 1. LLMs use it to choose the next token. [B1, B3] |
| **Vector / matrix / tensor** | A list of numbers, a table of numbers, and a block of numbers with any number of dimensions. Neural networks are built from operations on them. [B1] |
| **Dot product** | Multiply two vectors element by element and add up the results. It measures how well the two vectors line up, and it is the core of attention. [B1, B3] |
| **Forward pass** | Running an input through the network to get an output. [B1] |
| **Loss function** | A number that says how wrong the output is. Training tries to make it small. For LLMs this is *cross-entropy* on the next token. [B1, B4] |
| **Gradient** | How much the loss changes when each parameter changes a little. It points in the direction that increases the loss. [B1] |
| **Backpropagation** | The algorithm that computes all gradients efficiently, layer by layer from the output back to the input. [B1] |
| **Gradient descent** | Repeatedly nudging each parameter against its gradient to reduce the loss. [B1] |
| **Optimizer (SGD, Adam, AdamW)** | The exact rule for how parameters are updated from gradients. AdamW is standard for LLMs. [B1, B4] |
| **Learning rate** | How big each update step is. Too large and training diverges; too small and it is slow. [B1] |
| **Epoch / batch** | An epoch is one pass through all the training data. A batch is the small group of examples used for one update. [B1] |
| **Overfitting** | Learning the training examples too exactly, so the model fails on new data. [B1] |
| **Regularisation / dropout** | Methods that reduce overfitting; dropout randomly switches off neurons during training. [B1] |
| **PyTorch** | The most used deep-learning library. Most open models and fine-tuning code use it. [B1, B6] |
| **NumPy** | The basic Python library for arrays. We build a network in it first so that nothing is hidden. [B1] |

## 3. Text as numbers  [B2]

| Term | Meaning |
|---|---|
| **Token** | The unit a model reads and writes: a word, part of a word, a symbol or a byte. In English, 100 tokens are about 75 words. Prices and limits are counted in tokens. |
| **Tokenizer** | The program that splits text into tokens and maps each one to an ID number. Every model family has its own. |
| **BPE (byte-pair encoding)** | The most common way to build a tokenizer: start from bytes and repeatedly merge the most frequent pairs. |
| **Vocabulary** | The fixed list of all tokens a model knows, usually 30,000–250,000. |
| **Embedding** | A vector that represents a token or a text. Training places similar meanings close together. |
| **Embedding dimension** | The length of the embedding vector, for example 768 or 4,096. |
| **Cosine similarity** | A measure of how close two vectors point in the same direction, from −1 to 1. Search and RAG use it. |
| **Positional encoding** | Extra information that tells the model where each token is in the sequence. *RoPE* (rotary position embedding) is the common modern method. |

## 4. The Transformer  [B3]

| Term | Meaning |
|---|---|
| **Transformer** | The network design behind almost every modern LLM, introduced in "Attention Is All You Need" (Vaswani et al., 2017). |
| **Attention** | Each token builds a weighted mix of the other tokens' information, with weights set by how relevant each one is. |
| **Self-attention** | Attention where a sequence attends to itself. |
| **Query, key, value (Q, K, V)** | Three vectors made from every token. A token's query is compared with all keys to get the weights, and those weights mix the values. |
| **Multi-head attention** | Several attention operations in parallel, each free to focus on a different kind of relation. |
| **Causal mask** | Stops a token from looking at tokens after it, so the model can only use the past when predicting the next token. |
| **Feed-forward network (MLP)** | The two-layer network inside every Transformer block, applied to each token separately. It holds much of the model's stored knowledge. |
| **Residual connection** | Adding a block's input to its output, so information and gradients flow through many layers easily. |
| **Layer normalisation (LayerNorm, RMSNorm)** | Rescaling the numbers inside the network to keep them in a stable range. |
| **Transformer block** | Attention, then feed-forward, each with normalisation and a residual connection. LLMs stack dozens of blocks. |
| **Decoder-only model** | A Transformer that only generates, one token at a time. GPT, Claude, Gemini and Llama work this way. |
| **Logits** | The raw scores for every token in the vocabulary before softmax. |
| **KV cache** | Saved keys and values from earlier tokens, so they are not recomputed for each new token. It makes generation fast but uses memory that grows with the context length. |
| **Mixture of experts (MoE)** | A model with many feed-forward "experts" where only a few run for each token. This gives many parameters at a lower compute cost. |
| **Context window (context length)** | The largest number of tokens the model can handle at once, including its own output. |

## 5. How models are trained  [B4, B6]

| Term | Meaning |
|---|---|
| **Pretraining** | The first and largest stage: next-token prediction on trillions of tokens of text and code. |
| **Base model** | The model straight after pretraining. It continues text but doesn't follow instructions well. |
| **Fine-tuning** | Further training of a pretrained model on a smaller, focused dataset. |
| **Supervised fine-tuning (SFT) / instruction tuning** | Fine-tuning on example prompts paired with good answers, which teaches the model to follow instructions. |
| **RLHF** | Reinforcement learning from human feedback: people rank answers, a *reward model* learns their preferences, and the LLM is trained to score well. |
| **Reward model** | A model that scores how good an answer is. |
| **DPO** | Direct preference optimisation: learns from preferred/rejected answer pairs without a separate reward model. |
| **RLVR** | Reinforcement learning with verifiable rewards: the reward comes from an automatic check (do the tests pass? is the maths answer right?). This is how modern reasoning models are trained. |
| **GRPO** | Group relative policy optimisation: an RL method that compares several answers to the same prompt. It was made popular by DeepSeek. |
| **Constitutional AI** | Anthropic's method of training a model to follow a written set of principles, partly using AI feedback. |
| **Reasoning model** | A model trained to produce a long chain of thinking before the final answer. |
| **Chain of thought (CoT)** | Step-by-step reasoning written out before the answer. |
| **Distillation** | Training a small model to copy a larger model's outputs. |
| **LoRA / QLoRA** | Low-rank adaptation: fine-tune by training small added matrices instead of all weights. QLoRA does this on a quantized model, so it fits on one GPU. |
| **PEFT** | Parameter-efficient fine-tuning: the family of methods like LoRA. |
| **Synthetic data** | Training data generated by a model. |
| **Training cut-off** | The date after which the model saw no data. It knows nothing later unless a tool gives it to the model. |
| **Open-weight model** | A model whose weights you can download and run. Its licence may still restrict use, so it is not always "open source". |
| **Closed model** | A model you can only use through its maker's API. |

## 6. Running models (inference and serving)  [C1, C10, B6]

| Term | Meaning |
|---|---|
| **Inference** | Using a trained model to produce outputs. |
| **API** | A way for programs to talk to a service, here by sending JSON over HTTPS and getting a response. |
| **API key** | A secret string that identifies you to a paid API. Keep it in a `.env` file and never in code or chat. |
| **SDK** | A library that wraps an API in a programming language, for example the `anthropic` or `openai` Python packages. |
| **Endpoint** | The URL you send requests to. |
| **Streaming** | Receiving the answer token by token as it is generated, instead of all at the end. |
| **Rate limit** | The maximum number of requests or tokens you may use per minute. |
| **Latency / time to first token (TTFT)** | How long a response takes, and how long until the first token arrives. |
| **Throughput** | How many tokens per second a system produces, across all users. |
| **Input / output tokens** | Tokens you send and tokens the model writes. They are priced separately, and output usually costs more. |
| **Prompt caching** | Re-using the computation for a repeated prompt prefix (such as a long system prompt), which makes it cheaper and faster. |
| **Batch API** | Sending many requests to be processed later, at a lower price. |
| **Quantization** | Storing weights with fewer bits (8, 4 or fewer), so the model uses less memory, with a small loss of quality. |
| **GGUF** | The file format for quantized models used by llama.cpp and Ollama. |
| **Inference engine** | Software that runs a model efficiently, such as vLLM, SGLang or llama.cpp. |
| **PagedAttention** | vLLM's method of storing the KV cache in pages, like computer memory, so many requests fit at once. |
| **Model router / gateway** | A layer that sends each request to a chosen model or provider, for example LiteLLM or OpenRouter. |
| **GPU / TPU** | The chips that run models. GPUs come mainly from NVIDIA; TPUs are Google's own. [0.4] |

## 7. Talking to a model: prompts and context  [C1, C3]

| Term | Meaning |
|---|---|
| **Prompt** | All the text you give the model. |
| **System prompt** | Instructions from whoever built the app: role, rules, style and tools. It is given more weight than user messages. |
| **User / assistant messages** | The turns of the conversation, from the person and from the model. |
| **Prompt engineering** | Writing prompts that reliably give the output you need. |
| **Context engineering** | Choosing *everything* that goes into the context window at each step: instructions, tool results, memory and retrieved documents. It is the core skill of agent building. |
| **Zero-shot / few-shot** | Asking with no examples, or with a few worked examples in the prompt. |
| **In-context learning** | A model doing a new task correctly from examples in the prompt, without any training. |
| **Temperature** | Controls randomness. 0 is near-deterministic; higher values give more varied output. |
| **Top-p (nucleus sampling)** | Sample only from the smallest set of tokens whose probabilities add up to p. |
| **Top-k** | Sample only from the k most likely tokens. |
| **Max tokens** | The maximum length of the model's answer. |
| **Stop sequence** | A string that ends the generation when the model writes it. |
| **Seed** | A number that makes sampling repeatable, where the API supports it. |
| **Structured output** | Forcing the answer into an exact format, usually JSON that follows a JSON Schema. |
| **JSON Schema** | A standard way to describe the shape of JSON data: fields, types, which are required. Tool inputs are described with it. |
| **Hallucination** | A fluent, confident answer that is false. |
| **Grounding** | Tying the answer to given sources (documents, search results), so it can be checked. |
| **Citation** | A link from a claim to the source it came from. |
| **Context rot** | Quality drops as the context gets very long and full of irrelevant text. |
| **Compaction / summarisation** | Shortening old parts of the context into a summary, so a long task fits. |

## 8. Tools and protocols  [C2, C5, C7]

| Term | Meaning |
|---|---|
| **Tool** | A function the agent can ask to run, described by a name, a description and an input schema. |
| **Function calling / tool use** | The model's ability to write a structured tool request. Your code runs it. |
| **Tool call** | One structured request: which tool, and with which inputs. |
| **Tool result (observation)** | What the tool returned, given back to the model. |
| **tool_choice** | An API setting: let the model decide (`auto`), force some tool (`any`/`required`), force one named tool, or allow none. |
| **Parallel tool calls** | Several tool calls in one model turn, run at the same time. |
| **Stop reason** | Why the model stopped writing: finished (`end_turn`), wants a tool (`tool_use`), or hit the length limit (`max_tokens`). |
| **MCP (Model Context Protocol)** | The open standard for connecting agents to tools and data. A server is written once and works with many agents. |
| **MCP server / client / host** | The *server* offers tools, resources and prompts. The *client* connects to one server. The *host* is the app (Claude, Cursor, your agent) that runs the clients. |
| **MCP tools / resources / prompts** | The three things an MCP server can offer: actions, readable data, and ready-made prompt templates. |
| **Transport (stdio, Streamable HTTP)** | How MCP messages travel: through a local process's input and output, or over the network. |
| **JSON-RPC** | The simple request/response message format that MCP uses. |
| **A2A (Agent2Agent)** | The open standard for agents to discover each other and exchange tasks. |
| **Agent card** | An A2A agent's public description: what it can do, and how to reach it. |
| **Connector / plugin / integration** | Product names for giving an assistant access to another service (Gmail, GitHub, Drive). Many are built on MCP now. |
| **Code interpreter / code execution** | A tool that runs code written by the model and returns the output. |
| **Sandbox** | An isolated environment where agent code runs safely. |
| **Computer use** | The model controls a computer through screenshots, mouse and keyboard. |
| **Browser agent** | An agent that navigates and acts on web pages. |
| **Playwright** | A library for controlling a browser from code. |
| **Webhook** | A URL that a service calls when something happens, used to start agents automatically. |

## 9. Memory and retrieval  [C3]

| Term | Meaning |
|---|---|
| **Short-term memory** | What is in the current context window. |
| **Long-term memory** | Information saved outside the context and brought back later. |
| **Episodic / semantic / procedural memory** | Memory of past events, of facts, and of how to do things. These terms come from cognitive science and are now used for agents. |
| **RAG (retrieval-augmented generation)** | Find relevant text first, then answer from it. |
| **Chunking** | Splitting documents into pieces small enough to embed and retrieve. |
| **Vector database (vector store)** | A database that stores embeddings and finds the nearest ones to a query. |
| **Approximate nearest neighbour (ANN) / HNSW** | Fast search methods that find *almost* the closest vectors. HNSW is the most common index. |
| **Keyword search / BM25** | Classic search by matching words. BM25 is the standard scoring formula. |
| **Hybrid search** | Combining vector search and keyword search. |
| **Reranker** | A model that re-orders retrieved results by relevance, used after a fast first search. |
| **Agentic RAG** | The agent decides itself when, what and where to search, and searches again if needed. |
| **GraphRAG / knowledge graph** | Storing facts as entities and relations, and retrieving along those links. |
| **Text-to-SQL** | An agent that writes database queries from a question in normal language. [C12] |

## 10. Agent designs  [B5, C4, C6]

| Term | Meaning |
|---|---|
| **Agent loop** | Model decides, tool runs, result goes back, repeat. |
| **ReAct** | Reason + Act: the model writes a short thought, takes an action, reads the observation, and repeats (Yao et al., 2023). |
| **Plan-and-execute** | Make a plan first, then carry it out step by step, updating the plan if needed. |
| **Reflection / self-critique** | The model reviews its own output and fixes problems. |
| **Reflexion** | A method where the agent writes lessons from failed attempts into memory and tries again (Shinn et al., 2023). |
| **Tree of thoughts / tree search** | Exploring several possible next steps and choosing the best path. |
| **Routing** | Sending a request to the right specialised prompt, model or agent. |
| **Prompt chaining** | A workflow where one call's output becomes the next call's input. |
| **Orchestrator–worker** | One agent splits the task and hands parts to worker agents, then combines the results. |
| **Evaluator–optimizer** | One model produces an answer and another judges it, in a loop, until it is good enough. |
| **Multi-agent system** | Several agents with different roles working on one goal. |
| **Handoff** | One agent passes the conversation to another, more suitable agent. |
| **Subagent** | An agent started by another agent for a sub-task, with its own clean context. |
| **Supervisor** | An agent that directs other agents. |
| **Human in the loop (HITL)** | A person must approve certain steps before the agent continues. |
| **Checkpoint** | A saved copy of an agent's state, so it can pause, resume or go back. |
| **State** | Everything an agent run must remember between steps: messages, variables, plan. |
| **Graph (in LangGraph)** | Agent steps as nodes, connected by edges that may depend on conditions. |
| **Durable execution** | Running long agent tasks so that they survive crashes and restarts. |
| **Harness** | The code around the model that runs the loop, the tools, and the context management. Claude Code is a harness. |

## 11. Evaluation  [C8]

| Term | Meaning |
|---|---|
| **Evaluation (eval)** | Measuring how well a model or agent does on a defined set of tasks. |
| **Eval set / test set** | The fixed tasks you measure on. It must not be used for tuning, or the scores lie. |
| **Ground truth** | The known correct answer for a task. |
| **Benchmark** | A public eval set with a scoring rule, used to compare systems. |
| **Success rate** | The share of tasks completed correctly. |
| **pass@k** | The chance that *at least one* of k attempts succeeds. It rewards trying many times. |
| **pass^k** | The chance that *all* k attempts succeed. It measures reliability, which is what users feel. |
| **Trajectory evaluation** | Judging the path an agent took (tools, order, efficiency), not only its final answer. |
| **LLM-as-judge** | Using a model to grade outputs. It must be checked against human grades. |
| **Rubric** | Written grading criteria, given to human or LLM judges. |
| **Inter-rater agreement (Cohen's kappa)** | A statistic for how much two graders agree beyond chance. It is used to check an LLM judge against humans. |
| **Confidence interval** | A range that likely contains the true score. A small eval set gives a wide interval. |
| **Regression test** | A test that checks a change didn't break something that worked before. |
| **Red-teaming** | Deliberately attacking a system to find failures before others do. |
| **Contamination** | When benchmark tasks leaked into training data, so scores look better than real ability. |
| **SWE-bench Verified, τ²-bench, GAIA, OSWorld, BrowseComp, WebArena, Terminal-Bench** | Well-known agent benchmarks for coding, customer-service tool use, general assistance, computer use, hard web browsing, web tasks, and command-line tasks. [0.4, C8] |

## 12. Production and observability  [C10]

| Term | Meaning |
|---|---|
| **Trace / span** | A trace is the record of one agent run. A span is one step inside it (one model call or tool call). |
| **Observability** | Being able to see what a system did and why, from its traces, logs and metrics. |
| **OpenTelemetry (OTel)** | The open standard for traces and metrics. It has agreed fields for LLM calls. |
| **Logging / metrics** | Saved event messages, and numbers tracked over time (latency, cost, errors). |
| **Retry / exponential backoff** | Trying a failed call again, waiting longer each time. |
| **Idempotency** | An action that gives the same result if run twice, so retries are safe. |
| **Queue** | A list of waiting jobs, so work can be spread out and survive failures. |
| **Async (asynchronous) code** | Code that can wait for many slow calls at once instead of one by one. |
| **FastAPI** | A Python framework for building web APIs, often used to serve agents. |
| **Docker / container** | A package that holds an app and everything it needs, so it runs the same everywhere. |
| **Kubernetes** | A system for running and scaling many containers. |
| **CI/CD** | Continuous integration and deployment: tests and releases that run automatically on every change. |
| **Cost per task** | The total model and tool cost for one completed task. It is the key business number for an agent. |
| **Fallback model** | A second model used when the first fails or is too slow. |

## 13. Safety, security and governance  [C9]

| Term | Meaning |
|---|---|
| **Prompt injection** | Text from outside (a web page, an email, a file) that contains instructions trying to take control of the agent. It is the number one agent risk. |
| **Direct / indirect prompt injection** | Direct: the user writes the attack. Indirect: the attack hides in content the agent reads. |
| **Jailbreak** | A prompt that tricks a model into ignoring its safety rules. |
| **Data exfiltration** | An attack that makes the agent send private data somewhere it shouldn't. |
| **Least privilege** | Give the agent only the tools and permissions it needs, and nothing more. |
| **Guardrail** | A check on inputs or outputs that blocks unsafe, off-topic or private content. |
| **Excessive agency** | An agent with more power or autonomy than its task needs. It is a named risk in the OWASP lists. |
| **PII** | Personally identifiable information: names, emails, health records. It must be protected. |
| **Alignment** | Making a model's behaviour match human intentions and values. |
| **Model card / system card** | A document from a model's maker describing its abilities, limits and safety tests. |
| **OWASP Top 10 for LLM / Agentic Applications** | The security community's lists of the main risks for LLM apps and for agents. |
| **NIST AI RMF** | The US framework for managing AI risk. |
| **EU AI Act** | The European Union's law on AI, with duties based on risk level. |
| **ISO/IEC 42001** | The international standard for an AI management system. |
| **Audit log** | A permanent record of what the agent did, for accountability. |

## 14. Cloud and enterprise  [Track E, A8]

| Term | Meaning |
|---|---|
| **Cloud provider** | A company that rents computing: AWS (Amazon), Azure (Microsoft), Google Cloud. |
| **Amazon Bedrock / AgentCore** | AWS's model hub, and its managed services for running agents. [E1] |
| **Microsoft Foundry / Copilot Studio** | Microsoft's AI platform (formerly Azure AI Foundry), and its low-code tool for building agents. [E2] |
| **Vertex AI / Gemini Enterprise Agent Platform** | Google Cloud's AI platform and its agent platform. [E3] |
| **IAM (identity and access management)** | The cloud system that controls who and what may access which resources. Agents need their own identities. [E1–E3] |
| **VPC** | A private network inside a cloud, which keeps traffic away from the public internet. [E1–E3] |
| **Serverless** | Running code without managing servers; you pay per use. [C10, E1] |
| **SLA** | A service-level agreement: a promise about availability and speed. [C10] |
| **Data residency** | Rules about the country or region where data may be stored and processed. [C9, E1–E3] |
| **Low-code / no-code** | Building apps or agents with visual tools instead of programming, for example n8n, Zapier or Copilot Studio. [A5, D7] |
| **RPA** | Robotic process automation: older, rule-based software bots. AI agents are now replacing or extending it. [A5] |

---

The names of products, models, frameworks and databases are not repeated here. They
are all placed and explained, layer by layer, in
[Lesson 0.4 · The AI agent stack](04-the-ai-agent-stack.md).
