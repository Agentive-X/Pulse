from services.api.app.analysis import (
    SUPPORTED_QUESTIONS,
    UnsupportedQuestionError,
    analyze_question,
)
from services.api.app.data import (
    PRODUCTS,
    SalesRecord,
    inspect_demo_sales,
    load_demo_sales,
)


def test_demo_dataset_is_deterministic_and_well_formed() -> None:
    records = load_demo_sales()

    assert records == load_demo_sales()
    assert len(records) == 36
    assert {record.product for record in records} == set(PRODUCTS)
    assert len({(record.month, record.product) for record in records}) == 36
    assert all(record.returned_orders <= record.orders for record in records)


def test_data_quality_inspection_counts_invalid_and_duplicate_records() -> None:
    valid = load_demo_sales()[0]
    invalid_duplicate = SalesRecord(
        month=valid.month,
        product=valid.product,
        units_sold=-1,
        revenue_cents=-100,
        orders=0,
        returned_orders=1,
    )

    assert inspect_demo_sales((valid, invalid_duplicate)) == (0, 1, 1)


def test_supported_questions_return_results_and_unexecuted_query_preview() -> None:
    expected_titles = (
        "Total gross revenue",
        "Gross revenue by month",
        "Highest-revenue product",
        "Returned orders as a share of orders",
        "Latest month-over-month revenue change",
    )

    for question, title in zip(SUPPORTED_QUESTIONS, expected_titles, strict=True):
        result = analyze_question(question)

        assert result.title == title
        assert result.rows_considered == 36
        assert result.query_preview.startswith("SELECT")
        assert "never executed" in " ".join(result.limitations)


def test_return_rate_explains_its_denominator() -> None:
    result = analyze_question("What is the return rate?")

    assert "of" in result.answer
    assert "orders" in result.answer
    assert result.chart_type == "line"
    assert len(result.series) == 12


def test_causal_and_unsupported_questions_are_not_guessed() -> None:
    import pytest

    with pytest.raises(UnsupportedQuestionError, match="causal"):
        analyze_question("Why did revenue fall?")

    with pytest.raises(UnsupportedQuestionError, match="supported comparison"):
        analyze_question("Show how revenue fell")

    with pytest.raises(UnsupportedQuestionError, match="grouping or comparison"):
        analyze_question("Which month had the highest revenue?")

    with pytest.raises(UnsupportedQuestionError, match="aggregate return rate"):
        analyze_question("Show the monthly return rate")
