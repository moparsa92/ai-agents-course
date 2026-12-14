import os

from strands.models.bedrock import BedrockModel


def load_model():
    """Bedrock in the cloud (IAM credentials, no key in the code).
    For local development without AWS, set LLM_BASE_URL to any OpenAI-compatible server
    (for example Track D0's llm_server.py) and the same agent runs on that model instead."""
    if os.getenv("LLM_BASE_URL"):
        from strands.models.openai import OpenAIModel
        return OpenAIModel(client_args={"base_url": os.environ["LLM_BASE_URL"], "api_key": os.getenv("LLM_API_KEY", "local")},
                           model_id=os.getenv("LLM_MODEL", "local"), params={"temperature": 0})
    return BedrockModel(model_id="global.anthropic.claude-sonnet-5-5")
