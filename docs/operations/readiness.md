# Operations readiness

## Current status

The repository includes a local-only synthetic-data demonstrator. Production readiness is not established; no warehouse, identity provider, persistence, alerting, scheduler, or deployment is configured.

## Local MVP

- Start the API bound to loopback on port 8001 and the Vite UI on port 5174.
- The UI proxies `/api` to the local API; no public service or external provider is contacted.
- The API has health, dataset-summary, and bounded analysis endpoints. Unsupported questions fail explicitly.
- SQL shown in the UI is illustrative and never executed. Do not treat demo values as business or customer data.

## Before any production launch

- Assign service, security, privacy, and domain owners; approve data flows and retention/deletion.
- Document environments, configuration names, secret sources, deployment steps, and access boundaries.
- Define SLOs, health/readiness checks, dashboards, alerts, support escalation, and cost limits.
- Exercise backup restoration, incident response, credential revocation, rollback, and provider outage behavior.
- Validate accessibility and user-visible escalation/approval flows.
- Complete product-specific safety, security, and domain acceptance in a non-production environment.
- Confirm production external actions are disabled until required approvals and guardrails are proven.

## Runbook links

No product runbook exists yet; connector lifecycle, query limits, and incident-response procedures are phase gates.

## Release status

Do not infer production readiness from a successful build, a marketing page, or a passing local test. Record evidence, reviewers, known limitations, and rollback criteria for each release.
