from dataclasses import replace

from fastapi.testclient import TestClient

from services.api.app.data import load_demo_sales
from services.api.app.drivers import ChangeBreakdownRequest, change_breakdown, find_anomalies, robust_z_scores
from services.api.app.main import app

client = TestClient(app)


def test_breakdown_contributions_sum_to_total_change() -> None:
    result = change_breakdown(ChangeBreakdownRequest(from_month="2025-01", to_month="2025-12"))
    assert result.change == round(result.to_total - result.from_total, 2)
    assert round(sum(c.change for c in result.contributions), 2) == result.change
    assert abs(sum(c.share_of_change_percent or 0 for c in result.contributions) - 100) < 0.5
    assert result.contributions == sorted(result.contributions, key=lambda c: -abs(c.change))
    assert "accounts for" in result.summary
    assert "do not explain why" in result.limitations[0]


def test_breakdown_api_validates_months() -> None:
    ok = client.post("/api/change-breakdown", json={"metric": "units", "from_month": "2025-03", "to_month": "2025-04"})
    assert ok.status_code == 200
    assert ok.json()["metric_label"] == "Units sold"
    assert client.post("/api/change-breakdown", json={"from_month": "2024-01", "to_month": "2025-04"}).status_code == 422
    assert client.post("/api/change-breakdown", json={"from_month": "2025-05", "to_month": "2025-04"}).status_code == 422
    assert client.post("/api/change-breakdown", json={"from_month": "May", "to_month": "2025-04"}).status_code == 422


def test_robust_z_handles_flat_series() -> None:
    assert robust_z_scores([5, 5, 5, 5]) == [0.0, 0.0, 0.0, 0.0]


def test_injected_spike_is_flagged_and_baseline_is_quiet() -> None:
    baseline = load_demo_sales()
    assert find_anomalies("returned_orders", baseline).series_checked == 3
    spiked = tuple(
        replace(r, revenue_cents=r.revenue_cents * 5) if (r.month, r.product) == ("2025-06", "Product Beta") else r
        for r in baseline
    )
    flagged = find_anomalies("revenue", spiked).anomalies
    assert [(a.product, a.month, a.direction) for a in flagged] == [("Product Beta", "2025-06", "above")]


def test_anomaly_api() -> None:
    body = client.get("/api/anomalies", params={"metric": "orders"}).json()
    assert body["threshold"] == 3.5
    assert "median absolute deviation" in body["method"]
    assert client.get("/api/anomalies", params={"metric": "profit"}).status_code == 422
