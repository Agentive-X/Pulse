"""Read-only SQL over an uploaded CSV, executed by an embedded DuckDB.

The CSV is loaded into a fresh in-memory database as table `data`. Then
external access is switched off and the configuration locked, so a query
cannot read files, reach the network, or change settings. Only one SELECT
statement is accepted. Results are capped by rows and wall-clock time, and
the exact SQL that ran is returned with them.
"""

import os
import tempfile
import threading
import time
from datetime import date, datetime
from decimal import Decimal
from typing import Any

import duckdb
from pydantic import BaseModel, Field

MAX_CSV_BYTES = 5_000_000
MAX_ROWS = 1_000
TIMEOUT_SECONDS = 5.0

QUERY_LIMITATIONS = [
    "Runs locally on the CSV you pasted; nothing is stored after the request.",
    f"At most {MAX_ROWS} rows are returned and a query stops after {TIMEOUT_SECONDS:.0f} seconds.",
    "Column types are inferred by DuckDB; check them before relying on totals.",
]


class QueryRequest(BaseModel):
    csv_text: str = Field(min_length=1, max_length=MAX_CSV_BYTES)
    sql: str = Field(min_length=1, max_length=10_000)
    max_rows: int = Field(default=200, ge=1, le=MAX_ROWS)


class ColumnInfo(BaseModel):
    name: str
    type: str


class QueryResult(BaseModel):
    executed_sql: str
    table_schema: list[ColumnInfo]
    columns: list[str]
    rows: list[list[Any]]
    row_count: int
    truncated: bool
    elapsed_ms: int
    limitations: list[str]


class QueryRejected(ValueError):
    pass


def _single_select(sql: str) -> str:
    try:
        statements = duckdb.extract_statements(sql)
    except duckdb.Error as exc:
        raise QueryRejected(f"The SQL could not be parsed: {exc}") from exc
    if len(statements) != 1:
        raise QueryRejected("Send exactly one SQL statement.")
    if statements[0].type != duckdb.StatementType.SELECT:
        raise QueryRejected("Only SELECT queries are allowed; the data is read-only.")
    return statements[0].query.strip().rstrip(";")


def _jsonable(value: Any) -> Any:
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (bytes, bytearray)):
        return value.hex()
    return value


def run_query(request: QueryRequest) -> QueryResult:
    inner = _single_select(request.sql)
    executed = f"SELECT * FROM ({inner}) AS q LIMIT {request.max_rows + 1}"

    con = duckdb.connect(":memory:")
    fd, path = tempfile.mkstemp(suffix=".csv")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(request.csv_text)
        try:
            con.execute("CREATE TABLE data AS SELECT * FROM read_csv_auto(?)", [path])
        except duckdb.Error as exc:
            raise QueryRejected(f"The CSV could not be read: {exc}") from exc
        con.execute("SET memory_limit = '256MB'")
        con.execute("SET threads = 2")
        con.execute("SET enable_external_access = false")
        con.execute("SET lock_configuration = true")

        schema = [ColumnInfo(name=r[0], type=r[1]) for r in con.execute("DESCRIBE data").fetchall()]

        timer = threading.Timer(TIMEOUT_SECONDS, con.interrupt)
        started = time.perf_counter()
        timer.start()
        try:
            cursor = con.execute(executed)
            rows = cursor.fetchall()
            columns = [d[0] for d in cursor.description]
        except duckdb.InterruptException as exc:
            raise QueryRejected(f"The query took longer than {TIMEOUT_SECONDS:.0f} seconds and was stopped.") from exc
        except duckdb.Error as exc:
            raise QueryRejected(f"The query failed: {exc}") from exc
        finally:
            timer.cancel()
        elapsed_ms = round((time.perf_counter() - started) * 1000)
    finally:
        con.close()
        os.unlink(path)

    truncated = len(rows) > request.max_rows
    rows = rows[: request.max_rows]
    return QueryResult(
        executed_sql=executed,
        table_schema=schema,
        columns=columns,
        rows=[[_jsonable(v) for v in row] for row in rows],
        row_count=len(rows),
        truncated=truncated,
        elapsed_ms=elapsed_ms,
        limitations=QUERY_LIMITATIONS,
    )
