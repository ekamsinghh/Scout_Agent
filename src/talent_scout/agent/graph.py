from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

from talent_scout.agent.nodes import (
    aggregate_batches_node,
    analyze_batch_node,
    broaden_search_node,
    clarification_node,
    enrich_market_analysis_node,
    export_report_node,
    fetch_jobs_node,
    generate_report_node,
    initialize_node,
    prepare_batches_node,
    route_after_aggregation,
    route_after_fetch,
)
from talent_scout.agent.state import ScoutState
from talent_scout.config.settings import get_settings


def dispatch_batch_workers(state: ScoutState):
    """Fan out one Send task for every batch."""

    batches = state.get("batches", [])

    if not batches:
        return "empty"

    return [
        Send(
            "analyze_batch",
            {
                "batch_id": batch_id,
                "batch_jobs": batch,
            },
        )
        for batch_id, batch in enumerate(batches)
    ]


def build_graph(checkpointer=None):
    builder = StateGraph(ScoutState)

    builder.add_node("initialize", initialize_node)
    builder.add_node("clarification", clarification_node)
    builder.add_node("fetch_jobs", fetch_jobs_node)
    builder.add_node("broaden_search", broaden_search_node)
    builder.add_node("export_report", export_report_node)
    builder.add_node("prepare_batches", prepare_batches_node)
    builder.add_node("analyze_batch", analyze_batch_node)
    builder.add_node("aggregate_batches", aggregate_batches_node)
    builder.add_node("generate_report", generate_report_node)
    builder.add_node(
        "enrich_market_analysis",
        enrich_market_analysis_node,
    )

    builder.add_edge(START, "initialize")
    builder.add_edge("initialize", "clarification")
    builder.add_edge("clarification", "fetch_jobs")

    builder.add_conditional_edges(
        "fetch_jobs",
        route_after_fetch,
        {
            "broaden": "broaden_search",
            "prepare": "prepare_batches",
            "complete": END,
        },
    )

    builder.add_edge("broaden_search", "fetch_jobs")

    builder.add_conditional_edges(
        "prepare_batches",
        dispatch_batch_workers,
        {
            "empty": "aggregate_batches",
        },
    )

    builder.add_edge("analyze_batch", "aggregate_batches")

    builder.add_conditional_edges(
        "aggregate_batches",
        route_after_aggregation,
        {
            "generate_report": "enrich_market_analysis",
            "complete": END,
        },
    )
    builder.add_edge("enrich_market_analysis", "generate_report")
    builder.add_edge("generate_report", "export_report")
    builder.add_edge("export_report", END)

    return builder.compile(checkpointer=checkpointer or InMemorySaver())


def run_scout(input_state: dict, config: dict | None = None):
    """
    Run the Talent Market Scout workflow with configurable concurrency.
    """

    settings = get_settings()

    run_config = dict(config or {})
    run_config["max_concurrency"] = settings.max_batch_concurrency

    return graph.invoke(input_state, config=run_config)


graph = build_graph()
