"""Metric change breakdowns and anomaly flags over the synthetic sales data.

Contributions are arithmetic decompositions of a change, not causes.
Anomalies use a robust z-score (median and MAD) per product series.
"""

from collections import defaultdict
from statistics import median
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .data import MONTHS, SalesRecord, load_demo_sales

Metric = Literal["revenue", "units", "orders", "returned_orders"]
METRIC_LABELS = {
    "revenue": "Revenue (USD)",
    "units": "Units sold",
    "orders": "Orders",
    "returned_orders": "Returned orders",
}
ROBUST_Z_THRESHOLD = 3.5

BREAKDOWN_LIMITATIONS = [
    "Contributions split the change arithmetically by product; they do not explain why it happened.",
    "All values come from the deterministic synthetic demo dataset.",
    "The SQL shown is an illustrative preview and is never executed.",
]
ANOMALY_LIMITATIONS = [
    "A flagged point is statistically unusual for its own series; it is not necessarily a problem.",
    "Robust z-scores need several months of history and can miss gradual shifts.",
    "All values come from the deterministic synthetic demo dataset.",
]


def _value(record: SalesRecord, metric: Metric) -> float:
    if metric == "revenue":
        return record.revenue_cents / 100
    if metric == "units":
        return record.units_sold
    return getattr(record, metric)


class ChangeBreakdownRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metric: Metric = "revenue"
    from_month: str = Field(pattern=r"^\d{4}-\d{2}$")
    to_month: str = Field(pattern=r"^\d{4}-\d{2}$")


class Contribution(BaseModel):
    product: str
    from_value: float
    to_value: float
    change: float
    share_of_change_percent: float | None


class ChangeBreakdown(BaseModel):
    metric: Metric
    metric_label: str
    from_month: str
    to_month: str
    from_total: float
    to_total: float
    change: float
    change_percent: float | None
    contributions: list[Contribution]
    summary: str
    query_preview: str
    limitations: list[str]


class Anomaly(BaseModel):
    product: str
    month: str
    value: float
    series_median: float
    robust_z: float
    direction: Literal["above", "below"]


class AnomalyReport(BaseModel):
    metric: Metric
    metric_label: str
    method: str
    threshold: float
    anomalies: list[Anomaly]
    series_checked: int
    limitations: list[str]


class UnknownMonthError(ValueError):
    pass


def change_breakdown(request: ChangeBreakdownRequest, records: tuple[SalesRecord, ...] | None = None) -> ChangeBreakdown:
    records = records if records is not None else load_demo_sales()
    months = {record.month for record in records}
    for month in (request.from_month, request.to_month):
        if month not in months:
            raise UnknownMonthError(f"{month} is outside the dataset ({min(months)} to {max(months)}).")
    if request.from_month >= request.to_month:
        raise UnknownMonthError("from_month must be earlier than to_month.")

    by_product: dict[str, dict[str, float]] = defaultdict(lambda: {"from": 0.0, "to": 0.0})
    for record in records:
        if record.month == request.from_month:
            by_product[record.product]["from"] += _value(record, request.metric)
        elif record.month == request.to_month:
            by_product[record.product]["to"] += _value(record, request.metric)

    from_total = round(sum(v["from"] for v in by_product.values()), 2)
    to_total = round(sum(v["to"] for v in by_product.values()), 2)
    change = round(to_total - from_total, 2)
    contributions = [
        Contribution(
            product=product,
            from_value=round(values["from"], 2),
            to_value=round(values["to"], 2),
            change=round(values["to"] - values["from"], 2),
            share_of_change_percent=round((values["to"] - values["from"]) / change * 100, 1) if change else None,
        )
        for product, values in by_product.items()
    ]
    contributions.sort(key=lambda c: -abs(c.change))
    change_percent = round(change / from_total * 100, 1) if from_total else None

    label = METRIC_LABELS[request.metric]
    direction = "rose" if change > 0 else "fell" if change < 0 else "did not change"
    lead = contributions[0] if contributions and change else None
    summary = f"{label} {direction} from {from_total:,} in {request.from_month} to {to_total:,} in {request.to_month}"
    summary += f" ({change_percent:+}%)." if change_percent is not None else "."
    if lead and lead.share_of_change_percent is not None:
        summary += f" {lead.product} accounts for {lead.share_of_change_percent}% of the change."

    column = {"revenue": "revenue_cents / 100.0", "units": "units_sold"}.get(request.metric, request.metric)
    query = (
        f"SELECT product,\n"
        f"       SUM(CASE WHEN month = '{request.from_month}' THEN {column} END) AS from_value,\n"
        f"       SUM(CASE WHEN month = '{request.to_month}' THEN {column} END) AS to_value\n"
        f"FROM demo_sales\nWHERE month IN ('{request.from_month}', '{request.to_month}')\nGROUP BY product;"
    )
    return ChangeBreakdown(
        metric=request.metric, metric_label=label, from_month=request.from_month, to_month=request.to_month,
        from_total=from_total, to_total=to_total, change=change, change_percent=change_percent,
        contributions=contributions, summary=summary, query_preview=query, limitations=BREAKDOWN_LIMITATIONS,
    )


def robust_z_scores(values: list[float]) -> list[float]:
    center = median(values)
    mad = median(abs(v - center) for v in values)
    if mad == 0:
        return [0.0 for _ in values]
    return [0.6745 * (v - center) / mad for v in values]


def find_anomalies(metric: Metric = "revenue", records: tuple[SalesRecord, ...] | None = None) -> AnomalyReport:
    records = records if records is not None else load_demo_sales()
    series: dict[str, list[SalesRecord]] = defaultdict(list)
    for record in records:
        series[record.product].append(record)
    anomalies: list[Anomaly] = []
    for product, rows in series.items():
        rows.sort(key=lambda r: r.month)
        values = [_value(r, metric) for r in rows]
        if len(values) < 6:
            continue
        center = median(values)
        for row, value, z in zip(rows, values, robust_z_scores(values)):
            if abs(z) >= ROBUST_Z_THRESHOLD:
                anomalies.append(Anomaly(product=product, month=row.month, value=round(value, 2),
                                         series_median=round(center, 2), robust_z=round(z, 2),
                                         direction="above" if z > 0 else "below"))
    anomalies.sort(key=lambda a: (a.month, a.product))
    return AnomalyReport(
        metric=metric, metric_label=METRIC_LABELS[metric],
        method="Robust z-score per product: 0.6745 × (value − median) / median absolute deviation",
        threshold=ROBUST_Z_THRESHOLD, anomalies=anomalies, series_checked=len(series), limitations=ANOMALY_LIMITATIONS,
    )


__all__ = ["MONTHS", "change_breakdown", "find_anomalies"]
