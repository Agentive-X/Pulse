# Pulse

![Pulse logo](https://www.agentivex.online/agent-logos/pulse.png)

**Analytics Agent by [AgentiveX](https://www.agentivex.online/)**

Pulse is intended to answer data questions in plain English, show the query behind each answer, build dashboards, and explain metric changes.

## Phase 1 local demo

This repository currently provides a local-only demonstrator using a deterministic synthetic monthly-sales dataset. It supports a small, explicit set of metrics and renders evidence, chart series, limitations, and SQL-shaped previews.

- No real warehouse, connector, uploaded dataset, or customer data.
- No database connection, SQL engine, or query execution. SQL text is illustrative only.
- Change breakdowns between two months (product contributions, not causes) and anomaly flags (robust z-score) are available; see [docs/HANDOFF.md](docs/HANDOFF.md).
- No AI/model provider, alert delivery, scheduled reports, authentication, or persistence.
- Unsupported questions are rejected; the demo does not infer causes or forecasts.

## Project structure

```text
apps/
  web/                 React + Vite + TypeScript local UI
services/
  api/
    app/               FastAPI endpoints and deterministic analytics
    tests/             API and metric behavior tests
docs/
  architecture/        System design and synthetic data contract
  operations/          Local operation and production-readiness gates
  product/             Product scope and phase boundaries
  security/            Security baseline and risk notes
```

## Local setup

Requirements: Python 3.11+ and Node.js 22+.

Create the project-local Python environment and install its pinned dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r services\api\requirements.txt
```

Install the web dependencies:

```powershell
Set-Location apps\web
npm ci
Set-Location ..\..
```

Run the API and web app in separate terminals from the repository root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn services.api.app.main:app --host 127.0.0.1 --port 8001
```

```powershell
Set-Location apps\web
npm run dev
```

Open `http://127.0.0.1:5174`. The local Vite server proxies `/api` to the loopback API on port 8001.

## Checks

```powershell
.\.venv\Scripts\python.exe -m pytest services\api\tests
Set-Location apps\web
npm ci
npm run build
```

## Documentation

- [Product overview](docs/product/overview.md)
- [Architecture](docs/architecture/overview.md)
- [Synthetic data contract](docs/architecture/data-contract.md)
- [Security baseline](docs/security/baseline.md)
- [Operations readiness](docs/operations/readiness.md)
- [Contributing](CONTRIBUTING.md)
- [Security reporting](SECURITY.md)

## Support

For help, visit [saadmaz.com/contact](https://saadmaz.com/contact) or email [hello@saadmaz.com](mailto:hello@saadmaz.com).

## License

No license file is included at this time.
