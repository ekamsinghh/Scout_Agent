
from talent_scout.agent.graph import build_graph
from talent_scout.agent.nodes import initialize_node


def test_initialize_node():
    result = initialize_node(
        {
            "jobs": [],
            "errors": [],
        }
    )

    assert result["status"] == "initialized"
    assert result["jobs"] == []
    assert result["errors"] == []


def test_graph_invocation():
    app = build_graph()

    result = app.invoke(
        {
            "jobs": [],
            "errors": [],
        },
        config={"configurable": {"thread_id": "test-thread-1"}},
    )

    assert result["status"] == "initialized"
    assert result["jobs"] == []
    assert result["errors"] == []


def test_graph_compiles_with_checkpointer():
    app = build_graph()

    assert app.checkpointer is not None
