# Pulse architecture

## Status

Target architecture brief, not an implementation or compliance assertion. Keep this document synchronized with the actual deployment and approved product scope.

## Current repository evidence

The local MVP contains a React/Vite/TypeScript UI and a FastAPI API. The API computes a small set of deterministic metrics from a fixed synthetic Python dataset. It uses no database, SQL engine, model provider, external network call, or persistence.

## Phase 1 request flow

1. The browser requests the synthetic dataset summary and submits a bounded natural-language question to the loopback API.
2. The API applies fixed, allowlisted question rules; unsupported questions return an explicit validation error.
3. Deterministic Python aggregations compute the requested metric from 36 synthetic product-month records.
4. The response includes the metric, chart series, record count, assumptions, and a matching illustrative SQL preview clearly labeled as not executed.

The dataset quality summary reports missing-value rows, invalid rows, and duplicate month/product keys. No user-provided data is accepted or stored.

See the [synthetic data contract](data-contract.md) for field and metric definitions.

## Target service boundary

This product owns its domain workflow, API/UI, data model, evaluations, and product-specific integrations. Shared identity, authorization, model access, approvals, audit, and handoff capabilities are proposed platform contracts; no runtime dependency is assumed until it is implemented, versioned, and reviewed.

## Future production request flow (target only)

The following target flow is not implemented by the local Phase 1 demo.

1. Authenticate and resolve workspace, role, product entitlement, and current policy.
2. Validate and classify the request; retrieve only tenant-authorized evidence.
3. Execute a versioned workflow using allowlisted models and tools; treat user documents and connector output as untrusted.
4. Validate the output and preserve required evidence/provenance.
5. Pause for approval before consequential external effects; reauthorize at execution time.
6. Record actor, workspace, workflow/policy/model versions, approval, outcome, and correlation ID with sensitive payloads minimized.

## Product-specific data and controls

Customer schemas, business metrics, query results, and possibly sensitive personal/business records. Enforce row/column permissions at the source, isolate tenants, and redact query/result telemetry.

The Phase 1 demo contains no customer data or tenant context. The synthetic dataset is generated locally by the API and is not configurable through the request surface.

## Dependencies and failure behavior

Use explicit timeouts, bounded retries, idempotency for external actions, and visible escalation for unrecoverable failures. Model/provider outages must not silently produce success-shaped responses. Define degraded behavior and rollback before enabling a live integration.

## Not yet specified

First warehouse, connector identity propagation, query execution controls, metric ownership, alerting/scheduling providers, cloud topology, shared runtime contracts, data residency/retention, SLOs, and operational owners remain open until approved in the organization architecture and product decisions.
