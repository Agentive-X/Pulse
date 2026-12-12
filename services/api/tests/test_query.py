from pathlib import Path

from fastapi.testclient import TestClient

from services.api.app.main import app

client = TestClient(app)
CSV = "region,month,revenue\nNorth,2026-01,100\nSouth,2026-01,80\nNorth,2026-02,130\nSouth,2026-02,70\n"


def query(sql: str, csv: str = CSV, **extra):
    return client.post("/api/query", json={"csv_text": csv, "sql": sql, **extra})


def test_select_returns_rows_and_executed_sql() -> None:
    response = query("SELECT region, SUM(revenue) AS total FROM data GROUP BY region ORDER BY region")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["columns"] == ["region", "total"]
    assert body["rows"] == [["North", 230], ["South", 150]]
    assert "GROUP BY region" in body["executed_sql"]
    assert {c["name"] for c in body["table_schema"]} == {"region", "month", "revenue"}


def test_row_cap_truncates() -> None:
    body = query("SELECT * FROM data", max_rows=2).json()
    assert body["row_count"] == 2 and body["truncated"] is True


def test_only_single_select_allowed() -> None:
    assert query("DROP TABLE data").status_code == 422
    assert query("SELECT 1; SELECT 2").status_code == 422
    assert query("COPY data TO 'out.csv'").status_code == 422


def test_external_files_cannot_be_read(tmp_path: Path) -> None:
    secret = tmp_path / "secret.csv"
    secret.write_text("k\nleak\n", encoding="utf-8")
    response = query(f"SELECT * FROM read_csv_auto('{secret.as_posix()}')")
    assert response.status_code == 422
    assert "leak" not in response.text


def test_settings_cannot_be_changed_via_subquery() -> None:
    response = query("SELECT current_setting('enable_external_access') AS v")
    assert response.status_code == 200
    assert response.json()["rows"] == [[False]]


def test_bad_csv_and_bad_sql_are_explained() -> None:
    assert "could not be parsed" in query("SELEC * FROM data").json()["detail"]
    assert query("SELECT missing_col FROM data").status_code == 422
