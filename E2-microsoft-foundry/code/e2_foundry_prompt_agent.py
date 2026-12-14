"""Track E2: the course task as a Microsoft Foundry PROMPT AGENT with function tools.

A prompt agent is defined declaratively (model + instructions + tools) and stored, versioned, in your
Foundry project. Its function tools run in YOUR code: Foundry returns a function_call, you run it and send
the output back. That is the C2 loop, with the agent definition and the conversation kept by Foundry.

Needs: an Azure subscription, a Foundry project with a deployed model, `az login`, and
    pip install "azure-ai-projects>=2.3.0" azure-identity python-dotenv
    FOUNDRY_PROJECT_ENDPOINT=https://<resource>.services.ai.azure.com/api/projects/<project>
    FOUNDRY_MODEL=<your model deployment name>
    python e2_foundry_prompt_agent.py
"""
import json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "D0-framework-setup" / "code"))
import common

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import FunctionTool, PromptAgentDefinition
from azure.identity import DefaultAzureCredential

TOOLS = {"list_stimuli": common.list_stimuli, "word_stats": common.word_stats}
schemas = [
    FunctionTool(name="list_stimuli", description=common.list_stimuli.__doc__, strict=True,
                 parameters={"type": "object", "properties": {}, "required": [], "additionalProperties": False}),
    FunctionTool(name="word_stats", description=common.word_stats.__doc__, strict=True,
                 parameters={"type": "object", "properties": {"stimulus": {"type": "string", "description": "TextGrid file name"}},
                             "required": ["stimulus"], "additionalProperties": False}),
]

project = AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=DefaultAzureCredential())
agent = project.agents.create_version(agent_name="speech-stimuli-assistant",
                                      definition=PromptAgentDefinition(model=os.environ["FOUNDRY_MODEL"],
                                                                       instructions=common.SYSTEM, tools=schemas))
print(f"agent {agent.name} version {agent.version}")

openai = project.get_openai_client(agent_name=agent.name)       # an OpenAI client bound to this agent
conversation = openai.conversations.create()                      # Foundry keeps the history
response = openai.responses.create(conversation=conversation.id, input=common.TASK)
for step in range(8):                                             # the step limit
    calls = [item for item in response.output if item.type == "function_call"]
    if not calls:
        break
    outputs = []
    for c in calls:
        try:
            out = TOOLS[c.name](**json.loads(c.arguments or "{}"))
        except Exception as e:                                    # errors go back as text, as in C2
            out = f"Error: {type(e).__name__}: {e}"
        print(f"  tool {c.name}({c.arguments}) -> {out[:120]}")
        outputs.append({"type": "function_call_output", "call_id": c.call_id, "output": out})
    response = openai.responses.create(conversation=conversation.id, input=outputs)

print("FINAL:", response.output_text)
print("correct:", common.check(response.output_text))
# Clean up when you are done: delete the agent version in the Foundry portal, or the whole resource group.
