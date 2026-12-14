from types import SimpleNamespace
from unittest.mock import Mock

from talent_scout.agent import nodes
from talent_scout.schemas.analysis import (
    MarketAnalysis,
    MarketNarrative,
    SalaryAnalysis,
    SkillDemand,
)


def make_analysis():
    return MarketAnalysis(
        total_jobs=10,
        unique_companies=5,
        salary_analysis=SalaryAnalysis(
            sample_size=10,
            records_with_salary=5,
            average=1200000,
        ),
        top_skills=[
            SkillDemand(
                skill="python",
                count=8,
                percentage=80,
            )
        ],
    )


def test_openai_analysis_success(monkeypatch):
    analysis = make_analysis()
    narrative = MarketNarrative(
        demand_summary="Python demand is strong in this sample.",
        market_insights=["Python appears in 80% of postings."],
    )

    structured_model = Mock()
    structured_model.invoke.return_value = narrative

    llm = Mock()
    llm.with_structured_output.return_value = structured_model

    monkeypatch.setattr(nodes, "ChatOpenAI", Mock(return_value=llm))
    monkeypatch.setattr(
        nodes,
        "get_settings",
        lambda: SimpleNamespace(
            openai_api_key="test-key",
            openai_model="gpt-4.1-mini",
        ),
    )

    result = nodes.enrich_market_analysis_node(
        {
            "market_analysis": analysis,
            "request": SimpleNamespace(
                role="Python Developer",
                location="Bengaluru",
            ),
        }
    )

    assert result["llm_status"] == "completed"
    assert result["market_analysis"].demand_summary == narrative.demand_summary
    assert result["market_analysis"].market_insights == narrative.market_insights


def test_openai_analysis_skips_without_key(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "get_settings",
        lambda: SimpleNamespace(
            openai_api_key="",
            openai_model="gpt-4.1-mini",
        ),
    )

    result = nodes.enrich_market_analysis_node(
        {
            "market_analysis": make_analysis(),
        }
    )

    assert result["llm_status"] == "skipped"


def test_openai_failure_preserves_python_analysis(monkeypatch):
    analysis = make_analysis()

    llm = Mock()
    llm.with_structured_output.side_effect = RuntimeError("API unavailable")

    monkeypatch.setattr(nodes, "ChatOpenAI", Mock(return_value=llm))
    monkeypatch.setattr(
        nodes,
        "get_settings",
        lambda: SimpleNamespace(
            openai_api_key="test-key",
            openai_model="gpt-4.1-mini",
        ),
    )

    result = nodes.enrich_market_analysis_node(
        {
            "market_analysis": analysis,
        }
    )

    assert result["llm_status"] == "failed"
    assert result["llm_error"] == "API unavailable"
    assert "market_analysis" not in result
