# Agent-Based AI System for Financial Intelligence

An agent-based financial intelligence backend built with Python and FastAPI. Specialized agents analyze market data, assess price-movement risk, and check rule-based compliance conditions. All tool calls pass through a centralized gateway that validates inputs, enforces agent permissions, and records execution logs.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-40%20passed-brightgreen)
![Hosted on Render](https://img.shields.io/badge/Hosted%20on-Render-46E3B7)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**[Live Dashboard](https://agent-based-ai-system-for-financial.onrender.com/dashboard)** · **[Swagger API Docs](https://agent-based-ai-system-for-financial.onrender.com/docs)** · **[Live API](https://agent-based-ai-system-for-financial.onrender.com)**

> The demo runs on a hosted service and is rate-limited to a few requests per minute. If it has been idle, the first request may be slow.

## Table of Contents

- [Tool Gateway](#tool-gateway)
- [Architecture](#architecture)
- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [Risk Scoring](#risk-scoring)
- [Usage](#usage)
- [Performance Benchmarks](#performance-benchmarks)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Testing](#testing)
- [Project Structure](#project-structure)
- [Limitations](#limitations)
- [Future Improvements](#future-improvements)
- [Contributing](#contributing)
- [License](#license)

## Tool Gateway

The central design decision: **agents never call tools directly.** Every tool call goes through the gateway, which provides three controls.

| Control | What it does |
|---|---|
| Input validation | Tools are registered with schemas, and inputs are validated before execution |
| Agent authorization | Each agent can only use the tools it has been granted |
| Audit logging | Each tool execution is recorded for traceability (agent, tool, payload, timestamp) |

Why it matters: tool access is controlled in one place, so agent behavior is reviewable and a misbehaving agent cannot reach data sources it was not granted.

- Unauthorized tool call behavior: [PLACEHOLDER: what the gateway returns/raises when an agent calls a tool it is not allowed to use]
- Test covering unauthorized access: [PLACEHOLDER: test file and name]

## Architecture

```mermaid
flowchart TD
    A[Client] --> B[FastAPI]
    B --> C[Orchestrator]

    C --> D[Market Agent]
    C --> E[Risk Agent]
    C --> F[Compliance Agent]

    D <--> G[Tool Gateway]
    E <--> G
    F <--> G

    G --> H[Market Data Providers]
    G --> I[Input Validation]
    G --> J[Agent Authorization]
    G --> K[Audit Logging]

    C --> L[Structured Analysis Response]
    L --> B
    B --> A
```

Agents request tools through the gateway and receive results back through it. The orchestrator combines the agents' outputs into one structured response.

## Key Features

- **Orchestrator plus three agents:** Market, Risk and Compliance, each with one responsibility
- **Central Tool Gateway:** schema validation, per-agent permissions and audit logging
- **Market data:** Alpha Vantage and Yahoo Finance
- **Rule-based risk scoring:** transparent thresholds, plus annualized historical volatility
- **Rule-based compliance flags:** predefined conditions only
- **Caching and rate limiting** on the public demo endpoint
- **REST API** with auto-generated OpenAPI documentation, and a small live dashboard

| Component | Responsibility |
|---|---|
| Orchestrator | Coordinates the analysis workflow and combines results |
| Market Agent | Retrieves and processes market information |
| Risk Agent | Calculates rule-based price-movement risk |
| Compliance Agent | Checks defined compliance conditions |
| Tool Gateway | Validates, authorizes and logs tool calls |
| Cache | Avoids repeating identical requests when cached data is available |

## Tech Stack

- **Language / framework:** Python, FastAPI, Pydantic
- **Market data:** Alpha Vantage, Yahoo Finance (`yfinance`)
- **Testing:** pytest
- **Deployment:** Render
- **Benchmarking:** PowerShell, `System.Diagnostics.Stopwatch`
- Other (JWT auth, SQLAlchemy audit storage, Docker): [PLACEHOLDER: confirm each is used in the code before listing]

## Risk Scoring

Scores come from transparent thresholds on the absolute daily price change, so any score can be traced to its input. This is not a machine-learning prediction.

| Absolute daily change | Risk score |
|---|---|
| Below 1% | 0.20 |
| 1% to below 2% | 0.35 |
| 2% to below 4% | 0.55 |
| 4% to below 6% | 0.72 |
| 6% or above | 0.88 |

Historical volatility is calculated separately from daily closing-price returns and annualized with the square root of 252 trading days.

## Usage

### Try the live demo

![Live dashboard showing a Tesla risk analysis](<img width="1920" height="1080" alt="Screenshot (450)" src="https://github.com/user-attachments/assets/d2a79e8d-a57a-48ed-b143-bbfac9593cd8" />)

### Call the API

`POST /demo/analyze` is public and rate-limited (no login). Protected endpoints require JWT authentication: [PLACEHOLDER: list protected endpoints and how to obtain a token].

```bash
curl -X POST https://agent-based-ai-system-for-financial.onrender.com/demo/analyze \
  -H "Content-Type: application/json" \
  -d '{"query":"Analyze Tesla stock risk"}'
```

```powershell
$body = '{"query":"Analyze Tesla stock risk"}'
Invoke-RestMethod `
    -Uri "https://agent-based-ai-system-for-financial.onrender.com/demo/analyze" `
    -Method POST -ContentType "application/json" -Body $body
```

Abridged response (structure from a live run; values vary with the market):

```json
{
  "user": "demo",
  "cached": false,
  "result": {
    "summary": "Automated financial intelligence report",
    "details": {
      "market": { "price": 410.65, "trend": "Bearish", "change_percent": -3.32, "day_high": 424.57, "day_low": 408.35 },
      "risk": { "risk_score": 0.55, "assessment": "Moderate risk – monitor for fluctuations" },
      "compliance": { "...": "[PLACEHOLDER: paste real compliance block]" }
    }
  }
}
```

Replace the compliance block with a real response before publishing.

**Supported assets (25):** Tesla, Apple, NVDA, Microsoft, Amazon, Google, Meta, Netflix, Bitcoin; TCS, Infosys, Wipro, Reliance, HDFC, ICICI, HCL, Zomato, SBI, Adani, Maruti, Kotak, Bajaj, ONGC, Sun Pharma, Tech Mahindra. Queries for other companies are not supported. [PLACEHOLDER: confirm every asset resolves in the backend]

## Performance Benchmarks

Measured against the deployed API with sequential PowerShell scripts, run from a client machine over the internet. The cached and uncached runs measure different things and are not a controlled comparison.

### Cached benchmark: 100 repeated sequential requests

| Metric | Result |
|---|---|
| Successful requests | 100 / 100 |
| Success rate | 100% |
| Median latency | 300.53 ms |
| Average latency | 423.97 ms |
| P95 latency | 868.84 ms |
| Cache hit rate | 99% |

![Cached benchmark output](<img width="1920" height="1080" alt="Cached_Api_Benchmark" src="https://github.com/user-attachments/assets/e8f16472-773a-4b46-bd6a-c1331556e2f4" />
)

### Uncached benchmark: 8 distinct sequential queries

| Metric | Result |
|---|---|
| Fresh successful responses | 6 / 8 |
| HTTP 429 responses | 2 |
| Cache hits | 0 |
| Median latency | 716.32 ms |
| Average latency | 721.66 ms |
| P95 latency | 816.37 ms |

![Uncached benchmark output](<img width="1920" height="1080" alt="UnCached_Api_Benchmark" src="https://github.com/user-attachments/assets/fa272c0a-7efb-4ecd-b2a1-067c1e4eeb87" />
)

The two HTTP 429 responses came from the demo's own per-minute rate limit. These small sequential samples show observed latency, cache behavior and request outcomes. They are not a concurrent load test and do not show maximum throughput.

## Getting Started

### Prerequisites

- Python [PLACEHOLDER: confirm version; Render currently builds with 3.13.4]
- An Alpha Vantage API key (free tier works; Yahoo Finance needs no key)
- Docker (optional): [PLACEHOLDER: only if a Dockerfile is in the repo]

### Installation

```bash
git clone https://github.com/aditi-nayak-ai/Agent-Based-AI-System-for-Financial-Intelligence.git
cd Agent-Based-AI-System-for-Financial-Intelligence

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # then add your keys ([PLACEHOLDER: add .env.example to the repo])
uvicorn api.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the API docs.

## Configuration

Set these in a `.env` file. Never commit real keys.

| Variable | Description | Default |
|---|---|---|
| [PLACEHOLDER: Alpha Vantage key variable] | Alpha Vantage API key for US market data | none |
| [PLACEHOLDER: JWT secret variable] | Secret used to sign JWT tokens | none |
| `ALLOWED_ORIGINS` | Allowed CORS origins | [PLACEHOLDER] |
| `DATABASE_URL` | Database connection string | [PLACEHOLDER] |

## Testing

```bash
pytest
```

Last recorded result: **40 passed, 2 warnings**. Re-run `pytest` before each release and update this line with the date.

Key areas covered: [PLACEHOLDER: list the important tests, for example gateway permission checks, risk calculation, error handling].

## Project Structure

```text
.
├── api/
│   └── main.py            # FastAPI entry point (uvicorn api.main:app)
├── [PLACEHOLDER]          # agents, gateway, services, tests
├── docs/                  # README screenshots
├── requirements.txt
└── README.md
```

## Limitations

- Market data depends on external providers and their rate limits.
- Risk scores use predefined rules, not a trained predictive model.
- Compliance checks cover defined conditions, not all financial regulations.
- Benchmarks are sequential and not a concurrent stress test.
- This is a demonstration project, not financial advice or a trading platform.

## Future Improvements

- Concurrent load testing
- More robust provider fallback handling
- Expanded gateway authorization tests
- Improved market-data caching and monitoring

## Contributing

1. Fork the repository and create a branch: `git checkout -b feature/your-change`
2. Make your changes and add or update tests
3. Run `pytest` and confirm it passes
4. Open a pull request describing the change

## License

This project is licensed under the [MIT License](LICENSE). Copyright (c) 2026 Aditi Nayak.

---

*For educational and technical demonstration purposes only. This project does not provide investment advice or guarantee financial outcomes.*

**Author:** Aditi Nayak · [GitHub](https://github.com/aditi-nayak-ai) · [Portfolio](https://aditi-nayak-ai.github.io/Portfolio/)
