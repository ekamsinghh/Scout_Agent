
# Talent Market Scout

**An AI-powered, human-in-the-loop talent market research agent built with LangGraph, LangChain, Python, and Streamlit.**

Talent Market Scout transforms hiring requests into evidence-backed talent market briefs using real job postings from the Adzuna API. It analyzes hiring demand, salary information, employer activity, and in-demand skills to help recruiters make informed hiring decisions.

---

## Key Features

- **Human-in-the-loop clarification:** Uses LangGraph `interrupt()` and `Command(resume=...)` to request missing information and resume the same workflow.
- **Live job search:** Retrieves job postings through the Adzuna API using a LangChain `@tool`.
- **Intelligent search broadening:** Retries searches with relaxed criteria when the initial result volume is insufficient, with a maximum of two retries.
- **Duplicate removal:** Deduplicates job postings using job identifiers.
- **Parallel analysis:** Uses LangGraph `Send` to distribute job batches for concurrent processing.
- **Salary analytics:** Normalizes annual, monthly, and hourly salaries into annualized figures and calculates median, average, minimum, maximum, and middle 50% salary ranges.
- **Skill demand analysis:** Identifies frequently requested skills, consolidates aliases, and counts each skill at most once per posting.
- **Employer analysis:** Identifies leading employers and measures employer concentration in the retrieved sample.
- **Structured reports:** Uses Pydantic models to produce consistent, validated market reports.
- **Graceful fallback:** Retains deterministic analysis and report generation when optional LLM enrichment is unavailable.
- **Report exports:** Generates JSON and Markdown reports.
- **Streamlit interface:** Provides an interactive interface for submitting requests, answering clarification questions, and viewing reports.

---

## Architecture

The application uses a LangGraph `StateGraph` to coordinate the workflow.

```text
                 User Hiring Request
                         |
                         v
                  Initialize State
                         |
                         v
              Human-in-the-Loop Check
                         |
                 Missing Information?
                    /          \
                  Yes           No
                   |             |
                   v             |
             interrupt()         |
                   |             |
             User Clarification  |
                   |             |
             Command(resume)     |
                   |             |
                    \            /
                         |
                         v
                 Adzuna Job Search
                  (LangChain Tool)
                         |
                         v
                 Deduplicate Jobs
                         |
                         v
                Check Result Volume
                    /         \
             Insufficient    Sufficient
                  |              |
                  v              |
             Broaden Search      |
             (Max 2 Retries)     |
                  |              |
                  +--------------+
                         |
                         v
                  Prepare Batches
                         |
                         v
              Parallel Batch Analysis
                  (LangGraph Send)
                         |
                         v
                Aggregate Statistics
                         |
                         v
              LLM Narrative Enrichment
                  (With Fallback)
                         |
                         v
                Generate Pydantic Report
                         |
                         v
                  Export JSON/Markdown
```

### Main Components

| Component | Responsibility |
|---|---|
| LangGraph | Workflow orchestration, state management, conditional routing, and interruption/resumption |
| LangChain | Job-search tool integration |
| Adzuna API | Live job-posting retrieval |
| OpenAI | Optional market narrative enrichment |
| Pydantic | Request, job, analysis, and report validation |
| Python analytics | Salary, skill, demand, and employer calculations |
| Streamlit | Interactive user interface and clarification handling |

---

## Technology Stack

- Python 3.11+
- LangGraph
- LangChain
- LangChain OpenAI
- OpenAI API
- Adzuna Jobs API
- Pydantic
- Pydantic Settings
- Streamlit
- HTTPX
- Pytest
- Ruff

---

## Project Structure

```text
ScoutAgent/
│
├── app.py
├── samples/
│   ├── clear_request.json
│   ├── clear_request_report.json
│   ├── clear_request_report.md
│   ├── clear_request_run.json
│   ├── ambiguous_request_report.json
│   ├── ambiguous_request_report.md
│   └── ambiguous_request_run.json
│
├── src/
│   └── talent_scout/
│       ├── agent/
│       │   ├── graph.py
│       │   ├── nodes.py
│       │   ├── state.py
│       │   └── report.py
│       │
│       ├── analysis/
│       │   ├── salary.py
│       │   ├── skills.py
│       │   ├── market.py
│       │   └── batching.py
│       │
│       ├── config/
│       │   └── settings.py
│       │
│       ├── schemas/
│       │   ├── search.py
│       │   ├── job.py
│       │   ├── analysis.py
│       │   └── report.py
│       │
│       ├── services/
│       │   ├── adzuna_client.py
│       │   └── report_exporter.py
│       │
│       └── tools/
│           └── job_search_tool.py
│
├── tests/
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
├── WRITEUP.md
└── DEMO.md
```

---

## Setup and Installation

### Prerequisites

- Python 3.11 or newer
- Adzuna API credentials
- OpenAI API key for LLM narrative enrichment

### 1. Clone the repository

```bash
git clone https://github.com/ekamsinghh/Scout_Agent
cd ScoutAgent
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

### 4. Configure environment variables

Create a local `.env` file:

```powershell
Copy-Item .env.example .env
```

Add your credentials:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4.1-mini

ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_APP_KEY=your_adzuna_app_key
ADZUNA_COUNTRY=in

MAX_BATCH_CONCURRENCY=5
LOG_LEVEL=INFO
```

