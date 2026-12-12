# Pulse product overview

## Status and source

This working product brief is based on the public product page reviewed on 2026-11-30. It describes intended behavior, not proof of implementation or production readiness. See https://www.agentivex.online/agents/pulse.

## Users and outcome

Analytics assistant that answers natural-language business questions with visible queries, dashboards, metric explanations, anomaly alerts, and scheduled reports.

## Phase 1 implementation

The first local MVP uses a deterministic synthetic monthly-sales dataset with 36 product-month records. It supports total gross revenue, monthly gross revenue, highest-revenue product, aggregate return rate, and the latest month-over-month revenue comparison. A fixed rule matcher accepts only these question types; unsupported and causal questions are rejected rather than guessed.

Results are computed in process from synthetic records. The SQL text is an illustrative preview only and is never executed. No warehouse, customer data, model, scheduler, alert destination, authentication, or persistence is connected.
Metric formulas, the sample schema, and data-quality checks are documented in the [Phase 1 data contract](../architecture/data-contract.md).

## Primary workflows

- Connect an approved data source with read-only credentials and map the schema.
- Confirm metric definitions and workspace access before query generation.
- Validate and execute a bounded query; return result, assumptions, and query; route alerts to authorized recipients.

## Guardrails and non-goals

- Read-only database identities; no generated query may bypass database authorization.
- Show query and assumptions; enforce statement allowlists/validation, row/byte/time limits, and cost controls.
- Flag small samples, missing data, and quality issues.
- Phase 1 has no database connector or SQL execution; its fixed query previews must remain labeled unexecuted.
- Label all demo values synthetic; do not imply that sample metrics are customer results or production analytics.
- Describe metric definitions and denominators; do not claim a metric change was caused by a particular event.

## Acceptance conditions

- The user can review inputs, evidence, output, and uncertainty before relying on consequential results.
- Every action is authorized for the current workspace and actor; cross-tenant access is denied and tested.
- External effects are disabled by default until the product owner approves a scoped policy and human-review path.
- Failures, incomplete data, and escalation are visible; retries do not duplicate irreversible work.
- Domain evaluation uses reviewed synthetic cases and named acceptance thresholds.

## Implementation update (2026-12-12)

The local demo adds a change breakdown (`POST /api/change-breakdown`) that splits a metric's change between two months by product, and anomaly flags (`GET /api/anomalies`) using a robust z-score per product series. Both state their method and that they do not establish causes. See [HANDOFF](../HANDOFF.md).

## Open product decisions

- Select initial warehouses/connectors and define identity propagation and read-only grants.
- Approve metrics ownership, query cost ceilings, and data-quality acceptance thresholds.
