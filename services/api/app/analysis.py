import re
from collections import defaultdict
from datetime import UTC, datetime
from typing import Literal
from uuid import uuid4

from .data import MONTHS, SalesRecord, inspect_demo_sales, load_demo_sales
from .schemas import AnalysisResponse, ChartPoint, DatasetOverview

SUPPORTED_QUESTIONS = (
    "Show total revenue",
    "Show revenue by month",
    "Which product had the highest revenue?",
    "What is the return rate?",
    "How did revenue change month over month?",
)

LIMITATIONS = [
    "All values come from a deterministic synthetic demo dataset, not customer data.",
    "Question matching uses fixed rules; no AI model or external provider is called.",
    "The SQL shown is an illustrative preview and is never executed.",
    "Results describe the sample only and do not establish causes or predict outcomes.",
]

_WORD_PATTERN = re.compile(r"[a-z0-9]+", re.IGNORECASE)
_RETURN_TERMS = {"return", "returns", "refund", "refunds"}
_GROUPING_TERMS = {
    "average",
    "avg",
    "bottom",
    "category",
    "count",
    "customer",
    "daily",
    "highest",
    "item",
    "lowest",
    "mean",
    "month",
    "monthly",
    "time",
    "trend",
    "product",
    "quarter",
    "region",
    "segment",
    "weekly",
    "year",
}


class UnsupportedQuestionError(ValueError):
    pass


def _money(cents: int) -> str:
    return f"${cents / 100:,.2f}"


def _percent(numerator: int, denominator: int) -> float:
    return numerator * 100 / denominator if denominator else 0.0


def _classify_question(question: str) -> str:
    normalized = question.casefold()
    words = set(_WORD_PATTERN.findall(normalized))
    has_sales_metric = bool(words & {"revenue", "sales"})

    if words & {
        "why",
        "cause",
        "caused",
        "causing",
        "reason",
        "anomaly",
        "anomalies",
        "outlier",
        "outliers",
        "alert",
        "alerts",
        "forecast",
        "forecasting",
        "predict",
        "predicting",
        "prediction",
        "predictions",
    }:
        raise UnsupportedQuestionError(
            "This demo does not support causal or forecasting questions. Use the anomaly check for unusual months and the change breakdown for what changed."
        )
    if words & {"fall", "falls", "fell", "drop", "drops", "dropped", "decline", "declined"}:
        raise UnsupportedQuestionError(
            "Specify a supported comparison, such as month-over-month revenue."
        )
    if words & _RETURN_TERMS:
        if words & {"rate", "percentage", "percent"} and not words & (
            _GROUPING_TERMS | {"compare", "versus", "vs"}
        ):
            return "return_rate"
        raise UnsupportedQuestionError(
            "Ask for the aggregate return rate; return counts and groupings are not supported."
        )
    if words & {"top", "best", "highest"} and words & {
        "product",
        "products",
        "item",
        "items",
    }:
        return "top_product"
    explicit_month_comparison = (
        "month over month" in normalized
        or "month-over-month" in normalized
        or {"month", "over"} <= words
        or ("month" in words and words & {"latest", "last"})
    )
    if (
        has_sales_metric
        and words & {"compare", "versus", "vs"}
        and not explicit_month_comparison
    ):
        raise UnsupportedQuestionError(
            "This demo supports only its documented fixed comparisons."
        )
    if has_sales_metric and words & {
        "average",
        "avg",
        "count",
        "mean",
        "product",
        "products",
        "item",
        "items",
        "category",
        "categories",
        "region",
        "regions",
        "segment",
        "segments",
        "customer",
        "customers",
    }:
        raise UnsupportedQuestionError(
            "That aggregation or grouping is outside this demo's supported metrics."
        )
    if has_sales_metric and (
        "by month" in normalized
        or "monthly" in words
        or "over time" in normalized
        or "trend" in words
    ):
        return "monthly_revenue"
    change_terms = {
        "change",
        "changed",
        "increase",
        "increased",
        "decrease",
        "decreased",
    }
    if has_sales_metric and words & change_terms:
        if explicit_month_comparison:
            return "month_over_month"
        raise UnsupportedQuestionError(
            "Specify a month-over-month comparison to use the supported change metric."
        )
    if has_sales_metric and words & (
        _GROUPING_TERMS | {"compare", "versus", "vs"}
    ):
        raise UnsupportedQuestionError(
            "That grouping or comparison is outside this demo's supported metrics."
        )
    if has_sales_metric:
        return "total_revenue"
    raise UnsupportedQuestionError(
        "That question is outside this demo's supported metrics."
    )


def dataset_overview(
    records: tuple[SalesRecord, ...] | None = None,
) -> DatasetOverview:
    rows = records if records is not None else load_demo_sales()
    missing, invalid, duplicates = inspect_demo_sales(rows)
    return DatasetOverview(
        dataset_id="synthetic-monthly-sales-v1",
        label="Synthetic monthly sales",
        synthetic=True,
        record_count=len(rows),
        product_count=len({row.product for row in rows}),
        period_start=MONTHS[0],
        period_end=MONTHS[-1],
        missing_value_rows=missing,
        invalid_rows=invalid,
        duplicate_keys=duplicates,
    )


