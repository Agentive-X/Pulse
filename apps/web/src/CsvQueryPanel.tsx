import { useState, type ChangeEvent } from "react";
import { runCsvQuery, type QueryResult } from "./api";

const EXAMPLE_CSV = "region,month,revenue\nNorth,2026-01,100\nSouth,2026-01,80\nNorth,2026-02,130\nSouth,2026-02,70\n";
const EXAMPLE_SQL = "SELECT region, SUM(revenue) AS total_revenue\nFROM data\nGROUP BY region\nORDER BY total_revenue DESC";

export function CsvQueryPanel() {
  const [csv, setCsv] = useState(EXAMPLE_CSV);
  const [sql, setSql] = useState(EXAMPLE_SQL);
  const [result, setResult] = useState<QueryResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [running, setRunning] = useState(false);

  const loadFile = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    if (file.size > 5_000_000) {
      setError("CSV files are limited to 5 MB.");
      return;
    }
    setCsv(await file.text());
  };

  const run = async () => {
    setError(null);
    setResult(null);
    setRunning(true);
    try {
      setResult(await runCsvQuery(csv, sql));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "The query failed.");
    } finally {
      setRunning(false);
    }
  };

  return (
    <section className="insights-panel" aria-labelledby="query-title">
      <h2 id="query-title">Query your own CSV</h2>
      <p>
        Load a CSV and write one read-only SELECT against the table <code>data</code>. The query runs locally in DuckDB
        with file and network access switched off, and the exact SQL that ran is shown with the results.
      </p>
      <label className="insight-field">
        CSV file
        <input type="file" accept=".csv,text/csv" onChange={(e) => void loadFile(e)} />
      </label>
      <label className="insight-field">
        CSV text
        <textarea rows={6} spellCheck={false} value={csv} onChange={(e) => setCsv(e.target.value)} />
      </label>
      <label className="insight-field">
        SQL
        <textarea rows={5} spellCheck={false} value={sql} onChange={(e) => setSql(e.target.value)} />
      </label>
      <button type="button" disabled={running || !csv.trim() || !sql.trim()} onClick={() => void run()}>
        {running ? "Running…" : "Run query"}
      </button>
      {error && <p role="alert">{error}</p>}
      {result && (
        <div aria-live="polite">
          <p>
            {result.row_count} row{result.row_count === 1 ? "" : "s"} in {result.elapsed_ms} ms
            {result.truncated ? " (more rows exist; showing the first ones)" : ""}.
          </p>
          <details>
            <summary>Executed SQL</summary>
            <pre>{result.executed_sql}</pre>
          </details>
          <table className="insight-table">
            <thead>
              <tr>{result.columns.map((c) => <th key={c} scope="col">{c}</th>)}</tr>
            </thead>
            <tbody>
              {result.rows.map((row, i) => (
                <tr key={i}>{row.map((v, j) => <td key={j}>{v === null ? "∅" : String(v)}</td>)}</tr>
              ))}
            </tbody>
          </table>
          <p>Columns: {result.table_schema.map((c) => `${c.name} (${c.type})`).join(", ")}</p>
          <ul>{result.limitations.map((item) => <li key={item}>{item}</li>)}</ul>
        </div>
      )}
    </section>
  );
}
