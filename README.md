# IntelliCredit - Enterprise Corporate Loan Risk Assessment System

A multi-agent AI-powered corporate loan underwriting platform built with LangGraph, FastAPI, and RAG (Retrieval-Augmented Generation). The system automates financial risk analysis, compliance checking, stress testing, and final decision-making for corporate loan applications.

---

## 🏗️ Architecture Overview

### System Flow

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Financial  │───▶│   Stress    │───▶│     Risk    │───▶│  Compliance │───▶│   Decision  │
│   Analysis  │    │   Testing   │    │   Scoring  │    │    Check    │    │    Agent    │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
       │                  │                  │                  │                  │
       ▼                  ▼                  ▼                  ▼                  ▼
  Compute ratios    Apply economic     Calculate risk    Policy retrieval   Final approval
  from financials   stress scenarios   score (0-100)     via RAG + LLM       / reject / manual
```

### Multi-Agent Pipeline

| Agent                        | Responsibility                                            | Key Tools                 |
| ---------------------------- | --------------------------------------------------------- | ------------------------- |
| **Financial Analysis Agent** | Computes debt-to-equity, interest coverage, current ratio | `financial_ratio_tool`    |
| **Stress Testing Agent**     | Simulates recession/crisis scenarios on financials        | `stress_test_tool`        |
| **Risk Scoring Agent**       | Assigns risk score (0-100) based on ratios                | `risk_scoring_tool`       |
| **Compliance Agent**         | Validates against corporate policies using RAG + LLM      | `compliance_tool` + FAISS |
| **Decision Agent**           | Synthesizes all outputs into final decision               | `decision_tool`           |

---

## 📁 Project Structure

```
intelliCredit-corporate-loan-risk-assessment-multi-agent-enterprise/
├── agents/                      # LangGraph agent nodes
│   ├── compliance_agent.py      # Policy compliance checking with RAG
│   ├── decision_agent.py        # Final decision synthesis
│   ├── financial_analysis_agent.py  # Ratio computation
│   ├── risk_agent.py            # Risk scoring
│   └── stress_test_agent.py     # Economic stress scenarios
├── api/                        # FastAPI application
│   ├── main.py                  # Entry point, middleware, health checks
│   └── v1/
│       └── loan_endpoints.py    # REST API endpoints
├── config/
│   └── settings.py              # Pydantic settings for environment variables
├── core/
│   └── llm_provider.py          # LLM initialization (Groq)
├── data/
│   ├── faiss_index/             # Vector store for policy retrieval
│   └── corporate_policy.txt     # Sample corporate lending policy
├── graphs/
│   └── workflow.py              # LangGraph state machine definition
├── model/
│   ├── schemas.py               # Pydantic data contracts
│   └── state_models.py          # LangGraph state definitions
├── scripts/
│   └── ingest_policies.py       # Policy document ingestion for RAG
├── services/
│   ├── loan_service.py          # Business logic orchestrator
│   └── rag/
│       └── engine.py            # FAISS + LLM policy retrieval
├── tools/
│   └── implementations/         # Domain-specific calculation tools
│       ├── compliance_tool.py
│       ├── decision_tool.py
│       ├── financial_ratio_tool.py
│       ├── risk_scoring_tool.py
│       └── stress_test_tool.py
├── tests/
│   ├── test_rag.py
│   └── test.txt
├── architecture/                # System diagrams
│   ├── High-Level Enterprise Architecture.png
│   ├── LangGraph Agent Workflow.png
│   └── RAG Architecture.png
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.10+
- API keys: `GROQ_API_KEY`, `LANGCHAIN_API_KEY` (or set via `.env`)

### 2. Installation

