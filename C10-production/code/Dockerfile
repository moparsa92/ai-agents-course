# Build from the course root so the shared harness (C2) and TextGrid reader (C4) are included:
#   docker build -f C10-production/code/Dockerfile -t speech-agent .
#   docker run -p 8000:8000 -e AGENT_MODEL=claude -e ANTHROPIC_API_KEY speech-agent
# The data folder is mounted at run time, never baked into the image:
#   -v /path/to/ds004408:/data -e SPEECH_DATA=/data
FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir fastapi uvicorn pydantic anthropic
COPY C2-agent-loop/code/mini_agent.py C2-agent-loop/code/
COPY C4-planning-and-reasoning/code/tg.py C4-planning-and-reasoning/code/
COPY C10-production/code/agent_service.py C10-production/code/
RUN useradd --create-home agent && mkdir -p /state && chown agent /state
USER agent
ENV AGENT_MODEL=claude AGENT_DB=/state/jobs.db SPEECH_DATA=/data
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz')"
CMD ["uvicorn", "agent_service:app", "--app-dir", "C10-production/code", "--host", "0.0.0.0", "--port", "8000"]
