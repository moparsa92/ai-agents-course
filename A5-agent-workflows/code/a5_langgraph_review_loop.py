r"""A5.4: the writer <-> reviewer loop of paper_pipeline.py, rebuilt as a LangGraph graph,
with a human approval step that pauses the graph and resumes it later.

    START -> write -> review --(problems, round < 3)--> write
                         \--(ok, or round == 3)--> approve (pauses for a person) -> END

What LangGraph adds over the plain Python in workflow.py:
  * the state is a typed dict that every node reads and updates (no globals);
  * the loop is an explicit edge you can draw and test;
  * a checkpointer saves the state after every node, so interrupt() can stop the run
    and Command(resume=...) can continue it, minutes or days later, even in another process.

    python ../../D0-framework-setup/code/llm_server.py &
    python a5_langgraph_review_loop.py               # needs: pip install langgraph langchain-openai
"""
import json, os, sys
from pathlib import Path
from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_pipeline import REVIEWER, WRITER, check_paragraph   # same briefs, same code checks
from workflow import parse_json

llm = ChatOpenAI(base_url=os.environ.get("LLM_BASE_URL", "http://127.0.0.1:8001/v1"),
                 api_key=os.environ.get("LLM_API_KEY", "local"), model=os.environ.get("LLM_MODEL", "local"),
                 temperature=0, max_tokens=320)
FACTS = json.loads((Path(__file__).parent / "out" / "7_facts.json").read_text())
FACTS_TEXT = json.dumps(FACTS, ensure_ascii=False)


class State(TypedDict):
    question: str
    draft: str
    problems: list[str]
    rounds: int
    approved: bool


def write(state: State) -> dict:
    msg = f"Facts:\n{FACTS_TEXT}\n\nQuestion the paragraph answers: {state['question']}"
    if state.get("problems"):
        msg += "\n\nA reviewer rejected your previous paragraph. Fix these problems:\n- " + "\n- ".join(state["problems"])
    reply = llm.invoke([SystemMessage(WRITER.brief), HumanMessage(msg)])
    return {"draft": reply.content.strip(), "rounds": state.get("rounds", 0) + 1}


def review(state: State) -> dict:
    problems = check_paragraph(state["draft"], FACTS)                 # code first
    reply = llm.invoke([SystemMessage(REVIEWER.brief), HumanMessage(f"Facts:\n{FACTS_TEXT}\n\nParagraph:\n{state['draft']}")])
    try:
        problems += [p for p in parse_json(reply.content).get("problems", []) if isinstance(p, str)]
    except (ValueError, AttributeError):
        pass
    print(f"round {state['rounds']}: {len(problems)} problem(s)")
    return {"problems": problems}


def after_review(state: State) -> str:
    return "approve" if not state["problems"] or state["rounds"] >= 3 else "write"


def approve(state: State) -> dict:
    answer = interrupt({"draft": state["draft"], "open_problems": state["problems"]})   # the graph stops here
    return {"approved": answer == "yes"}


g = StateGraph(State)
g.add_node("write", write)
g.add_node("review", review)
g.add_node("approve", approve)
g.add_edge(START, "write")
g.add_edge("write", "review")
g.add_conditional_edges("review", after_review, {"write": "write", "approve": "approve"})
g.add_edge("approve", END)
graph = g.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    (Path(__file__).parent / "out" / "a5_graph.mmd").write_text(graph.get_graph().draw_mermaid())
    cfg = {"configurable": {"thread_id": "review-1"}}
    question = ("In EEG studies that relate brain responses to the continuous speech envelope, how many "
                "participants do studies test, and in which populations?")
    result = graph.invoke({"question": question, "rounds": 0, "problems": []}, cfg)
    pause = result["__interrupt__"][0].value
    print("\nPAUSED for approval after", graph.get_state(cfg).values["rounds"], "round(s). Open problems:",
          pause["open_problems"] or "none", "\n\n" + pause["draft"])
    answer = "yes" if "--yes" in sys.argv else input("\nApprove? [yes/no] ")
    final = graph.invoke(Command(resume=answer), cfg)
    print("\napproved:", final["approved"], "| rounds:", final["rounds"])
