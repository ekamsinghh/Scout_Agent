from collections import Counter
from statistics import median

from talent_scout.schemas.analysis import SalaryAnalysis
from talent_scout.schemas.job import JobPosting


ANNUAL_MULTIPLIERS = {
    "annual": 1,
    "yearly": 1,
    "monthly": 12,
    "hourly": 2080,
}


def normalize_annual_salary(
    amount: float,
    period: str | None = "annual",
) -> float:
    """Convert a salary amount to its annual equivalent."""
    normalized_period = (period or "annual").lower().strip()

    if normalized_period not in ANNUAL_MULTIPLIERS:
        raise ValueError(f"Unsupported salary period: {period}")

    return amount * ANNUAL_MULTIPLIERS[normalized_period]


def analyze_salary(jobs: list[JobPosting]) -> SalaryAnalysis:
    """Calculate annual salary statistics from job postings."""

    salary_records = []

    for job in jobs:
        low = job.salary_min
        high = job.salary_max

        if low is None and high is None:
            continue

        period = job.salary_period or "annual"

        try:
            annual_low = (
                normalize_annual_salary(low, period)
                if low is not None
                else None
            )
            annual_high = (
                normalize_annual_salary(high, period)
                if high is not None
                else None)
        except ValueError:
            continue

        values = [v for v in (annual_low, annual_high) if v is not None]

        if any(v < 0 for v in values):
            continue

        salary_records.append(
            {
                "values": values,
                "midpoint": sum(values) / len(values),
                "currency": job.currency,
            }
        )

    if not salary_records:
        return SalaryAnalysis(sample_size=len(jobs))

    # Avoid combining salaries in different currencies.
    currencies = [
        record["currency"]
        for record in salary_records
        if record["currency"]
    ]
    currency = Counter(currencies).most_common(1)[0][0] if currencies else None

    if currency:
        salary_records = [
            record
            for record in salary_records
            if record["currency"] in (None, currency)
        ]

    all_values = [
        value
        for record in salary_records
        for value in record["values"]
    ]
    midpoints = [record["midpoint"] for record in salary_records]

    return SalaryAnalysis(
        sample_size=len(jobs),
        records_with_salary=len(salary_records),
        minimum=min(all_values),
        maximum=max(all_values),
        average=sum(midpoints) / len(midpoints),
        median=median(midpoints),
        currency=currency,
    )