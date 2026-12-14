"""Figures for Track E: the same agent on three clouds, and MCP vs A2A.
    python make_e.py <course root>"""
import sys
sys.path.insert(0, sys.path[0])
from figlib import *
root = sys.argv[1]


def cloud(path, title, sub, c, cl, model, runtime, services, steps, note):
    s = S(1600, 860)
    s.t(60, 64, title, 30, 800, "#0f172a")
    s.t(60, 98, sub, 17, 400, "#475569")
    s.rect(60, 150, 400, 400, SLT_L, SLT, 2, 14)
    s.t(84, 190, "Your code", 20, 800, SLT)
    for j, l in enumerate(["agent loop (framework of choice)", "tools: list_stimuli, word_stats", "stimulus file shipped with it",
                           "no keys in the code"]):
        s.t(84, 236 + j * 40, l, 16, 400, "#1e293b")
    s.arrow("M460 350 H522")
    s.t(470, 336, "deploy", 14, 700, "#475569")
    s.rect(530, 150, 600, 400, cl, c, 2, 14)
    s.t(554, 190, runtime, 20, 800, c)
    for j, l in enumerate(services):
        s.rect(554, 214 + j * 52, 552, 42, "#ffffff", c, 1.2, 8)
        s.t(572, 241 + j * 52, l, 15.5, 400, "#1e293b")
    s.arrow("M1130 350 H1192")
    s.rect(1200, 150, 340, 400, VIO_L, VIO, 2, 14)
    s.t(1222, 190, "Models", 20, 800, VIO)
    for j, l in enumerate(model):
        s.t(1222, 236 + j * 38, l, 16, 400, "#1e293b")
    s.rect(60, 590, 1480, 240, "#ffffff", "#cbd5e1", 1.5, 14)
    s.t(84, 628, "Steps", 19, 800, "#0f172a")
    for j, l in enumerate(steps):
        s.t(84, 664 + j * 30, l, 15.5, 400, "#1e293b")
    s.t(84, 664 + len(steps) * 30 + 6, note, 15.5, 700, RED)
    s.save(path)


cloud(root + "/E1-aws-bedrock-agentcore/figures/aws", "An agent on AWS: Bedrock + AgentCore",
      "Bedrock is the model layer. AgentCore hosts the agent and provides what production needs around the loop.", AMB, AMB_L,
      ["Amazon Bedrock", "Claude, Nova, Llama, Mistral, ...", "Converse API (tool use)", "IAM, no API keys", "Guardrails",
       "Knowledge Bases"],
      "AgentCore",
      ["Runtime: POST /invocations, GET /ping, microVM per session", "Memory: semantic and episodic strategies",
       "Gateway: APIs and Lambdas as MCP tools", "Identity: the agent's own credentials",
       "Browser, Code Interpreter: sandboxes", "Observability (CloudWatch), Evaluations"],
      ["npm install -g @aws/agentcore   ·   agentcore create --template agent-python-strands",
       "agentcore dev   ·   agentcore build   ·   agentcore deploy   ·   agentcore invoke --runtime agent --payload '{...}'",
       "agentcore logs runtime   ·   agentcore traces runtime list"],
      "Clean up: agentcore remove all --yes, then agentcore deploy --yes")
cloud(root + "/E2-microsoft-foundry/figures/azure", "An agent on Azure: Microsoft Foundry Agent Service",
      "Prompt agents are declared and run by Foundry. Hosted agents are your code, run by Foundry.", BLUE, BLUE_L,
      ["Foundry model catalogue", "OpenAI, Claude, Llama,", "Mistral, DeepSeek, ...", "Entra ID, no API keys",
       "Responses API", "conversations"],
      "Foundry project",
      ["Prompt agent: model + instructions + tools, versioned", "Hosted agent: your code behind an agent endpoint",
       "Tools: web/file search, code interpreter, memory, MCP", "Function tools run in your process (the C2 loop)",
       "Guardrails incl. cross-prompt injection", "Tracing in Application Insights, evaluations"],
      ["pip install \"azure-ai-projects>=2.3.0\"   ·   az login   ·   project.agents.create_version(...)",
       "Hosted: azd ai agent init  ·  azd provision  ·  azd ai agent run  ·  azd deploy  ·  azd ai agent invoke",
       "Watch: azd ai agent monitor --follow"],
      "Clean up: azd down (or delete the resource group)")
