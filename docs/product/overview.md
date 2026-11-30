# Pulse product overview

## Status and source

This working product brief is based on the public product page reviewed on 2026-11-30. It describes intended behavior, not proof of implementation or production readiness. See https://www.agentivex.online/agents/pulse.

## Users and outcome

Analytics assistant that answers natural-language business questions with visible queries, dashboards, metric explanations, anomaly alerts, and scheduled reports.

## Primary workflows

- Connect an approved data source with read-only credentials and map the schema.
- Confirm metric definitions and workspace access before query generation.
- Validate and execute a bounded query; return result, assumptions, and query; route alerts to authorized recipients.

## Guardrails and non-goals

- Read-only database identities; no generated query may bypass database authorization.
- Show query and assumptions; enforce statement allowlists/validation, row/byte/time limits, and cost controls.
- Flag small samples, missing data, and quality issues.

## Acceptance conditions

- The user can review inputs, evidence, output, and uncertainty before relying on consequential results.
- Every action is authorized for the current workspace and actor; cross-tenant access is denied and tested.
- External effects are disabled by default until the product owner approves a scoped policy and human-review path.
- Failures, incomplete data, and escalation are visible; retries do not duplicate irreversible work.
- Domain evaluation uses reviewed synthetic cases and named acceptance thresholds.

## Open product decisions

- Select initial warehouses/connectors and define identity propagation and read-only grants.
- Approve metrics ownership, query cost ceilings, and data-quality acceptance thresholds.
