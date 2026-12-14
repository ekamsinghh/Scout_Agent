
import json
import uuid
from pathlib import Path

import streamlit as st
from langgraph.types import Command

from talent_scout.agent.graph import graph


st.set_page_config(
    page_title="Talent Market Scout",
    page_icon="🎯",
    layout="wide",
)

st.title("🎯 Talent Market Scout")
st.caption("Evidence-backed talent market research powered by LangGraph")

if "thread_id" not in st.session_state:
    st.session_state.thread_id = None

if "run_result" not in st.session_state:
    st.session_state.run_result = None

if "interrupt_data" not in st.session_state:
    st.session_state.interrupt_data = None

if "run_config" not in st.session_state:
    st.session_state.run_config = None


def show_report(result):
    report = result.get("report")

    if report is None:
        st.warning("The workflow finished without producing a report.")
        return

    data = report.model_dump(mode="json")

    st.success("Market research completed.")

    st.subheader("Executive Summary")
    st.write(data.get("summary") or data["analysis"].get("demand_summary"))

    analysis = data["analysis"]
    salary = analysis.get("salary_analysis") or {}

    col1, col2, col3 = st.columns(3)
    col1.metric("Postings analysed", analysis.get("total_jobs", 0))
    col2.metric("Unique employers", analysis.get("unique_companies", 0))
    col3.metric(
        "Salary disclosure",
        f"{salary.get('salary_disclosure_percentage', 0):.1f}%",
    )

    st.subheader("Top Skills")
    st.dataframe(analysis.get("top_skills", []), use_container_width=True)

    st.subheader("Evidence-backed Insights")
    for insight in data.get("insights", []):
        with st.expander(insight["finding"]):
            st.write(f"**Confidence:** {insight['confidence']}")
            st.write(f"**Evidence:** {insight['evidence_count']} postings")
            st.write(insight["rationale"])

    st.subheader("Hiring Recommendations")
    recommendations = data.get("recommendations")

    if recommendations:
        st.write(f"**Suggested title:** {recommendations['suggested_title']}")
        st.write(f"**Salary band:** {recommendations['salary_band']}")
        st.write("**Recommended skills:**")
        st.write(", ".join(recommendations["top_skills_for_job_description"]))

    st.subheader("Hiring Outlook")
    outlook = data.get("hiring_outlook")

    if outlook:
        st.write(f"**{outlook['classification']}**")
        st.write(outlook["reason"])

    st.subheader("Run Notes")
    notes = data.get("run_notes", {})
    st.write(f"Postings analysed: {notes.get('postings_analysed', 0)}")
    st.write("Questions asked:", notes.get("questions_asked", []))
    st.write("Clarification answers:", notes.get("clarification_answers", {}))
    st.write("Assumptions:", notes.get("assumptions", []))

    st.download_button(
        "Download report JSON",
        data=json.dumps(data, indent=2),
        file_name="talent_market_report.json",
        mime="application/json",
    )

    markdown_path = result.get("report_markdown_path")
    if markdown_path and Path(markdown_path).is_file():
        st.download_button(
            "Download report Markdown",
            data=Path(markdown_path).read_text(encoding="utf-8"),
            file_name="talent_market_report.md",
            mime="text/markdown",
        )


def get_interrupt_data(result):
    interrupts = result.get("__interrupt__", [])
    if not interrupts:
        return None

    interrupt_value = interrupts[0].value
    if isinstance(interrupt_value, dict):
        return interrupt_value

    return {"question": str(interrupt_value), "missing_fields": ["role", "location"]}


with st.form("search_form"):
    st.subheader("Define your hiring search")

    role = st.text_input("Job role", placeholder="e.g. Data Analyst")
    location = st.text_input("Location", placeholder="e.g. Bengaluru")

    experience_level = st.selectbox(
        "Experience level",
        ["Any", "Entry level", "Mid level", "Senior level"],
    )

    date_posted = st.selectbox(
        "Posting recency",
        ["7", "14", "30", "90"],
        index=2,
        format_func=lambda value: f"Last {value} days",
    )

    submitted = st.form_submit_button(
        "Start market research",
        type="primary",
    )

if submitted:
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.run_config = {
        "configurable": {"thread_id": st.session_state.thread_id}
    }
    st.session_state.run_result = None
    st.session_state.interrupt_data = None

    initial_state = {
        "role": role,
        "location": location,
        "experience_level": (
            None if experience_level == "Any" else experience_level
        ),
        "date_posted": date_posted,
        "results_per_page": 50,
    }

    with st.spinner("Searching and analysing job postings..."):
        result = graph.invoke(
            initial_state,
            config=st.session_state.run_config,
        )

    st.session_state.run_result = result
    st.session_state.interrupt_data = get_interrupt_data(result)

    st.rerun()


if st.session_state.interrupt_data:
    interrupt_data = st.session_state.interrupt_data
    missing_fields = interrupt_data.get("missing_fields", [])

    st.warning("The agent needs clarification before continuing.")
    st.write(interrupt_data.get("question", "Please provide the missing details."))

    with st.form("clarification_form"):
        answers = {}

        if "role" in missing_fields:
            answers["role"] = st.text_input("Job role")

        if "location" in missing_fields:
            answers["location"] = st.text_input("Location")

        resume = st.form_submit_button(
            "Submit clarification and resume",
            type="primary",
        )

    if resume:
        if any(not value.strip() for value in answers.values()):
            st.error("Please complete all requested fields.")
        else:
            with st.spinner("Resuming market research..."):
                result = graph.invoke(
                    Command(resume=answers),
                    config=st.session_state.run_config,
                )

            st.session_state.run_result = result
            st.session_state.interrupt_data = get_interrupt_data(result)
            st.rerun()


if (
    st.session_state.run_result
    and not st.session_state.interrupt_data
):
    result = st.session_state.run_result

    if result.get("status") == "failed":
        st.error("The research workflow failed.")
        st.write(result.get("errors", []))
    else:
        show_report(result)

        if result.get("errors"):
            st.warning("Some issues occurred during the run.")
            st.write(result["errors"])