```bash
# Clone and navigate to project
cd intelliCredit-corporate-loan-risk-assessment-multi-agent-enterprise

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Setup

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL_NAME=llama-3.1-70b-versatile
LANGCHAIN_API_KEY=your_langchain_api_key
LANGCHAIN_TRACING_V2=true
EMBEDDING_MODEL=all-MiniLM-L6-v2
FAISS_INDEX_PATH=./data/faiss_index
APPROVAL_THRESHOLD=75.0
MANUAL_REVIEW_THRESHOLD=50.0
```

### 4. Ingest Policies (Optional)

```bash
python scripts/ingest_policies.py
```

### 5. Run the API

```bash
python api/main.py
uvicorn api.main:app --reload
```

The server will start at `http://127.0.0.1:8000`

streamlit run ui/streamlit_app.py

---

## 📡 API Endpoints

### Health Check

```
GET /health
```

Response:

```json
{
  "status": "online",
  "app": "IntelliCredit Enterprise AI",
  "thresholds": {
    "approval": 75.0,
    "manual": 50.0
  }
}
```

### Assess Loan

```
POST /assess-loan
```

Request body:

```json
{
  "borrower_name": "Acme Corp",
  "loan_amount": 500000,
  "revenue": 2000000,
  "ebit": 450000,
  "debt": 100000,
  "equity": 900000,
  "current_assets": 300000,
  "current_liabilities": 150000,
  "interest_expenses": 20000
}
```

Response:

```json
{
  "thread_id": "uuid-string",
  "decision": "APPROVED",
  "risk_score": 85.0,
  "decision_reason": "Strong financials, low leverage",
  "compliance": "All ratios within policy thresholds",
  "policy_flags": [],
  "audit_trail": [
    "System: Initialzing multi-agent risk assessment.",
    "Financial Analysis Agent: Computed debt-to-equity and liquidity ratios.",
    "Risk Agent: Assigned score 85.0...",
    "Decision Agent: Final decision is APPROVED..."
  ]
}
```

---

## 🔧 Configuration

| Variable                  | Description                                    | Default                   |
| ------------------------- | ---------------------------------------------- | ------------------------- |
| `GROQ_API_KEY`            | Groq API key for LLM inference                 | Required                  |
| `GROQ_MODEL_NAME`         | Model to use (e.g., `llama-3.1-70b-versatile`) | `llama-3.1-70b-versatile` |
| `EMBEDDING_MODEL`         | Sentence transformer for RAG embeddings        | `all-MiniLM-L6-v2`        |
| `FAISS_INDEX_PATH`        | Path to FAISS vector store                     | `./data/faiss_index`      |
| `APPROVAL_THRESHOLD`      | Minimum risk score for auto-approval           | 75.0                      |
| `MANUAL_REVIEW_THRESHOLD` | Minimum score for manual review                | 50.0                      |

---

## 🧪 Testing Individual Agents

```bash
# Test Financial Analysis Agent
python agents/financial_analysis_agent.py

# Test Risk Scoring Agent
python agents/risk_agent.py

# Test Decision Agent
python agents/decision_agent.py

# Test Stress Testing Agent
python agents/stress_test_agent.py
```

---

## 📊 Decision Logic

| Risk Score | Policy Flags       | Decision                   |
| ---------- | ------------------ | -------------------------- |
| ≥ 75       | None               | **APPROVED**               |
| 50-74      | None               | **MANUAL_REVIEW_REQUIRED** |
| Any        | Any high-risk flag | **MANUAL_REVIEW_REQUIRED** |
| < 50       | Any                | **REJECTED**               |

---

## 🔍 Key Features

- **LangGraph Workflow**: State-driven multi-agent pipeline with persistence
- **RAG-Powered Compliance**: Retrieves relevant policy context using FAISS + Groq LLM
- **Stress Testing**: Simulates moderate recession and severe crisis scenarios
- **Pydantic Validation**: Input validation with custom validators for data integrity
- **Structured Logging**: Full audit trail of all agent decisions
- **Configurable Thresholds**: Adjust approval/review thresholds via environment

---

## 📝 License

This project is for demonstration and educational purposes.
