# AI Healthcare Platform

An AI-powered healthcare decision-support platform built with **FastAPI**, **SQLAlchemy**, and a curated **knowledge base** of medical inference rules. Designed with cloud-native principles, modular architecture, and responsible AI practices.

> **DISCLAIMER:** This platform provides AI-generated decision-support information only. It does **not** constitute medical diagnosis or professional medical advice. Always consult a qualified healthcare provider for any health concerns.

---

## Architecture

```
app/
├── api/v1/          # REST API routes (auth, assessments, knowledge)
├── ai/              # AI symptom analyzer (rule/inference engine)
├── core/            # Configuration and security (JWT, password hashing)
├── db/              # Database engine and session management
├── knowledge_base/  # Curated medical condition rules and risk weights
├── models/          # SQLAlchemy ORM models
├── schemas/         # Pydantic request/response schemas
└── services/        # CRUD service layer
tests/               # Unit and integration tests (pytest)
infra/               # Infrastructure as Code (Azure Bicep)
.github/workflows/   # CI/CD (GitHub Actions)
```

### Key Design Decisions

| Concern | Approach |
|---|---|
| **Security** | JWT authentication, bcrypt password hashing, HTTPS-only deployment |
| **Privacy** | No PII in logs; passwords never stored in plaintext |
| **AI transparency** | Every response includes an explicit AI disclaimer |
| **Scalability** | Stateless FastAPI app; SQLite for dev, swappable to PostgreSQL via `DATABASE_URL` |
| **Modularity** | Separate layers for API, service, AI, and data |
| **Testing** | 18 unit + integration tests with isolated test database |
| **CI/CD** | GitHub Actions runs tests on every push and PR |
| **IaC** | Azure Bicep template for secure App Service deployment |

---

## Quick Start

### Prerequisites
- Python 3.12+

### Installation

```bash
pip install -r requirements.txt
```

### Configuration

Copy and customise the environment file:

```bash
cp .env.example .env
# Edit .env and set SECRET_KEY to a strong random value
```

### Run

```bash
uvicorn app.main:app --reload
```

API docs available at: http://localhost:8000/docs

### Test

```bash
python -m pytest tests/ -v
```

---

## API Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/health` | No | Liveness probe |
| POST | `/api/v1/auth/register` | No | Register a new user |
| POST | `/api/v1/auth/login` | No | Login, receive JWT token |
| POST | `/api/v1/assessments/analyze` | Yes | Analyze symptoms, get AI insights |
| GET | `/api/v1/assessments/history` | Yes | Retrieve assessment history |
| GET | `/api/v1/knowledge/` | Yes | List knowledge base entries |
| POST | `/api/v1/knowledge/` | Yes | Add knowledge base entry |

---

## AI Engine

The AI engine (`app/ai/analyzer.py`) uses **rule-based inference** from a curated knowledge base (`app/knowledge_base/rules.py`):

1. Normalizes reported symptoms
2. Matches against condition rules using keyword overlap
3. Calculates a risk score (0.0–1.0) adjusted by patient age
4. Maps score to a risk level: `low | moderate | high | critical`
5. Returns matched conditions, actionable recommendations, and a mandatory disclaimer

---

## Deployment (Azure)

```bash
az group create --name ai-healthcare-rg --location eastus
az deployment group create \
  --resource-group ai-healthcare-rg \
  --template-file infra/azure.bicep \
  --parameters appName=my-ai-healthcare secretKey="<strong-random-key>"
```

For AWS, use Elastic Beanstalk or ECS with a similar environment variable configuration.

---

## Security Notes

- **Never** commit `.env` or any file containing `SECRET_KEY`, credentials, or patient data.
- In production, inject `SECRET_KEY` via Azure Key Vault references or AWS Secrets Manager.
- Replace SQLite with a managed database (Azure SQL, AWS RDS) for production.
- Enable TLS 1.2+ (enforced in the Bicep template).
