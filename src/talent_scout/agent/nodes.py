
from talent_scout.agent.state import ScoutState


def initialize_node(state: ScoutState) -> dict:
    """Initialize the market research workflow."""

    return {
        "jobs": state.get("jobs", []),
        "errors": state.get("errors", []),
        "status": "initialized",
    }
