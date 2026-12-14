
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from talent_scout.agent.nodes import (
    initialize_node,
    clarification_node,
    fetch_jobs_node,
    broaden_search_node,
    route_after_fetch,
)
from talent_scout.agent.state import ScoutState


def build_graph(checkpointer=None):
    builder = StateGraph(ScoutState)

    builder.add_node("initialize", initialize_node)
    builder.add_node("clarification", clarification_node)
    builder.add_node("fetch_jobs", fetch_jobs_node)
    builder.add_node("broaden_search", broaden_search_node)

    builder.add_edge(START, "initialize")
    builder.add_edge("initialize", "clarification")
    builder.add_edge("clarification", "fetch_jobs")

    builder.add_conditional_edges(
        "fetch_jobs",
        route_after_fetch,
        {
            "broaden": "broaden_search",
            "complete": END,
        },
    )

    builder.add_edge("broaden_search", "fetch_jobs")

    return builder.compile(
        checkpointer=checkpointer or InMemorySaver()
    )


graph = build_graph()
