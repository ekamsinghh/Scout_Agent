
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from talent_scout.agent.nodes import initialize_node
from talent_scout.agent.state import ScoutState


def build_graph(checkpointer=None):
    """Build and compile the Talent Market Scout graph."""

    builder = StateGraph(ScoutState)

    builder.add_node("initialize", initialize_node)

    builder.add_edge(START, "initialize")
    builder.add_edge("initialize", END)

    return builder.compile(
        checkpointer=checkpointer or InMemorySaver()
    )


graph = build_graph()