**Important:** Never commit your `.env` file or expose API credentials in the repository.

---

## Running the Application

Start the Streamlit interface:

```powershell
streamlit run app.py
```

Open the local URL displayed in the terminal, normally:

`http://localhost:8501`

Enter the target job role and location to begin market research.

If the role or location is missing, the agent pauses and requests clarification. After the user submits the missing information, the same graph execution resumes and continues the workflow.

---

## Sample Runs

Two sample executions are included in the `samples/` directory.

### 1. Clear Request — Python Developer, Bengaluru

**Input:**
- Role: Python Developer
- Location: Bengaluru
- Search period: Last 30 days

**Results:**
- 50 job postings analyzed.
- 37 unique employers identified.
- Python was the most frequently requested skill, appearing in 32 of 50 postings (64%).

**Files:**
- `samples/clear_request_report.json`
- `samples/clear_request_report.md`
- `samples/clear_request.json`
- `samples/clear_request_run.json`

### 2. Ambiguous Request — Engineer, Texas

**Initial input:**
- Role: Engineer
- Location: Not provided

**Clarification requested:**

"Please provide your target location."

**User response:**
- Location: Texas

**Results:**
- 50 job postings analyzed.
- 26 unique employers identified.
- Artificial intelligence was the most frequently requested skill, appearing in 12 of 50 postings (24%).

**Files:**
- `samples/ambiguous_request_report.json`
- `samples/ambiguous_request_report.md`
- `samples/ambiguous_request_run.json`

The ambiguous sample demonstrates that the agent can pause, collect missing information, resume the same graph thread, and retain the clarification exchange in the final report.

---

## Report Contents

Each generated market brief includes:

### Executive Summary
A concise overview of the retrieved job market and its most significant findings.

### Market Demand
- Total job postings analyzed.
- Number of unique employers.
- Leading employers.
- Posting volume and demand indicators.

### Compensation Analysis
- Salary disclosure percentage.
- Number of postings containing salary information.
- Minimum and maximum annualized salary.
- Average and median salary.
- Middle 50% salary range.

### Skill Demand
- Most frequently requested skills.
- Number of postings mentioning each skill.
- Percentage of analyzed postings mentioning each skill.

### Evidence-Backed Insights

Each insight includes:
- Finding.
- Confidence level: High, Medium, or Low.
- Number of supporting job postings.
- Evidence rationale.

### Hiring Recommendations
- Suggested job title.
- Recommended salary band.
- Top skills to include in the job description.

### Hiring Outlook

The report provides one of three classifications:

- **Favourable:** Retrieved postings indicate a relatively distributed employer landscape.
- **Competitive:** The market shows signs of multiple employers competing for similar profiles.
- **Hard to fill:** Low posting volume or high employer concentration provides a caution signal.

The classification is heuristic and should not be interpreted as a direct measurement of available talent supply.

### Run Notes
- Clarification questions asked.
- User-provided clarification answers.
- Number of postings analyzed.
- Assumptions used during analysis.

---

## Testing and Code Quality

Run the automated test suite:

```powershell
pytest -q
```

Run Ruff lint checks:

```powershell
ruff check src tests
```

Check formatting:

```powershell
ruff format --check src tests
```

**Current test status:**
- 90 automated tests passing.
- Ruff lint checks passing.
- Ruff formatting checks passing.

---

## Error Handling and Design Considerations

The workflow accounts for common data and execution issues:

| Scenario | Handling |
|---|---|
| Missing role or location | Human-in-the-loop clarification |
| Insufficient search results | Search broadening with a maximum of two retries |
| Duplicate postings | Deduplication using job identifiers |
| Large result sets | Batch processing with parallel workers |
| Missing salary information | Excluded from salary calculations and reflected in disclosure statistics |
| Invalid salary ranges | Invalid records excluded from salary calculations |
| API failures | Errors recorded in graph state |
| OpenAI enrichment failure | Deterministic analysis and fallback report generation |
| Low-volume markets | Confidence levels and qualified hiring-outlook interpretation |

### Known Limitations

- The in-memory LangGraph checkpointer supports pause/resume while the application process remains active. It does not preserve sessions across application restarts.
- Salary statistics depend on salary information disclosed in retrieved job postings.
- Multi-currency salary comparisons require additional normalization before combining different currencies.
- Hiring outlook is based on retrieved posting volume and employer concentration, not a direct talent-supply measurement.
- Job availability and search quality depend on the Adzuna API and its coverage for the selected country.
- LLM narrative enrichment requires an active OpenAI API account with available credits. The deterministic fallback allows report generation to continue if enrichment is unavailable.

---

## Future Improvements

1. Introduce a persistent database-backed LangGraph checkpointer.
2. Improve job relevance ranking and search query expansion.
3. Add more advanced salary normalization and currency conversion.
4. Incorporate additional talent-supply indicators.
5. Add richer filters for experience, seniority, and employment type.
6. Expand integration testing for API timeouts, rate limits, and malformed responses.
7. Add production deployment, observability, and monitoring.

---

## Additional Documentation

- `WRITEUP.md` — Architecture, human-in-the-loop design, failure handling, and future improvements.
- `DEMO.md` — Suggested 2–3 minute project demonstration walkthrough.

---

## License

This project was developed as part of the Joveo AI Enablement Intern technical assessment.
