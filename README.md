# Self Assistant Agent

A modular, incrementally built personal AI assistant designed to help manage tasks, projects, schedules, meetings, learning, career workflows, research, communications, files, and supported online accounts—backed by agentic orchestration, persistent memory, background jobs, and human-in-the-loop approvals for sensitive actions.

> **Current Development Status:** **Task 07 Complete (LangGraph Agent Core & Basic Orchestration)**.
> Implemented: Python 3.11 `.venv`, FastAPI foundation, Pydantic Settings (`APP_*`, `DB_*`, `GROQ_*`, `LLM_TIMEOUT_SECONDS`, `CHAT_CONTEXT_MESSAGE_LIMIT`), PostgreSQL + SQLAlchemy 2.x + Alembic (`users`, `conversations`, `messages`), Core Chat Persistence API, provider-isolated Groq Chat Completions service (`backend/app/services/llm_service.py`), minimal compiled LangGraph workflow (`START -> llm -> END` in `backend/app/graph/`), and `POST /api/v1/conversations/{conversation_id}/chat` orchestrated through LangGraph.
> Not yet implemented: External tools or tool calling, autonomous actions, human approval workflows, LangGraph checkpointing, long-term memory/embeddings, external API integrations (Gmail, Calendar, social), background workers, multi-agent systems, frontend UI, authentication, or Docker.

> **Security Warning (Local Development Only):** This development API currently has **no authentication or authorization**. Keep it local (`127.0.0.1`) and **do not expose it publicly or deploy it to the internet**.

> **Groq Free-Plan Rate-Limit Caution:** Groq's Free tier enforces per-minute and per-day request/token limits. Keep requests concise and monitor usage in the [Groq Console](https://console.groq.com/docs/rate-limits).

---

## Project Vision

**Self Assistant Agent** aims to unify personal productivity and knowledge management into a single, extensible AI system under your control. Rather than acting as an unconstrained chatbot, the system is designed around structured tool use, explicit state and memory, background scheduling, multi-agent coordination, and mandatory human approval before executing sensitive external actions.

---

## LangGraph Orchestration Core (Task 07)

- **Why LangGraph:** LangGraph provides a stateful, typed execution graph (`StateGraph`) that cleanly separates orchestration flow from FastAPI routes, PostgreSQL models, and the LLM provider wrapper—establishing the foundation for future planning, tool routing, and approval gates.
- **Current Graph Structure:**
  ```text
  START ──▶ llm ──▶ END
  ```
