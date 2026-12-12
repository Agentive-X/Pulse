export type ChartPoint = {
  label: string;
  value: number;
};

export type DatasetOverview = {
  dataset_id: string;
  label: string;
  synthetic: boolean;
  record_count: number;
  product_count: number;
  period_start: string;
  period_end: string;
  missing_value_rows: number;
  invalid_rows: number;
  duplicate_keys: number;
};

export type AnalysisResponse = {
  analysis_id: string;
  generated_at: string;
  question: string;
  title: string;
  answer: string;
  metric_label: string;
  metric_value: string;
  chart_type: "line" | "bar" | "none";
  chart_unit: "usd" | "percent";
  series: ChartPoint[];
  rows_considered: number;
  query_preview: string;
  notes: string[];
  limitations: string[];
};

type ErrorDetail = {
  message?: unknown;
};

type ErrorResponse = {
  detail?: unknown;
  message?: unknown;
};

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function errorMessage(payload: unknown, status: number): string {
  if (isRecord(payload)) {
    const body = payload as ErrorResponse;
    if (typeof body.message === "string") {
      return body.message;
    }
    if (isRecord(body.detail)) {
      const detail = body.detail as ErrorDetail;
      if (typeof detail.message === "string") {
        return detail.message;
      }
    }
  }
  return `Pulse request failed with HTTP ${status}.`;
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
  });
  const payload: unknown = await response.json();
  if (!response.ok) {
    throw new Error(errorMessage(payload, response.status));
  }
  return payload as T;
}

export function getDataset(): Promise<DatasetOverview> {
  return requestJson<DatasetOverview>("/api/dataset");
}

export function analyzeQuestion(question: string): Promise<AnalysisResponse> {
  return requestJson<AnalysisResponse>("/api/analyze", {
    method: "POST",
    body: JSON.stringify({ question }),
  });
}

export type Metric = "revenue" | "units" | "orders" | "returned_orders";

export type ChangeBreakdown = {
  metric_label: string;
  from_total: number;
  to_total: number;
  change: number;
  change_percent: number | null;
  contributions: { product: string; from_value: number; to_value: number; change: number; share_of_change_percent: number | null }[];
  summary: string;
  query_preview: string;
  limitations: string[];
};

export type AnomalyReport = {
  metric_label: string;
  method: string;
  threshold: number;
  anomalies: { product: string; month: string; value: number; series_median: number; robust_z: number; direction: "above" | "below" }[];
  limitations: string[];
};

export function getChangeBreakdown(metric: Metric, fromMonth: string, toMonth: string): Promise<ChangeBreakdown> {
  return requestJson<ChangeBreakdown>("/api/change-breakdown", {
    method: "POST",
    body: JSON.stringify({ metric, from_month: fromMonth, to_month: toMonth }),
  });
}

export function getAnomalies(metric: Metric): Promise<AnomalyReport> {
  return requestJson<AnomalyReport>(`/api/anomalies?metric=${encodeURIComponent(metric)}`);
}

export type QueryResult = {
  executed_sql: string;
  table_schema: { name: string; type: string }[];
  columns: string[];
  rows: (string | number | boolean | null)[][];
  row_count: number;
  truncated: boolean;
  elapsed_ms: number;
  limitations: string[];
};

export function runCsvQuery(csvText: string, sql: string): Promise<QueryResult> {
  return requestJson<QueryResult>("/api/query", {
    method: "POST",
    body: JSON.stringify({ csv_text: csvText, sql }),
  });
}
