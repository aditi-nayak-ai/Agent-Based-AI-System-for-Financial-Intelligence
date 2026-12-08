# Agent-Based AI System for Financial Intelligence

A multi-agent financial intelligence backend built with Python and FastAPI. The system coordinates specialized agents to retrieve market data, assess price-movement risk, and evaluate predefined compliance rules.

A centralized tool gateway controls agent access, validates tool inputs, and records execution activity through SQLAlchemy-backed audit logging.

**Live Demo:** [Dashboard](https://agent-based-ai-system-for-financial.onrender.com/dashboard) · [Swagger API Docs](https://agent-based-ai-system-for-financial.onrender.com/docs) · [Live API](https://agent-based-ai-system-for-financial.onrender.com)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi)
![Tests](https://img.shields.io/badge/pytest-40%20passed-brightgreen)
![Render](https://img.shields.io/badge/Hosted%20on-Render-46E3B7)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

> The public demo runs on Render and is rate-limited. If the service has been idle, the first request may take longer because of hosting cold starts.

---

## Table of Contents

- [Architecture](#architecture)
- [Tool Gateway and Security](#tool-gateway-and-security)
- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [Risk Scoring](#risk-scoring)
- [API Usage](#api-usage)
- [Performance Benchmarks](#performance-benchmarks)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Testing](#testing)
- [Project Structure](#project-structure)
- [Limitations](#limitations)
- [Future Improvements](#future-improvements)
- [Contributing](#contributing)
- [License](#license)

---

## Architecture

The application follows a multi-agent architecture with centralized tool execution and access control.

```mermaid
flowchart TD
    A[Client] --> B[FastAPI]
    B --> C{Endpoint}

    C -->|Public demo| D[Rate Limiter]
    D --> E[Demo Analysis]

    C -->|Protected API| F[JWT Authentication]
    F --> G[Authenticated Analysis]

    E --> H[Orchestrator]
    G --> H

    H --> I[Market Agent]
    H --> J[Risk Agent]
    H --> K[Compliance Agent]

    I --> L[Tool Gateway]
    J --> L
    K --> L

    L --> M[Tool Registry]
    L --> N[Input Validation]
    L --> O[Agent Authorization]
    L --> P[Audit Logging]

    M --> Q[Market Data Providers]
    P --> R[SQLAlchemy Database]

    H --> S[Structured Analysis Report]
    S --> B
    B --> A
```

### Agent Responsibilities

| Component | Responsibility |
|---|---|
| Orchestrator | Coordinates agents and combines their results |
| Market Agent | Retrieves market prices, daily changes and trends |
| Risk Agent | Calculates rule-based risk scores and volatility |
| Compliance Agent | Evaluates predefined compliance conditions |
| Tool Gateway | Validates, authorizes and logs tool calls |
| Database | Stores tool execution audit records |

---

## Tool Gateway and Security

The central design principle is that agents never access registered tools directly. All registered tool execution passes through a centralized gateway.
The MCP tool gateway is implemented in the `mcp_server/` directory and provides the controlled interface through which agents access permitted tools.

### Gateway Controls

| Control | Implementation |
|---|---|
| Input validation | Pydantic request schemas |
| Agent authorization | Explicit agent-to-tool permission mapping |
| Audit logging | SQLAlchemy-backed execution records |
| Authentication | JWT-based API authentication |
| Request protection | Input sanitization and demo rate limiting |

### Agent Permissions

| Agent | Authorized Tool |
|---|---|
| MarketAgent | `get_market_data` |
| RiskAgent | `analyze_risk` |
| ComplianceAgent | `get_compliance_data` |

Unauthorized tool execution raises Python's `PermissionError`. The denied attempt is recorded in the audit log using a `DENIED:<tool_name>` entry before the exception is raised.

Unknown tool names raise `ValueError`.

---

## Key Features

- **Multi-agent orchestration:** Coordinates Market, Risk and Compliance agents.
- **Centralized tool gateway:** Controls tool access through schema validation and per-agent permissions.
- **Market data integration:** Uses Alpha Vantage and Yahoo Finance.
- **Explainable risk scoring:** Applies predefined thresholds to daily price movements.
- **Historical volatility:** Calculates annualized volatility using historical returns.
- **Compliance evaluation:** Applies predefined entity-specific compliance conditions.
- **Audit logging:** Records agent activity and tool execution details.
- **JWT authentication:** Protects authenticated API endpoints.
- **Caching:** Avoids repeating identical requests during the cache window.
- **Rate limiting:** Restricts public demo requests.
- **REST API:** Provides FastAPI endpoints and Swagger documentation.
- **Live dashboard:** Provides a browser-based financial analysis interface.

---

## Tech Stack

| Layer | Technologies |
|---|---|
| Language | Python |
| Backend | FastAPI, Pydantic |
| Agent architecture | Multi-agent orchestration |
| Tool governance | Centralized tool gateway |
| Authentication | JWT, OAuth2PasswordBearer |
| Database | SQLite, SQLAlchemy |
| Market data | Alpha Vantage, Yahoo Finance, yfinance |
| Testing | pytest, unittest.mock |
| Deployment | Render |
| Containerization | Docker, Docker Compose |
| Benchmarking | PowerShell, System.Diagnostics.Stopwatch |

---

## Risk Scoring

Risk scores are calculated using predefined thresholds based on absolute daily percentage price changes.

The scoring system is rule-based rather than a trained machine-learning prediction model.

| Absolute Daily Change | Risk Score |
|---|---:|
| Below 1% | 0.20 |
| 1% to below 2% | 0.35 |
| 2% to below 4% | 0.55 |
| 4% to below 6% | 0.72 |
| 6% or above | 0.88 |

Historical volatility is calculated separately using daily closing-price returns and annualized using the square root of 252 trading days.

---

## API Usage

### Live Endpoints

| Method | Endpoint | Access |
|---|---|---|
| GET | `/` | Public |
| GET | `/dashboard` | Public |
| POST | `/login` | Public authentication |
| POST | `/demo/analyze` | Public, rate-limited |
| POST | `/analyze` | JWT protected |
| GET | `/docs` | Swagger documentation |

### Live Dashboard

<img width="1920" height="932" alt="alt="Financial intelligence dashboard displaying market analysis and risk information"" src="https://github.com/user-attachments/assets/def85570-ceff-45eb-bb36-a005072e1a99" />
<img width="1920" height="1080" alt="Screenshot (460)" src="https://github.com/user-attachments/assets/b47824ad-e309-4faa-91aa-47e9eb4e5cd8" />

### Public Demo Request

The `/demo/analyze` endpoint does not require authentication.

**cURL:**

```bash
curl -X POST "https://agent-based-ai-system-for-financial.onrender.com/demo/analyze" \
  -H "Content-Type: application/json" \
  -d '{"query":"Analyze Tesla stock risk"}'
```

**PowerShell:**

```powershell
$body = '{"query":"Analyze Tesla stock risk"}'

Invoke-RestMethod `
  -Uri "https://agent-based-ai-system-for-financial.onrender.com/demo/analyze" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body
```

Public demo limits:

- Maximum query length: 100 characters.
- Per-IP limit: 6 requests per minute.
- Global limit: 30 requests per minute.
- Cache duration: 120 seconds.
- Maximum cache entries: 200.

### JWT Authentication

The authenticated endpoint is `/analyze`.

Configure `ADMIN_USERNAME` and `ADMIN_PASSWORD` in your environment.

**Obtain an access token:**

```bash
curl -X POST "http://127.0.0.1:8000/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"your_username","password":"your_password"}'
```

Example response:

```json
{
  "access_token": "your_jwt_token",
  "token_type": "bearer"
}
```

**Call the protected endpoint:**

```bash
curl -X POST "http://127.0.0.1:8000/analyze" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{"query":"Analyze Tesla stock risk"}'
```

JWT tokens expire after 60 minutes.

If administrator credentials are not configured, login is disabled.

### Example API Response

The following is a sample response from the live demo API. Market prices and risk metrics are time-sensitive and may change with each request.

```json
{
  "user": "demo",
  "cached": true,
  "result": {
    "summary": "Automated financial intelligence report",
    "details": {
      "market": {
        "symbol": "TSLA",
        "price": 368.12,
        "change_percent": -10.36,
        "trend": "Bearish",
        "volume": 73140997,
        "day_high": 371.6,
        "day_low": 357.695,
        "currency": "USD",
        "exchange": "NASDAQ/NYSE",
        "data_source": "Yahoo Finance (Real-time)"
      },
      "risk": {
        "instrument": "TSLA",
        "market": "NASDAQ/NYSE (US)",
        "price": 368.12,
        "currency": "USD $",
        "change_percent": -10.36,
        "risk_score": 0.88,
        "volatility": "High",
        "assessment": "High daily price movement",
        "risk_score_basis": "absolute_daily_price_change",
        "historical_volatility": 0.545278,
        "historical_volatility_percent": 54.53,
        "historical_volatility_source": "Yahoo Finance",
        "data_source": "Yahoo Finance"
      }
    }
  }
}
```
Screenshot
Is JSON ke neeche apna PowerShell API response screenshot add kar sakti ho:
### Live API response showing Tesla market data and risk analysis
<img width="1920" height="1080" alt="Screenshot (465)" src="https://github.com/user-attachments/assets/e91682d5-3ea7-40cf-83b1-d8890a1d04b0" />

`cached: true`  indicates that the response was served from the cache.


This is a structural example, not a complete live response. Actual fields and values depend on the API response.

### Supported Instruments

The application uses predefined symbol mappings for supported US and Indian market instruments.

Supported instruments include selected US equities, Indian equities, Bitcoin, and market indices.

Instrument availability depends on the configured symbol mapping, market-data provider, and API limits. Compliance checks use a separate set of predefined entity rules.

---

## Performance Benchmarks

Benchmarks were measured against the deployed API using sequential PowerShell requests from a client machine over the internet.

Cached and uncached requests were measured separately. These are observed measurements, not a controlled load test.

### Cached Benchmark: 100 Repeated Sequential Requests

| Metric | Result |
|---|---|
| Total requests | 100 |
| Successful requests | 100 / 100 |
| Success rate | 100% |
| Cache hits | 99 |
| Cache misses | 1 |
| Cache hit rate | 99% |
| Median latency | 289.29 ms |
| Average latency | 325.68 ms |
| P95 latency | 358.83 ms |

![Cached API benchmark output](https://github.com/user-attachments/assets/e8f16472-773a-4b46-bd6a-c1331556e2f4)

### Uncached Benchmark: 8 Distinct Sequential Queries

| Metric | Result |
|---|---|
| Total requests | 8 |
| Fresh successful responses | 6 / 8 |
| HTTP 429 responses | 2 |
| HTTP success rate | 75% |
| Cache hits | 0 |
| Median latency | 704.94 ms |
| Average latency | 856.79 ms |
| P95 latency | 1211.32 ms |

![Uncached API benchmark output](https://github.com/user-attachments/assets/fa272c0a-7efb-4ecd-b2a1-067c1e4eeb87)

The two HTTP 429 responses came from the demo's per-IP limit of 6 requests per minute: the first six requests succeeded and the last two were rejected. With only six successful samples, P95 equals the slowest response, and two requests (the first and the fourth) were noticeably slower than the rest.

These measurements show observed response latency and cache behavior. They do not establish concurrent throughput or production capacity.

## Getting Started

### Prerequisites

- Python 3.11 or compatible Python version.
- Alpha Vantage API key for US market data.
- Internet connection for external market data providers.
- Docker (optional).

The Docker image uses Python 3.11. The Render deployment currently builds with Python 3.13.4 (Render's default).

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/aditi-nayak-ai/Agent-Based-AI-System-for-Financial-Intelligence.git

cd Agent-Based-AI-System-for-Financial-Intelligence
```

**2. Create a virtual environment**

```bash
python -m venv venv
```

Activate it:

```bash
# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables**

Create a `.env` file in the project root.

**5. Initialize the database**

```bash
python db/init_db.py
```

**6. Start the application**

```bash
uvicorn api.main:app --reload
```

Open:

- Dashboard: http://127.0.0.1:8000/dashboard
- Swagger: http://127.0.0.1:8000/docs
- API: http://127.0.0.1:8000

### Docker Installation

The repository includes Docker and Docker Compose configuration.

```bash
docker-compose -f docker/docker-compose.yml up --build
```

Check the Compose configuration for expected environment variables and service settings before running it.

---

## Configuration

Create a `.env` file in the project root.

| Variable | Description | Default |
|---|---|---|
| `ALPHAVANTAGE_API_KEY` | Alpha Vantage API key for US market data | Not set |
| `SECRET_KEY` | Secret used to sign and verify JWT tokens | Randomly generated if unset |
| `ADMIN_USERNAME` | Administrator login username | Not set |
| `ADMIN_PASSWORD` | Administrator login password | Not set |
| `ALLOWED_ORIGINS` | Comma-separated allowed CORS origins | `http://localhost:8000,http://127.0.0.1:8000` |
| `DATABASE_URL` | SQLAlchemy database connection string | `sqlite:///./finance_ai.db` |

### Example Environment Configuration

```env
ALPHAVANTAGE_API_KEY=your_alpha_vantage_key

SECRET_KEY=replace_with_a_long_random_secret

ADMIN_USERNAME=your_admin_username
ADMIN_PASSWORD=your_strong_admin_password

ALLOWED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000

DATABASE_URL=sqlite:///./finance_ai.db
```

**Security notes:**

- Never commit your actual `.env` file or API credentials.
- Set a persistent `SECRET_KEY` in production.
- Use strong administrator credentials.
- Restrict `ALLOWED_ORIGINS` to trusted frontend origins.

---

## Testing

Run the test suite from the project root:

```bash
python -m pytest
```

### Latest Test Results

- **40 tests passed**
- **0 tests failed**
- **2 warnings**
- **Execution time:** 3.18 seconds
- **Test framework:** pytest

The warnings were deprecation warnings from dependencies and did not cause test failures.
### Test Execution Evidence
## Pytest results                                                    
<img width="1920" height="1080" alt="Screenshot (464)" src="https://github.com/user-attachments/assets/39527623-e824-4246-b52c-b54bb81aef2f" />

### Test Modules

| Test File | Purpose |
|---|---|
| `tests/test_demo_endpoint.py` | Demo endpoint tests |
| `tests/test_governance_and_auth.py` | Governance and authentication tests |
| `tests/test_historical_volatility.py` | Historical volatility tests |
| `tests/test_orchestrator.py` | Orchestrator tests |
| `tests/test_risk_agent.py` | Risk agent tests |
| `tests/test_us_fallback.py` | US market fallback tests |

Tests use mocked external API responses where applicable to avoid depending entirely on live market data services.

Re-run the test suite before publishing a new release and update these results to match the latest execution.

---

## Project Structure

```text
Agent-Based-AI-System-for-Financial-Intelligence/
│
├── agents/
├── api/
├── db/
├── mcp_server/
├── utils/
├── tests/
├── docker/
├── static/
├── evals/
├── benchmarks/
│   ├── cached_api_benchmark.ps1
│   └── uncached_api_benchmark.ps1
├── docs/
│   ├── cached-benchmark.png
│   ├── uncached-benchmark.png
│   ├── dashboard-analysis.png
│   └── test-results.png
├── .github/
├── requirements.txt
├── pytest.ini
├── Procfile
└── README.md
```

The benchmark script filenames and directory structure should match the actual repository contents.

---

## Limitations

- Market data depends on third-party providers and their availability and rate limits.
- Alpha Vantage's free tier has restrictive request limits.
- Risk scores use predefined thresholds rather than a trained predictive model.
- Compliance checks use predefined rules and do not cover every financial regulation.
- The public demo has request and cache limits.
- SQLite is used by default; PostgreSQL can be configured through `DATABASE_URL`.
- Benchmark results are based on sequential requests, not concurrent load testing.
- The hosted application may experience cold starts.
- The dashboard's agent pipeline is illustrative and does not represent live execution events.
- This is a demonstration project, not a financial advisory or trading platform.

---

## Future Improvements

- Add dedicated tests for unauthorized tool access and gateway permission enforcement.
- Expand automated API and integration testing.
- Introduce concurrent load testing.
- Improve market-data provider fallback and failure handling.
- Add persistent caching and monitoring.
- Extend compliance rules with updated regulatory data.
- Explore PostgreSQL deployment for more demanding workloads.

---

## Contributing

Contributions and suggestions are welcome.

1. Fork the repository.
2. Create a feature branch:

```bash
git checkout -b feature/your-change
```

3. Implement your changes and add or update tests.
4. Run the test suite:

```bash
pytest
```

5. Submit a pull request describing your changes.

---

## License

This project is licensed under the [MIT License](LICENSE).

---

*For educational and technical demonstration purposes only. This project does not provide investment advice or guarantee financial outcomes.*

**Author:** Aditi Nayak

[GitHub](https://github.com/aditi-nayak-ai) · [Portfolio](https://aditi-nayak-ai.github.io/Portfolio/)