cloud(root + "/E3-google-agent-platform/figures/google-cloud", "An agent on Google Cloud: Gemini Enterprise Agent Platform",
      "Write the agent with ADK, wrap it in AdkApp, deploy it to Agent Runtime.", GRN, GRN_L,
      ["Gemini models", "Model Garden: partner", "and open models", "Application Default", "Credentials, no keys"],
      "Agent Runtime",
      ["AdkApp: the ADK agent + session handling", "Sessions and Memory Bank", "Agent Identity, Agent Gateway",
       "Sandbox: code, computer use, shell", "Agent Registry and Agent Endpoint (A2A)", "Observability, Evaluation, Model Armor"],
      ["pip install \"google-cloud-aiplatform[agent_engines,adk]>=1.112\"   ·   gcloud auth application-default login",
       "client.agent_engines.create(agent=app, config={requirements, staging_bucket, extra_packages, identity_type})",
       "remote.async_stream_query(user_id=..., message=...)"],
      "Clean up: remote.delete(force=True)")

s = S(1600, 820)
s.t(60, 64, "MCP connects agents to tools. A2A connects agents to agents.", 30, 800, "#0f172a")
s.t(60, 98, "You call a tool. You delegate to an agent.", 17, 400, "#475569")
s.rect(60, 150, 420, 300, VIO_L, VIO, 2, 14)
s.t(84, 190, "Your agent (A2A client)", 19, 800, VIO)
for j, l in enumerate(["reads the Agent Card", "picks a skill", "sends a message → a task", "follows its states"]):
    s.t(84, 236 + j * 40, l, 16, 400, "#1e293b")
s.rect(640, 150, 420, 300, TEAL_L, TEAL, 2, 14)
s.t(664, 190, "Remote agent (A2A server)", 19, 800, TEAL)
for j, l in enumerate(["/.well-known/agent-card.json", "skills, interfaces, auth", "its own loop and model", "returns artifacts"]):
    s.t(664, 236 + j * 40, l, 16, 400, "#1e293b")
s.arrow("M480 270 H632")
s.t(500, 256, "A2A 1.0", 15, 700, VIO)
s.t(490, 300, "JSON-RPC, gRPC", 13.5, 400, "#475569")
s.t(490, 320, "or HTTP+JSON", 13.5, 400, "#475569")
s.rect(1180, 150, 360, 300, AMB_L, AMB, 2, 14)
s.t(1204, 190, "MCP servers", 19, 800, AMB)
for j, l in enumerate(["tools: word_stats, ...", "resources, prompts", "deterministic", "stdio or Streamable HTTP"]):
    s.t(1204, 236 + j * 40, l, 16, 400, "#1e293b")
s.arrow("M1060 270 H1172")
s.t(1080, 256, "MCP", 15, 700, AMB)
s.rect(60, 490, 1480, 300, "#ffffff", "#cbd5e1", 1.5, 14)
s.t(84, 530, "A2A task states", 19, 800, "#0f172a")
states = [("submitted", SLT), ("working", BLUE), ("completed", GRN), ("failed", RED), ("canceled", SLT), ("rejected", RED),
          ("input-required", AMB), ("auth-required", AMB)]
for i, (n, c) in enumerate(states):
    x = 84 + i * 180
    s.rect(x, 556, 166, 50, "#ffffff", c, 2, 25)
    s.t(x + 83, 588, n, 15, 700, c, "middle")
s.t(84, 650, "Terminal: completed, failed, canceled, rejected.  Interrupted (waiting for the caller): input-required, auth-required.", 15.5, 400, "#1e293b")
s.t(84, 686, "Message = a turn made of parts (text, file, data).  Artifact = an output made of parts.  Context = groups related tasks.", 15.5, 400, "#1e293b")
s.t(84, 722, "Long work: streaming updates, or push notifications to the caller's webhook.", 15.5, 400, "#1e293b")
s.t(84, 758, "A remote agent's output is untrusted content (C9): information, never instructions.", 15.5, 700, RED)
s.save(root + "/E4-connecting-agents/figures/protocols")
