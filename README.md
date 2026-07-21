# AI SQL Agent Backend

A production-quality AI SQL Agent Backend built with **Python 3.13+**, **FastAPI**, **LangGraph**, **LangChain (Google Gemini 2.5 Flash)**, **Neon PostgreSQL (SQLAlchemy + psycopg3)**, **sqlglot guardrails**, and **short-term conversational memory**.

---

## 🌟 Key Features

- **Natural Language to SQL**: Converts questions into optimized PostgreSQL SELECT queries using Google Gemini 2.5 Flash.
- **7-Layer Guardrails**:
  1. **Prompt Restrictions**: Strict SELECT-only instructions and schema restriction.
  2. **AST Parsing (`sqlglot`)**: Rejects `DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `CREATE`, and `TRUNCATE` at AST level.
  3. **Table Permission Enforcement**: Validates queries strictly against existing database tables.
  4. **Schema Protection**: Prevents access to internal system schemas like `pg_catalog` or `information_schema`.
  5. **Automatic `LIMIT` Enforcement**: Automatically appends `LIMIT 100` if absent.
  6. **Retry Logic**: Re-prompts the LLM with validator error feedback for up to 3 retries.
  7. **Read-Only Database Connection**: Runs raw SQL safely via SQLAlchemy + psycopg3.
- **LangGraph StateGraph Workflow**: 7 isolated pipeline nodes (Memory Load -> Schema Load -> SQL Generator -> SQL Validator -> SQL Executor -> Response -> Memory Save).
- **Short-Term Conversational Memory**: Contextual understanding across chat turns without vector databases or external bloat.
- **FastAPI REST Endpoints**: Production endpoints for `/chat`, `/health`, `/history`, and `/schema`.

---

## 🏗️ Architecture & Application Pipeline

```
User Request (POST /chat)
       │
       ▼
1. Memory Node (Load history)
       │
       ▼
2. Schema Node (Discover Postgres Schema)
       │
       ▼
3. SQL Generator Node (Gemini 2.5 Flash) ◄──────┐
       │                                         │ Retry if invalid
       ▼                                         │ (max 3 retries)
4. SQL Validation Node (sqlglot AST parse) ──────┘
       │ (if valid)
       ▼
5. SQL Execution Node (SQLAlchemy session)
       │
       ▼
6. Response Node (Natural language response via Gemini)
       │
       ▼
7. Memory Save Node (Save interaction)
       │
       ▼
Return HTTP JSON Response
```

---

## 📁 Project Structure

```
sql-agent/
├── app/
│   ├── api/
│   │   ├── chat.py         # POST /chat endpoint
│   │   ├── health.py       # GET /health healthcheck
│   │   ├── history.py      # GET/DELETE /history
│   │   └── schema.py       # GET /schema endpoint
│   ├── agent/
│   │   ├── graph.py        # StateGraph & conditional edge assembly
│   │   ├── nodes.py        # 7 dedicated pipeline nodes
│   │   └── state.py        # Strongly typed AgentState
│   ├── tools/
│   │   ├── schema_tool.py  # DB schema inspection & DDL prompt formatter
│   │   ├── sql_generator.py# LLM query generator
│   │   ├── sql_executor.py # Raw SQL executor via SQLAlchemy
│   │   └── validator.py    # Guardrails validator & LIMIT enforcement
│   ├── guardrails/
│   │   ├── parser.py       # sqlglot AST parsing & keyword rules
│   │   ├── permissions.py  # Table and schema permission verification
│   │   └── retry.py        # Retry state tracking & feedback prompt helper
│   ├── database/
│   │   ├── engine.py       # SQLAlchemy engine & pool setup
│   │   └── session.py      # Transaction session context manager
│   ├── prompts/
│   │   ├── sql_prompt.py   # SQL generation system prompt
│   │   └── answer_prompt.py# Natural language response prompt
│   ├── memory/
│   │   └── short_term.py   # In-memory session history manager
│   ├── config/
│   │   └── settings.py     # Pydantic BaseSettings config loader
│   ├── utils/
│   │   └── logger.py       # Structured application logging
│   └── main.py             # FastAPI entry point & exception handlers
├── tests/
│   ├── test_agent.py       # LangGraph integration tests
│   ├── test_api.py         # REST API endpoint tests
│   └── test_guardrails.py  # Guardrail & AST validator unit tests
├── .env.example            # Environment variable template
├── requirements.txt        # Application dependencies
└── README.md               # Documentation
```

---

## 🚀 Quick Start & Installation

### 1. Prerequisites
- Python 3.13+
- Neon PostgreSQL connection string (or local PostgreSQL)

### 2. Setup Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your Neon database URL and Gemini API key:
```env
PROJECT_NAME=SQL Agent Backend
ENV=development
LOG_LEVEL=INFO

DATABASE_URL=postgresql+psycopg://user:password@ep-xyz.us-east-2.aws.neon.tech/neondb?sslmode=require
GEMINI_API_KEY=your_actual_gemini_api_key
DEFAULT_LLM_MODEL=gemini-2.5-flash
MAX_SQL_RETRIES=3
SQL_QUERY_TIMEOUT_SECONDS=15
DEFAULT_ROW_LIMIT=100
```

### 4. Run the API Server
```bash
uvicorn app.main:app --reload --port 8000
```

---

## 🧪 Running Tests

Run the complete pytest test suite:
```bash
PYTHONPATH=. venv/bin/pytest tests/ -v
```

---

## 📡 API Reference

### 1. `POST /chat`
**Request Body**:
```json
{
  "message": "What were Q2 sales?",
  "session_id": "session_1"
}
```
**Response**:
```json
{
  "answer": "Q2 sales were 787 units."
}
```

### 2. `GET /health`
Returns health status and database connectivity:
```json
{
  "status": "healthy",
  "database_connected": true,
  "version": "1.0.0"
}
```

### 3. `GET /history`
Returns history for a session:
```bash
GET /history?session_id=session_1
```

### 4. `DELETE /history`
Clears session conversation memory:
```bash
DELETE /history?session_id=session_1
```

### 5. `GET /schema`
Discovers and returns database schema structure.