def analyze_question(question: str) -> AnalysisResponse:
    records = load_demo_sales()
    intent = _classify_question(question)
    monthly_revenue: dict[str, int] = defaultdict(int)
    product_revenue: dict[str, int] = defaultdict(int)
    monthly_orders: dict[str, int] = defaultdict(int)
    monthly_returns: dict[str, int] = defaultdict(int)
    for row in records:
        monthly_revenue[row.month] += row.revenue_cents
        product_revenue[row.product] += row.revenue_cents
        monthly_orders[row.month] += row.orders
        monthly_returns[row.month] += row.returned_orders

    notes = [
        f"Calculated in Python from {len(records)} fixed synthetic monthly-product records.",
        "No database, SQL engine, uploaded data, or network service was used.",
    ]
    title: str
    answer: str
    metric_label: str
    metric_value: str
    chart_type: Literal["line", "bar", "none"]
    chart_unit: Literal["usd", "percent"]
    series: list[ChartPoint]
    query_preview: str

    if intent == "total_revenue":
        total_cents = sum(monthly_revenue.values())
        title = "Total gross revenue"
        answer = (
            f"Gross revenue totals {_money(total_cents)} across the synthetic "
            f"period from {MONTHS[0]} through {MONTHS[-1]}."
        )
        metric_label = "Gross revenue"
        metric_value = _money(total_cents)
        chart_type = "none"
        chart_unit = "usd"
        series = []
        query_preview = (
            "SELECT SUM(revenue_cents) / 100.0 AS gross_revenue\n"
            "FROM synthetic_sales;"
        )
    elif intent == "monthly_revenue":
        values = [monthly_revenue[month] for month in MONTHS]
        title = "Gross revenue by month"
        answer = (
            f"Monthly gross revenue ranges from {_money(min(values))} to "
            f"{_money(max(values))} in this synthetic dataset."
        )
        metric_label = "12-month gross revenue"
        metric_value = _money(sum(values))
        chart_type = "line"
        chart_unit = "usd"
        series = [
            ChartPoint(label=month, value=monthly_revenue[month] / 100)
            for month in MONTHS
        ]
        query_preview = (
            "SELECT month, SUM(revenue_cents) / 100.0 AS gross_revenue\n"
            "FROM synthetic_sales\n"
            "GROUP BY month\n"
            "ORDER BY month;"
        )
    elif intent == "top_product":
        ranked_products = sorted(
            product_revenue.items(), key=lambda item: (-item[1], item[0])
        )
        top_product, top_cents = ranked_products[0]
        title = "Highest-revenue product"
        answer = (
            f"{top_product} has the highest gross revenue at {_money(top_cents)} "
            "in this synthetic dataset."
        )
        metric_label = "Highest-revenue product"
        metric_value = top_product
        chart_type = "bar"
        chart_unit = "usd"
        series = [
            ChartPoint(label=product, value=cents / 100)
            for product, cents in ranked_products
        ]
        query_preview = (
            "SELECT product, SUM(revenue_cents) / 100.0 AS gross_revenue\n"
            "FROM synthetic_sales\n"
            "GROUP BY product\n"
            "ORDER BY gross_revenue DESC\n"
            "LIMIT 1;"
        )
    elif intent == "return_rate":
        total_orders = sum(monthly_orders.values())
        total_returns = sum(monthly_returns.values())
        rate = _percent(total_returns, total_orders)
        title = "Returned orders as a share of orders"
        answer = (
            f"{total_returns} of {total_orders} orders are marked returned, "
            f"a sample return rate of {rate:.2f}%."
        )
        metric_label = "Sample return rate"
        metric_value = f"{rate:.2f}%"
        chart_type = "line"
        chart_unit = "percent"
        series = [
            ChartPoint(
                label=month,
                value=_percent(monthly_returns[month], monthly_orders[month]),
            )
            for month in MONTHS
        ]
        query_preview = (
            "SELECT SUM(returned_orders) * 100.0 / NULLIF(SUM(orders), 0)\n"
            "  AS return_rate_percent\n"
            "FROM synthetic_sales;"
        )
    else:
        previous_month, latest_month = MONTHS[-2:]
        previous_cents = monthly_revenue[previous_month]
        latest_cents = monthly_revenue[latest_month]
        change_cents = latest_cents - previous_cents
        change_percent = (
            change_cents * 100 / previous_cents if previous_cents else 0.0
        )
        direction = "increased" if change_cents >= 0 else "decreased"
        title = "Latest month-over-month revenue change"
        answer = (
            f"Gross revenue {direction} by {_money(abs(change_cents))} "
            f"({abs(change_percent):.2f}%) from {previous_month} to {latest_month}. "
            "This is a descriptive comparison, not an explanation of cause."
        )
        metric_label = f"Change from {previous_month} to {latest_month}"
        metric_value = f"{change_percent:+.2f}%"
        chart_type = "bar"
        chart_unit = "usd"
        series = [
            ChartPoint(label=month, value=monthly_revenue[month] / 100)
            for month in (previous_month, latest_month)
        ]
        query_preview = (
            "SELECT month, SUM(revenue_cents) / 100.0 AS gross_revenue\n"
            "FROM synthetic_sales\n"
            f"WHERE month IN ('{previous_month}', '{latest_month}')\n"
            "GROUP BY month\n"
            "ORDER BY month;"
        )

    return AnalysisResponse(
        analysis_id=uuid4(),
        generated_at=datetime.now(UTC),
        question=question,
        title=title,
        answer=answer,
        metric_label=metric_label,
        metric_value=metric_value,
        chart_type=chart_type,
        chart_unit=chart_unit,
        series=series,
        rows_considered=len(records),
        query_preview=query_preview,
        notes=notes,
        limitations=LIMITATIONS,
    )
