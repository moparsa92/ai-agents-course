"""Track E3: the D6 ADK agent deployed to Agent Runtime on Google Cloud's Gemini Enterprise Agent Platform.

    local    wrap the agent in AdkApp and run it in-process (in-memory sessions)
    deploy   upload it as an Agent Runtime resource (managed sessions, scaling, identity)
    query    call the deployed agent
    delete   remove it (do this!)

Needs: a Google Cloud project with billing, the aiplatform and storage APIs enabled, the roles
Agent Platform User and Storage Admin, a staging bucket, and
    pip install --upgrade "google-cloud-aiplatform[agent_engines,adk]>=1.112"
    gcloud auth application-default login
    export GOOGLE_CLOUD_PROJECT=<project> GOOGLE_CLOUD_LOCATION=us-central1 STAGING_BUCKET=gs://<bucket>
    python e3_agent_runtime.py local|deploy|query <resource name>|delete <resource name>

Run it from this folder. The tool is written inside this file (not imported from common.py) because the
deployed agent runs on Google's machines, where only what you ship exists: the stimuli/ folder is shipped
with extra_packages and lands in the agent's working directory.
"""
import asyncio, json, os, statistics, sys
from pathlib import Path

import vertexai
from google.adk.agents import Agent
from vertexai import agent_engines



def word_stats() -> str:
    """Word statistics for the audio01 stimulus: word count, distinct words, mean word duration, pause time,
    total duration and speech rate in words per minute. Pause labels are not counted as words."""
    import re
    text = Path("stimuli/audio01.TextGrid").read_text(encoding="utf-8")      # relative to the working directory
    block = [b for b in re.split(r"\n\s*item \[\d+\]:", text)[1:] if 'name = "words"' in b][0]
    tier = [(float(a), float(b), t) for a, b, t in re.findall(r'xmin = ([\d.]+)\s*\n\s*xmax = ([\d.]+)\s*\n\s*text = "(.*)"', block)]
    pauses = {"sp", "sil", ""}
    words = [(a, b, t) for a, b, t in tier if t.strip().lower() not in pauses]
    total = tier[-1][1] - tier[0][0]
    return json.dumps({"words": len(words), "mean_word_ms": round(1000 * statistics.mean(b - a for a, b, _ in words), 1),
                       "total_seconds": round(total, 2), "words_per_minute": round(len(words) / total * 60, 2)})


agent = Agent(model="gemini-3.5-flash", name="speech_stimuli_assistant",
              instruction="You answer questions about the audio01 speech stimulus. Use the tool; never guess numbers.",
              tools=[word_stats])
app = agent_engines.AdkApp(agent=agent)
TASK = "How many words does audio01 have, and what is its speech rate in words per minute?"


async def stream(target):
    async for event in target.async_stream_query(user_id="student-1", message=TASK):
        print(event)


if __name__ == "__main__":
    client = vertexai.Client(project=os.environ["GOOGLE_CLOUD_PROJECT"], location=os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1"))
    cmd = sys.argv[1] if len(sys.argv) > 1 else "local"
    if cmd == "local":
        asyncio.run(stream(app))
    elif cmd == "deploy":
        from vertexai import types
        remote = client.agent_engines.create(agent=app, config={
            "requirements": ["google-cloud-aiplatform[agent_engines,adk]"],
            "staging_bucket": os.environ["STAGING_BUCKET"],
            "extra_packages": ["stimuli"],
            "identity_type": types.IdentityType.AGENT_IDENTITY})
        print("deployed:", remote.api_resource.name)
    elif cmd == "query":
        asyncio.run(stream(client.agent_engines.get(name=sys.argv[2])))
    elif cmd == "delete":
        client.agent_engines.get(name=sys.argv[2]).delete(force=True)
        print("deleted")
