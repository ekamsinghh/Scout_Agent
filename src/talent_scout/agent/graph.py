
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from talent_scout.agent.nodes import (
    clarification_node,
    fetch_jobs_node,
    initialize_node,
)
from talent_scout.agent.state import ScoutState


def build_graph(checkpointer=None):
    builder = StateGraph(ScoutState)

    builder.add_node("initialize", initialize_node)
    builder.add_node("clarification", clarification_node)
    builder.add_node("fetch_jobs", fetch_jobs_node)

    builder.add_edge(START, "initialize")
    builder.add_edge("initialize", "clarification")
    builder.add_edge("clarification", "fetch_jobs")
    builder.add_edge("fetch_jobs", END)

    return builder.compile(
        checkpointer=checkpointer or InMemorySaver()
    )


graph = build_graph()
