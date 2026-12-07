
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
    B --> C[JWT Authentication]
    C --> D[Orchestrator]

    D --> E[Market Agent]
    D --> F[Risk Agent]
    D --> G[Compliance Agent]

    E --> H[Tool Gateway]
    F --> H
    G --> H

    H --> I[Tool Registry]
    H --> J[Input Validation]
    H --> K[Agent Authorization]
    H --> L[Audit Logging]

    I --> M[Market Data Providers]
    L --> N[SQLAlchemy Database]

    D --> O[Structured Analysis Report]
    O --> B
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

The central design principle is that agents never access registered tools directly. All tool execution passes through a centralized gateway.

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

**Authorization testing:** The current repository lists `tests/test_orchestrator.py` and `tests/test_risk_agent.py`. A dedicated unauthorized-tool-access test should be added to verify gateway permission enforcement independently.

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
<img width="1920" height="932" alt="Screenshot (459)" src="https://github.com/user-attachments/assets/def85570-ceff-45eb-bb36-a005072e1a99" />

![Live dashboard showing Tesla risk analysis](https://github.com/user-attachments/assets/d2a79e8d-a57a-48ed-b143-bbfac9593cd8)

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

### Example Response Structure

The following is an illustrative response structure. Market values and compliance results vary.

```json
{
  "user": "demo",
  "cached": false,
  "result": {
    "summary": "Automated financial intelligence report",
    "details": {
      "market": {
        "price": 410.65,
        "trend": "Bearish",
        "change_percent": -3.32
      },
      "risk": {
        "risk_score": 0.55,
        "assessment": "Moderate risk"
      },
      "compliance": {
        "entity": "Tesla",
        "compliance_status": "Attention Required",
        "flags": []
      }
    }
  }
}
```

### Supported Instruments

The application contains predefined symbol mappings for US and Indian market instruments.

**US market:** Tesla, Apple, NVIDIA, Microsoft, Amazon, Google, Meta, Netflix and Bitcoin.

**Indian market:** TCS, Infosys, Wipro, Reliance, HDFC, ICICI, HCL, Zomato, Paytm, SBI, Adani, Maruti, Kotak, Bajaj, ONGC, Sun Pharma and Tech Mahindra.

Additional mappings include Tata Motors, Tata Steel, Axis Bank, Nifty and Sensex.

Actual availability depends on the selected provider, symbol mapping and API limits. Compliance checks have a separate set of predefined entity rules.

---

## Performance Benchmarks

Benchmarks were measured against the deployed API using sequential PowerShell requests from a client machine over the internet.

Cached and uncached requests were measured separately. These are observed measurements, not a controlled load test.

### Cached Benchmark: 100 Repeated Sequential Requests

| Metric | Result |
|---|---:|
| Successful requests | 100 / 100 |
| Success rate | 100% |
| Median latency | 300.53 ms |
| Average latency | 423.97 ms |
| P95 latency | 868.84 ms |
| Cache hit rate | 99% |

![Cached API benchmark output](https://github.com/user-attachments/assets/e8f16472-773a-4b46-bd6a-c1331556e2f4)

### Uncached Benchmark: 8 Distinct Sequential Queries

| Metric | Result |
|---|---:|
| Fresh successful responses | 6 / 8 |
| HTTP 429 responses | 2 |
| Cache hits | 0 |
| Median latency | 716.32 ms |
| Average latency | 721.66 ms |
| P95 latency | 816.37 ms |

![Uncached API benchmark output](https://github.com/user-attachments/assets/fa272c0a-7efb-4ecd-b2a1-067c1e4eeb87)

The two HTTP 429 responses resulted from the demo's rate limit.

These measurements demonstrate observed response latency and cache behavior. They do not establish concurrent throughput or production capacity.

---

## Getting Started

### Prerequisites

- Python 3.11 or compatible Python version.
- Alpha Vantage API key for US market data.
- Internet connection for external market data providers.
- Docker (optional).

The Docker image uses Python 3.11. The Render deployment runtime should be checked separately against its current build configuration.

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

Run the test suite:

```bash
pytest
```

Last recorded test result: **40 passed, 2 warnings.**

Re-run the test suite before publishing a new release and update the result to match the latest execution.

### Current Test Modules

| Test File | Coverage |
|---|---|
| `tests/test_orchestrator.py` | Agent routing, input sanitization, compliance-only queries and empty-query handling |
| `tests/test_risk_agent.py` | Risk output validation, empty provider responses, unsupported symbols and high-volatility scoring |

Tests use mocked external API responses to avoid depending on live market data services for the covered cases.

Gateway-specific authorization tests should be added as a separate test module.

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
├── .github/
├── requirements.txt
├── pytest.ini
├── Procfile
└── README.md
```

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
- This is a demonstration project, not a financial advisory or trading platform.

---

## Future Improvements

- Add dedicated tests for unauthorized MCP tool access and gateway permission enforcement.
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
