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


def _percentile(values: list[float], percentile: float) -> float:
    """Calculate a linearly interpolated percentile."""
    ordered = sorted(values)

    if len(ordered) == 1:
        return ordered[0]

    position = (len(ordered) - 1) * percentile
    lower_index = int(position)
    upper_index = min(lower_index + 1, len(ordered) - 1)
    fraction = position - lower_index

    return ordered[lower_index] + (ordered[upper_index] - ordered[lower_index]) * fraction


def analyze_salary(jobs: list[JobPosting]) -> SalaryAnalysis:
    """Calculate annual salary statistics from valid job postings."""

    salary_records = []

    for job in jobs:
        low = job.salary_min
        high = job.salary_max

        if low is None and high is None:
            continue

        period = job.salary_period or "annual"

        try:
            annual_low = normalize_annual_salary(low, period) if low is not None else None
            annual_high = normalize_annual_salary(high, period) if high is not None else None
        except ValueError:
            continue

        values = [value for value in (annual_low, annual_high) if value is not None]

        if any(value < 0 for value in values):
            continue

        if annual_low is not None and annual_high is not None and annual_low > annual_high:
            continue

        salary_records.append(
            {
                "values": values,
                "midpoint": sum(values) / len(values),
                "currency": (job.currency or "").upper() or None,
            }
        )

    if not salary_records:
        return SalaryAnalysis(
            sample_size=len(jobs),
            salary_disclosure_percentage=0.0,
        )

    currencies = [record["currency"] for record in salary_records if record["currency"]]
    currency = Counter(currencies).most_common(1)[0][0] if currencies else None

    if currency:
        salary_records = [
            record for record in salary_records if record["currency"] in (None, currency)
        ]

    midpoints = [record["midpoint"] for record in salary_records]
    all_values = [value for record in salary_records for value in record["values"]]

    return SalaryAnalysis(
        sample_size=len(jobs),
        records_with_salary=len(salary_records),
        salary_disclosure_percentage=round(len(salary_records) / len(jobs) * 100, 1)
        if jobs
        else 0.0,
        minimum=min(all_values),
        maximum=max(all_values),
        average=round(sum(midpoints) / len(midpoints), 2),
        median=round(median(midpoints), 2),
        middle_50_minimum=round(_percentile(midpoints, 0.25), 2),
        middle_50_maximum=round(_percentile(midpoints, 0.75), 2),
        currency=currency,
    )
