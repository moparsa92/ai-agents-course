"""Track D1: the common task with LangChain + LangGraph, written as an explicit graph.

The C2 loop, drawn as a graph:

    START -> model --(the reply has tool calls)--> tools -> model -> ... --(no tool calls)--> END

    python ../../D0-framework-setup/code/llm_server.py      (in another terminal; or set LLM_BASE_URL etc.)
    python d1_langgraph_agent.py
"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "D0-framework-setup" / "code"))
import common

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

# 1. tools: LangChain's @tool reads the signature and docstring, exactly like mini_agent's @tool did (C2.1)
tools = [tool(common.list_stimuli), tool(common.word_stats)]

# 2. the model: any OpenAI-compatible endpoint; bind_tools adds the tool schemas to every request
llm = ChatOpenAI(base_url=common.BASE_URL, api_key=common.API_KEY, model=common.MODEL, temperature=0)
llm_with_tools = llm.bind_tools(tools)


def call_model(state: MessagesState):
    """Graph node: send the whole message history to the model, append its reply to the state."""
    return {"messages": [llm_with_tools.invoke(state["messages"])]}


# 3. the graph: two nodes and a conditional edge. State = the list of messages (the agent's context, C3.1)
graph = StateGraph(MessagesState)
graph.add_node("model", call_model)
graph.add_node("tools", ToolNode(tools, handle_tool_errors=True))   # runs the tool calls; errors go back to the model as text
graph.add_edge(START, "model")
graph.add_conditional_edges("model", tools_condition)   # -> "tools" if there are tool calls, else END
graph.add_edge("tools", "model")
app = graph.compile()

if __name__ == "__main__":
    print(app.get_graph().draw_mermaid())                # the graph, as text you can paste into a Mermaid viewer
    t0 = time.time()
    result = app.invoke({"messages": [SystemMessage(common.SYSTEM), HumanMessage(common.TASK)]},
                        config={"recursion_limit": 12})   # the step limit (C2.3)
    for m in result["messages"]:
        calls = getattr(m, "tool_calls", None)
        print(f"[{m.type}] " + (f"tool calls: {[(c['name'], c['args']) for c in calls]}" if calls else str(m.content)[:300]))
    answer = result["messages"][-1].content
    print(f"\ncorrect: {common.check(answer)}   messages: {len(result['messages'])}   seconds: {time.time() - t0:.0f}")
