from fastapi.testclient import TestClient

from services.api.app.main import app

client = TestClient(app)


def test_health_and_dataset_endpoints() -> None:
    assert client.get("/api/health").json() == {"status": "ok"}

    response = client.get("/api/dataset")

    assert response.status_code == 200
    assert response.json() == {
        "dataset_id": "synthetic-monthly-sales-v1",
        "label": "Synthetic monthly sales",
        "synthetic": True,
        "record_count": 36,
        "product_count": 3,
        "period_start": "2025-01",
        "period_end": "2025-12",
        "missing_value_rows": 0,
        "invalid_rows": 0,
        "duplicate_keys": 0,
    }


def test_analysis_endpoint_returns_synthetic_answer_and_query_preview() -> None:
    response = client.post(
        "/api/analyze",
        json={"question": "Show revenue by month"},
    )

    assert response.status_code == 200
    result = response.json()
    assert result["title"] == "Gross revenue by month"
    assert result["rows_considered"] == 36
    assert len(result["series"]) == 12
    assert "SELECT month" in result["query_preview"]
    assert "never executed" in " ".join(result["limitations"])


def test_unsupported_questions_return_actionable_error() -> None:
    response = client.post(
        "/api/analyze",
        json={"question": "Why did revenue fall?"},
    )

    assert response.status_code == 422
    detail = response.json()["detail"]
    assert "supported_questions" in detail
    assert "no AI model" in " ".join(detail["limitations"])


def test_question_is_trimmed_and_short_questions_are_rejected() -> None:
    response = client.post(
        "/api/analyze",
        json={"question": "  Show total revenue  "},
    )
    assert response.status_code == 200
    assert response.json()["question"] == "Show total revenue"

    short_response = client.post("/api/analyze", json={"question": " revenue "})
    assert short_response.status_code == 422
