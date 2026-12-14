"""Track D2: the common task with CrewAI, as a small crew of two role-playing agents.

CrewAI's vocabulary:
    Agent    a role, a goal and a backstory (all become the system prompt), plus tools and an LLM
    Task     a description and the expected output, assigned to one agent
    Crew     agents + tasks + a process: sequential (tasks in order, each sees the previous output)
             or hierarchical (a manager agent delegates)
Under the names, each agent runs the same tool loop as C2; the crew passes text from task to task (C6).

    python d2_crewai.py
"""
import os, sys, time
from pathlib import Path
os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")      # CrewAI sends anonymous usage telemetry by default
os.environ.setdefault("OTEL_SDK_DISABLED", "true")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "D0-framework-setup" / "code"))
import common

from crewai import LLM, Agent, Crew, Process, Task
from crewai.tools import tool

llm = LLM(model=f"openai/{common.MODEL}", base_url=common.BASE_URL, api_key=common.API_KEY, temperature=0)

analyst = Agent(role="Speech stimulus analyst",
                goal="Measure the stimuli exactly, using the tools, never guessing numbers",
                backstory="You prepare stimulus descriptions for EEG speech-tracking studies.",
                tools=[tool(common.list_stimuli), tool(common.word_stats)], llm=llm, max_iter=6, verbose=True)
writer = Agent(role="Methods writer",
               goal="Turn measurements into one precise sentence for a methods section",
               backstory="You write methods sections and never change a number you are given.",
               llm=llm, max_iter=2, verbose=True)

measure = Task(description=common.TASK, agent=analyst,
               expected_output="The stimulus file names, and for audio01 the word count and words per minute.")
write = Task(description="Write one methods-section sentence describing the audio01 stimulus with the numbers measured.",
             agent=writer, context=[measure], expected_output="One sentence containing the word count and speech rate.")

crew = Crew(agents=[analyst, writer], tasks=[measure, write], process=Process.sequential)

if __name__ == "__main__":
    t0 = time.time()
    out = crew.kickoff()
    print("\nANALYST:", out.tasks_output[0].raw)
    print("WRITER:", out.raw)
    print(f"correct (analyst): {common.check(out.tasks_output[0].raw)}   correct (writer): {common.check(out.raw)}   "
          f"tokens: {out.token_usage.total_tokens}   seconds: {time.time() - t0:.0f}")
