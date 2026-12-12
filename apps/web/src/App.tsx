import { useEffect, useState, type FormEvent } from "react";
import { analyzeQuestion, getDataset, type AnalysisResponse, type DatasetOverview } from "./api";
import { ChangeInsightsPanel } from "./ChangeInsightsPanel";
import { CsvQueryPanel } from "./CsvQueryPanel";
import { Chart } from "./Chart";

const EXAMPLES = [
  "Show total revenue",
  "Show revenue by month",
  "Which product had the highest revenue?",
  "What is the return rate?",
  "How did revenue change month over month?",
];

export function App() {
  const [dataset, setDataset] = useState<DatasetOverview | null>(null);
  const [datasetError, setDatasetError] = useState<string | null>(null);
  const [question, setQuestion] = useState(EXAMPLES[1]);
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    let active = true;
    getDataset()
      .then((result) => {
        if (active) {
          setDataset(result);
          setDatasetError(null);
        }
      })
      .catch((cause: unknown) => {
        if (active) {
          setDatasetError(
            cause instanceof Error ? cause.message : "Could not load the demo dataset.",
          );
        }
      });
    return () => {
      active = false;
    };
  }, []);

  async function submitQuestion(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    setAnalysis(null);
    try {
      setAnalysis(await analyzeQuestion(question));
    } catch (cause: unknown) {
      setError(cause instanceof Error ? cause.message : "Analysis request failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page-shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="Pulse home">
          <span className="brand-mark" aria-hidden="true">P</span>
          <span>Pulse</span>
        </a>
        <span className="environment-tag">LOCAL DEMO</span>
      </header>

      <section className="intro">
        <p className="eyebrow">Analytics, with the evidence in view</p>
        <h1>Ask a question.<br /><span>See how the answer was derived.</span></h1>
        <p className="intro-copy">
          Explore a fixed synthetic sales dataset. Results are descriptive, transparent,
          and deliberately limited to supported metrics.
        </p>
      </section>

      <section className="dataset-card" aria-labelledby="dataset-title">
        <div>
          <p className="eyebrow">CURRENT DATASET</p>
          <h2 id="dataset-title">{dataset?.label ?? "Loading synthetic dataset"}</h2>
          {datasetError ? (
            <p className="error-text" role="alert">{datasetError}</p>
          ) : dataset ? (
            <p className="dataset-meta">
              {dataset.record_count} records · {dataset.product_count} products ·{" "}
              {dataset.period_start} to {dataset.period_end}
            </p>
          ) : (
            <p className="dataset-meta">Connecting to the local demo API…</p>
          )}
        </div>
        <div className="quality-summary">
          <span className="quality-dot" aria-hidden="true" />
          {dataset
            ? `${dataset.missing_value_rows} missing · ${dataset.invalid_rows} invalid · ${dataset.duplicate_keys} duplicate keys`
            : "Data quality summary pending"}
        </div>
      </section>

      <section className="workspace">
        <form className="question-card" onSubmit={submitQuestion}>
          <label htmlFor="question">Ask about this dataset</label>
          <textarea
            id="question"
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            minLength={8}
            maxLength={300}
            rows={3}
            required
            disabled={loading}
          />
          <div className="question-actions">
            <p>Only the example metric types below are supported in this phase.</p>
            <button type="submit" disabled={loading || !dataset}>
              {loading ? "Analyzing…" : "Analyze"}
            </button>
          </div>
          <div className="example-list" aria-label="Example questions">
            {EXAMPLES.map((example) => (
              <button
                className="example-chip"
                key={example}
                type="button"
                onClick={() => setQuestion(example)}
                disabled={loading}
              >
                {example}
              </button>
            ))}
          </div>
          {error && <p className="error-text" role="alert">{error}</p>}
        </form>

        <aside className="scope-card">
          <p className="eyebrow">PHASE 1 BOUNDARY</p>
          <h2>Synthetic data only</h2>
          <ul>
            <li>No warehouse or customer-data connection</li>
            <li>No SQL engine: query text is a preview, not executed</li>
            <li>No AI model, persistence, alerts, or scheduled reports</li>
          </ul>
        </aside>
      </section>

      {analysis && (
        <section className="result-card" aria-live="polite">
          <div className="result-heading">
            <div>
              <p className="eyebrow">ANALYSIS RESULT</p>
              <h2>{analysis.title}</h2>
            </div>
            <div className="metric">
              <span>{analysis.metric_label}</span>
              <strong>{analysis.metric_value}</strong>
            </div>
          </div>
          <p className="answer-text">{analysis.answer}</p>
          <Chart
            type={analysis.chart_type}
            unit={analysis.chart_unit}
            title={analysis.title}
            series={analysis.series}
          />
          <div className="evidence-grid">
            <section>
              <h3>How this was calculated</h3>
              <ul>
                {analysis.notes.map((note) => <li key={note}>{note}</li>)}
              </ul>
            </section>
            <section>
              <h3>Limitations</h3>
              <ul>
                {analysis.limitations.map((limitation) => (
                  <li key={limitation}>{limitation}</li>
                ))}
              </ul>
            </section>
          </div>
          <details className="query-details">
            <summary>
              SQL preview <span>Not executed</span>
            </summary>
            <pre><code>{analysis.query_preview}</code></pre>
          </details>
          <p className="result-meta">
            {analysis.rows_considered} synthetic records considered ·{" "}
            {new Date(analysis.generated_at).toLocaleString()}
          </p>
        </section>
      )}

      <footer>
        <span>Pulse Phase 1 · Local synthetic-data demonstrator</span>
        <span>Do not treat demo values as business or customer results.</span>
      </footer>
      <ChangeInsightsPanel />
      <CsvQueryPanel />
    </main>
  );
}