- **Agent State ([backend/app/graph/state.py](file:///d:/self_assistant_agent/backend/app/graph/state.py)):** Minimal `AgentState` (`TypedDict`) holding chronological conversation `messages` and `assistant_response`.
- **LLM Node ([backend/app/graph/nodes.py](file:///d:/self_assistant_agent/backend/app/graph/nodes.py)):** Reuses the shared `GroqLLMService` with `DEFAULT_ASSISTANT_INSTRUCTIONS`, returning `assistant_response` into state and propagating existing safe error handling (`502` / `503`).
- **Chat Integration ([backend/app/services/chat_service.py](file:///d:/self_assistant_agent/backend/app/services/chat_service.py)):** `POST /api/v1/conversations/{conversation_id}/chat` persists the user message, loads isolated conversation history, runs `run_chat_graph(...)`, and persists the assistant reply.

---

## Implemented API Endpoints (Task 07)

All endpoints below are mounted under `/api/v1` (except `GET /` and `/docs`):

| Method | Path | Description | Status Codes |
| --- | --- | --- | --- |
| `GET` | `/` | Root application metadata and running status | `200` |
| `GET` | `/api/v1/health` | Backend process liveness check | `200` |
| `GET` | `/api/v1/health/database` | Live PostgreSQL `SELECT 1` readiness check | `200`, `503` |
| `GET` | `/api/v1/users/{user_id}` | Fetch safe public user fields | `200`, `404`, `422` |
| `POST` | `/api/v1/users/{user_id}/conversations` | Create an active conversation (optional `title`) | `201`, `404`, `422` |
| `GET` | `/api/v1/users/{user_id}/conversations` | List user's conversations (newest first, paginated) | `200`, `404`, `422` |
| `GET` | `/api/v1/conversations/{conversation_id}` | Get conversation details | `200`, `404`, `422` |
| `PATCH` | `/api/v1/conversations/{conversation_id}` | Update conversation `title` only | `200`, `404`, `422` |
| `DELETE` | `/api/v1/conversations/{conversation_id}` | Delete conversation (cascades to messages) | `200`, `404`, `422` |
| `POST` | `/api/v1/conversations/{conversation_id}/messages` | Persist a message with `role="user"` only | `201`, `404`, `422` |
| `GET` | `/api/v1/conversations/{conversation_id}/messages` | List messages chronologically (oldest first, paginated) | `200`, `404`, `422` |
| `POST` | `/api/v1/conversations/{conversation_id}/chat` | Persist user message, run LangGraph (`START -> llm -> END`), persist & return reply | `200`, `404`, `422`, `502`, `503` |

- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **Official Groq Docs:** [Groq Overview](https://console.groq.com/docs/overview) | [Groq Rate Limits](https://console.groq.com/docs/rate-limits)

---

## Project Structure

```text
self_assistant_agent/
├── alembic.ini                 # Alembic config pointing to migrations (no credentials stored)
├── backend/
│   ├── __init__.py
│   └── app/
│       ├── __init__.py
│       ├── main.py             # FastAPI app factory, exception handlers, router registration
│       ├── config.py           # Pydantic Settings loading root .env (APP_*, DB_*, GROQ_*)
│       ├── api/
│       │   ├── __init__.py
│       │   └── routes/         # health, users, conversations, messages, chat
│       ├── graph/
│       │   ├── __init__.py
│       │   ├── state.py        # Typed AgentState definition
│       │   ├── nodes.py        # Primary LLM node reusing GroqLLMService
│       │   └── graph.py        # Compiled START -> llm -> END LangGraph workflow
│       ├── schemas/            # Pydantic v2 schemas (user, conversation, message, chat)
│       ├── services/           # Business logic (user, conversation, message, llm, chat)
│       ├── database/           # SQLAlchemy Base, engine, session, models, Alembic migrations
│       ├── agents/             # Reserved for future specialized AI agents
│       ├── core/               # Reserved for core security, auth, logging utilities
│       ├── integrations/       # Reserved for external service adapters
│       ├── memory/             # Reserved for conversation & semantic memory
│       ├── tools/              # Reserved for agent tools
│       └── workers/            # Reserved for background workers & schedulers
├── frontend/                   # Reserved for future Next.js / React / TypeScript / Tailwind UI
├── scripts/
│   └── create_owner.py         # Safe interactive initial owner bootstrap utility
├── tests/
│   ├── unit/                   # Health, DB, model, schema/bootstrap, LLM, and LangGraph tests
│   ├── integration/            # Rollback-isolated PostgreSQL model, persistence & chat API tests
│   ├── security/               # Public API boundary & secret-non-exposure tests
│   └── agent/                  # Reserved for future multi-step agent evaluation tests
├── docs/
│   ├── DEVELOPMENT_SETUP.md    # Beginner-friendly Windows PowerShell, DB, API, Groq & LangGraph guide
│   ├── PROJECT_OVERVIEW.md     # Architectural overview & folder responsibilities
│   ├── ROADMAP.md              # Phased development roadmap
│   └── SRS_AND_BLUEPRINT.md    # Full Software Requirements Specification & Blueprint
├── infra/                      # Reserved for Docker & deployment manifests
├── .env.example                # Safe template of environment variables (no real secrets)
├── .gitignore                  # Python, IDE, OS, .env, and future frontend ignore rules
├── requirements.txt            # Python dependencies for Tasks 02–07
└── README.md                   # Project overview, endpoints, setup, and current status
```

For deeper architectural details, see [docs/PROJECT_OVERVIEW.md](docs/PROJECT_OVERVIEW.md), [docs/ROADMAP.md](docs/ROADMAP.md), and [docs/SRS_AND_BLUEPRINT.md](docs/SRS_AND_BLUEPRINT.md).

---

## Quick Start (Windows PowerShell)

For Groq setup, LangGraph orchestration details, chat request/response examples, and testing instructions, see [docs/DEVELOPMENT_SETUP.md](docs/DEVELOPMENT_SETUP.md).

```powershell
# 1. Activate virtual environment
.\.venv\Scripts\Activate.ps1

# 2. Install / verify dependencies (including langgraph)
python -m pip install -r requirements.txt

# 3. Ensure migrations are up to date
python -m alembic upgrade head

# 4. Run automated tests (no real Groq API key required)
python -m pytest -v

# 5. Start the local backend server
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```
