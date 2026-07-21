# SQL Agent Backend – AI Development Prompt

## Project Overview

Build a **production-quality AI SQL Agent Backend** using **Python**. The application should convert natural language questions into SQL queries, safely execute them on a PostgreSQL database, and return human-readable responses.

Example:

**User**
> What were our Q2 sales?

**Generated SQL**
```sql
SELECT SUM(units)
FROM sales
WHERE quarter = 'Q2';
```

**Response**
> Q2 sales were **787 units**.

The user should never see the generated SQL unless explicitly requested.

---

# Primary Goal

Create a secure, modular, scalable backend that demonstrates:

- AI Agents
- LangGraph workflows
- Tool Calling
- SQL generation
- SQL validation
- Guardrails
- PostgreSQL integration
- Conversation memory
- Production-ready project structure

The codebase should prioritize maintainability over shortcuts.

---

# Technology Stack

## Backend

- Python 3.13+
- FastAPI
- Uvicorn

## AI

- LangGraph
- LangChain
- Google Gemini 2.5 Flash (default LLM)

The LLM layer should be abstract enough that switching to Groq or OpenAI later requires minimal changes.

---

## Database

Use **Neon PostgreSQL (Free Tier)**.

Do **not** use SQLite.

The application should connect using SQLAlchemy with psycopg3.

Use raw SQL execution for AI-generated queries.

---

## Validation

Use

- sqlglot
- sqlparse

---

## Configuration

Use

- Pydantic Settings
- `.env`

---

## Testing

Use pytest.

---

# Project Structure

Design a clean, production-ready architecture.

```
sql-agent/

app/

    api/

        chat.py

        history.py

        health.py

    agent/

        graph.py

        nodes.py

        state.py

    tools/

        schema_tool.py

        sql_generator.py

        sql_executor.py

        validator.py

    guardrails/

        parser.py

        permissions.py

        retry.py

    database/

        engine.py

        session.py

    prompts/

        sql_prompt.py

        answer_prompt.py

    memory/

        short_term.py

    config/

        settings.py

    utils/

    main.py

tests/

requirements.txt

README.md
```

---

# Application Flow

The application should follow this exact pipeline:

```
User Request

↓

Load Conversation Memory

↓

Load Database Schema

↓

Generate SQL

↓

Validate SQL

↓

If Invalid

↓

Retry SQL Generation

↓

Execute SQL

↓

Generate Natural Language Response

↓

Save Conversation

↓

Return Response
```

Each step should be implemented as a dedicated LangGraph node.

---

# LangGraph

Use **StateGraph**.

Create a strongly typed state object.

Example state fields:

- messages
- user_question
- database_schema
- generated_sql
- validation_errors
- sql_result
- final_answer
- retry_count

Each node should only have one responsibility.

---

# Required Nodes

## Memory Node

Loads previous conversation into the graph.

---

## Schema Node

Reads database schema.

The schema should be supplied to the LLM before SQL generation.

The LLM should never guess table names.

---

## SQL Generator Node

Receives:

- User question
- Database schema
- Conversation history

Returns SQL only.

---

## SQL Validation Node

Responsible for:

- syntax validation
- SQL parsing
- allowed statements
- allowed tables
- allowed schemas
- LIMIT enforcement

If validation fails:

Return feedback to the SQL Generator node.

---

## SQL Execution Node

Executes validated SQL.

Uses SQLAlchemy session.

Returns rows.

---

## Response Node

Transforms SQL result into a human-friendly answer.

Never expose SQL unless explicitly requested.

---

## Memory Save Node

Stores conversation history for follow-up questions.

---

# Conversation Memory

Implement **short-term conversational memory**.

Example:

User:
> Show Q2 sales.

Assistant:
> 787 units.

User:
> What about Q1?

The agent should understand the reference without asking the user to repeat the subject.

Do not implement long-term memory.

Do not use vector databases.

Conversation memory should exist only for the current chat session.

---

# Database

Use Neon PostgreSQL.

Create the database layer separately.

Use SQLAlchemy for:

- engine
- sessions
- connection pooling

Execute generated SQL using SQLAlchemy.

---

# SQL Generation Prompt

Create a dedicated prompt.

The prompt should instruct the model to:

- Generate PostgreSQL SQL only.
- Never explain SQL.
- Never output markdown.
- Never output code fences.
- Use only provided schema.
- Generate only SELECT queries.
- Prefer efficient queries.
- Return SQL only.

---

# SQL Guardrails

Implement multiple guardrail layers.

## Layer 1

Prompt restrictions.

---

## Layer 2

Parse SQL using sqlglot.

Reject:

- DROP
- DELETE
- UPDATE
- INSERT
- ALTER
- CREATE
- TRUNCATE

---

## Layer 3

Allowed tables only.

Reject unknown tables.

---

## Layer 4

Allowed schemas only.

---

## Layer 5

Append LIMIT 100 automatically if missing.

---

## Layer 6

Retry invalid SQL generation.

Maximum retries:

3

---

## Layer 7

Database user should be read-only.

Assume Neon uses a restricted database user.

---

# Retry Logic

If SQL validation fails:

Validator returns an explanation.

The explanation is provided back to the SQL Generator.

Generate improved SQL.

Retry.

Maximum retries: 3.

---

# API Endpoints

## POST /chat

Input

```json
{
    "message":"What were Q2 sales?"
}
```

Response

```json
{
    "answer":"Q2 sales were 787 units."
}
```

---

## GET /health

Returns application health.

---

## GET /history

Returns current conversation.

---

## DELETE /history

Clears conversation memory.

---

## GET /schema

Returns discovered database schema.

Useful during development.

---

# Error Handling

Handle:

- invalid SQL
- connection failures
- empty results
- malformed LLM output
- timeout
- parser failures

Return meaningful API responses.

Never expose stack traces.

---

# Logging

Use Python logging.

Log:

- generated SQL
- validation failures
- retries
- execution time
- API requests

Do not log secrets.

---

# Code Quality

Follow:

- SOLID principles
- dependency injection where appropriate
- type hints everywhere
- Pydantic models
- modular services
- reusable prompts
- reusable tools

Avoid large files.

Avoid monolithic functions.

Keep responsibilities separated.

---

# Development Style

Generate the project incrementally.

Do not generate the entire application in one response.

Implement one phase at a time.

Each phase should:

1. Compile successfully.
2. Be fully explained.
3. Be production ready.
4. Include file-by-file implementation.

Do not move to the next phase until the current phase is complete.

---

# Expected End Result

The final application should be a production-quality backend AI SQL Agent capable of:

- Understanding natural language
- Generating SQL
- Validating SQL
- Protecting the database with guardrails
- Executing SQL safely
- Returning natural language answers
- Handling follow-up questions with conversational memory
- Running on FastAPI with LangGraph and Neon PostgreSQL

The architecture should be modular, scalable, easy to extend, and suitable for deployment to production.