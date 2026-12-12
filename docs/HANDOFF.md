# Pulse handoff and plan

Last updated: 2026-12-12

## Source of truth

Public page: https://www.agentivex.online/agents/pulse. Pulse is the Analytics Agent: answers data questions in plain English, builds dashboards, explains what changed in metrics, sends anomaly alerts and scheduled reports, and shows the query every time. Guardrails: read-only data access, show the query and assumptions, enforce tenant and row-level access, bound query cost.

## Plan

| # | Step | Status |
|---|---|---|
| 1 | Rule-matched questions over a synthetic sales dataset with chart and SQL preview. | Done (earlier PR) |
| 2 | **Change breakdown** (`POST /api/change-breakdown`): delta between two months and each product's contribution (sums exactly to the total), with SQL preview and an explicit "contribution is not causation" limitation. | Done (PR feat/pulse-change-and-anomalies) |
| 3 | **Anomaly flags** (`GET /api/anomalies`): robust z-score (median/MAD) per product series, method and threshold shown. | Done (same PR) |
| 4 | Real query execution against an embedded engine (DuckDB) on uploaded CSVs: read-only, row/time limits, the executed SQL returned with results. | Next |
| 5 | Natural-language to SQL with a model, constrained to a semantic layer of approved metrics; every answer shows the executed query. | Next (needs model provider approval) |
| 6 | Warehouse connectors (read-only grants, identity propagation), scheduled reports, alert delivery. | Blocked on owner (warehouses, cost ceilings) |

## Verification (2026-12-12)

- `python -m pytest services/api/tests`: 14 passed (9 existing + 5 new).
- `npm run build` in `apps/web` (includes typecheck): passed.
- Not verified: browser UI.

## Known gaps

- The synthetic data has no anomalies at the default threshold, so the anomaly view normally reports none; the injected-spike test covers detection.
- Breakdowns are by product only; other dimensions arrive with step 4.

## Open decisions for the owner

1. First warehouse/connector and the read-only identity model.
2. Metric definitions owner, query cost ceilings, alert channels.
