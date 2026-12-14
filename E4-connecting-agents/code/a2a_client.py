"""Track E4: an A2A client. It knows nothing about the remote agent except its address.

    1. discovery   fetch /.well-known/agent-card.json and read the skills
    2. a task      send a message; receive the task with its status history and artifacts

    python a2a_client.py "What is the speech rate of audio01?"
"""
import asyncio, json, sys, time
import httpx
from google.protobuf.json_format import MessageToDict
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest

BASE = "http://127.0.0.1:9999"


def drop_keys(x, keys):
    """Remove fields such as wall-clock timestamps from what we print."""
    if isinstance(x, dict):
        return {k: drop_keys(v, keys) for k, v in x.items() if k not in keys}
    if isinstance(x, list):
        return [drop_keys(v, keys) for v in x]
    return x


async def main(question):
    async with httpx.AsyncClient(timeout=900) as http:
        card = await A2ACardResolver(httpx_client=http, base_url=BASE).get_agent_card()
    print(f"agent: {card.name} v{card.version}  -  {card.description}")
    for s in card.skills:
        print(f"  skill {s.id}: {s.description}")
    client = await create_client(agent=card, client_config=ClientConfig(streaming=True,
                                                                         httpx_client=httpx.AsyncClient(timeout=900)))
    t0 = time.time()
    async for event in client.send_message(SendMessageRequest(message=new_text_message(question, role=Role.ROLE_USER))):
        e = drop_keys(MessageToDict(event) if hasattr(event, "DESCRIPTOR") else event, {"timestamp"})  # protocol buffers
        print(f"[{time.time() - t0:5.1f} s] {json.dumps(e, default=str)[:400]}")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "For audio01: how many words, and what speech rate in words per minute?"))
