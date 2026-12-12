import { useState } from "react";
import { getAnomalies, getChangeBreakdown, type AnomalyReport, type ChangeBreakdown, type Metric } from "./api";

const MONTHS = Array.from({ length: 12 }, (_, index) => `2025-${String(index + 1).padStart(2, "0")}`);
const METRICS: { value: Metric; label: string }[] = [
  { value: "revenue", label: "Revenue" },
  { value: "units", label: "Units sold" },
  { value: "orders", label: "Orders" },
  { value: "returned_orders", label: "Returned orders" },
];

export function ChangeInsightsPanel() {
  const [metric, setMetric] = useState<Metric>("revenue");
  const [fromMonth, setFromMonth] = useState("2025-11");
  const [toMonth, setToMonth] = useState("2025-12");
  const [breakdown, setBreakdown] = useState<ChangeBreakdown | null>(null);
  const [anomalies, setAnomalies] = useState<AnomalyReport | null>(null);
  const [error, setError] = useState<string | null>(null);

  const run = async (kind: "breakdown" | "anomalies") => {
    setError(null);
    try {
      if (kind === "breakdown") setBreakdown(await getChangeBreakdown(metric, fromMonth, toMonth));
      else setAnomalies(await getAnomalies(metric));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "The request failed.");
    }
  };

  const select = (label: string, value: string, onChange: (v: string) => void, options: { value: string; label: string }[]) => (
    <label className="insight-field">
      {label}
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        {options.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
      </select>
    </label>
  );
  const monthOptions = MONTHS.map((m) => ({ value: m, label: m }));

  return (
    <section className="insights-panel" aria-labelledby="insights-title">
      <h2 id="insights-title">What changed, and what looks unusual</h2>
      <div className="insight-controls">
        {select("Metric", metric, (v) => setMetric(v as Metric), METRICS)}
        {select("From", fromMonth, setFromMonth, monthOptions)}
        {select("To", toMonth, setToMonth, monthOptions)}
        <button type="button" onClick={() => void run("breakdown")}>Break down change</button>
        <button type="button" onClick={() => void run("anomalies")}>Check for anomalies</button>
      </div>
      {error && <p role="alert">{error}</p>}
      {breakdown && (
        <div aria-live="polite">
          <p><strong>{breakdown.summary}</strong></p>
          <table className="insight-table">
            <thead><tr><th>Product</th><th>From</th><th>To</th><th>Change</th><th>Share of change</th></tr></thead>
            <tbody>
              {breakdown.contributions.map((c) => (
                <tr key={c.product}>
                  <td>{c.product}</td><td>{c.from_value.toLocaleString()}</td><td>{c.to_value.toLocaleString()}</td>
                  <td>{c.change.toLocaleString()}</td><td>{c.share_of_change_percent === null ? "—" : `${c.share_of_change_percent}%`}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <details><summary>Query preview (not executed)</summary><pre>{breakdown.query_preview}</pre></details>
          <ul>{breakdown.limitations.map((l) => <li key={l}>{l}</li>)}</ul>
        </div>
      )}
      {anomalies && (
        <div aria-live="polite">
          <p><strong>{anomalies.metric_label}:</strong> {anomalies.anomalies.length === 0 ? "no unusual months found." : `${anomalies.anomalies.length} unusual point(s).`}</p>
          {anomalies.anomalies.length > 0 && (
            <ul>
              {anomalies.anomalies.map((a) => (
                <li key={`${a.product}-${a.month}`}>
                  {a.month} · {a.product}: {a.value.toLocaleString()} ({a.direction} median {a.series_median.toLocaleString()}, z {a.robust_z})
                </li>
              ))}
            </ul>
          )}
          <p className="insight-method">Method: {anomalies.method}; flagged at |z| ≥ {anomalies.threshold}.</p>
          <ul>{anomalies.limitations.map((l) => <li key={l}>{l}</li>)}</ul>
        </div>
      )}
    </section>
  );
}
