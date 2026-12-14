
from types import SimpleNamespace
from unittest.mock import Mock

from talent_scout.agent import graph as graph_module


def test_run_scout_uses_configured_concurrency(monkeypatch):
    mock_graph = Mock()
    mock_graph.invoke.return_value = {"status": "completed"}

    monkeypatch.setattr(graph_module, "graph", mock_graph)
    monkeypatch.setattr(
        graph_module,
        "get_settings",
        lambda: SimpleNamespace(max_batch_concurrency=3),
    )

    input_state = {"role": "Python Developer"}
    config = {
        "configurable": {
            "thread_id": "test-thread"
        }
    }

    result = graph_module.run_scout(input_state, config)

    assert result == {"status": "completed"}

    mock_graph.invoke.assert_called_once_with(
        input_state,
        config={
            "configurable": {
                "thread_id": "test-thread"
            },
            "max_concurrency": 3,
        },
    )


def test_run_scout_uses_default_config(monkeypatch):
    mock_graph = Mock()
    mock_graph.invoke.return_value = {"status": "completed"}

    monkeypatch.setattr(graph_module, "graph", mock_graph)
    monkeypatch.setattr(
        graph_module,
        "get_settings",
        lambda: SimpleNamespace(max_batch_concurrency=5),
    )

    graph_module.run_scout({"role": "Python Developer"})

    mock_graph.invoke.assert_called_once_with(
        {"role": "Python Developer"},
        config={"max_concurrency": 5},
    )
