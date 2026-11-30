# Project Overview — Self Assistant Agent

## 1. Purpose & Vision

**Self Assistant Agent** is a personal AI assistant platform built to coordinate daily productivity, long-term knowledge, communications, and software/career workflows in one modular system.

Core capabilities envisioned over time include:
- Conversational AI chat and multi-agent task orchestration
- Goal decomposition, task/project/subtask tracking, deadlines, and daily planning
- Persistent personal memory and semantic knowledge retrieval
- Background scheduling, calendar reminders, and notifications
- Controlled integrations with email, messaging, documents, research tools, and social/career platforms
- A human-in-the-loop approval mechanism so sensitive or irreversible actions require explicit user sign-off
- A dedicated web dashboard (and voice interaction in a later phase)

---

## 2. Architectural Principles

1. **Incremental Delivery**: Every capability is added in focused, verifiable stages without premature complexity.
2. **Separation of Concerns**: HTTP transport (`api/`), business logic (`services/`), persistence (`database/`), agent graphs (`graph/`), and external APIs (`integrations/`) remain cleanly decoupled.
3. **Provider-Configurable AI**: LLM clients will sit behind a configuration abstraction so providers and models can be swapped without rewriting orchestration or business logic.
4. **Safety & Human Approval First**: Tools that send external messages, modify sensitive files, or mutate external accounts will be categorized and gated behind explicit approval workflows.
5. **Testability by Design**: Dedicated test directories (`unit/`, `integration/`, `agent/`, `security/`) mirror the system's operational risk boundaries.

---

## 3. Planned System Architecture

At maturity, requests and background triggers will flow through the following layers:

1. **Client Layer (`frontend/` — later phase)**: Next.js / React / TypeScript / Tailwind CSS web dashboard communicating with the backend over REST/streaming APIs.
2. **API Layer (`backend/app/api/`)**: FastAPI endpoints handling authentication, validation (via Pydantic), task/project CRUD, chat streaming, and approval decisions.
3. **Service Layer (`backend/app/services/`)**: Deterministic application logic for tasks, schedules, notifications, approvals, and user preferences.
4. **Orchestration & Agents (`backend/app/graph/`, `backend/app/agents/`)**: LangGraph state machines coordinating specialized agents, tool calls, and human-in-the-loop pause/resume checkpoints.
5. **Tools & Integrations (`backend/app/tools/`, `backend/app/integrations/`)**: Strongly typed agent tools backed by internal services or external platform adapters (Gmail, Calendar, Web Research, Files, LinkedIn, YouTube, Meta/Instagram/Facebook, WhatsApp Business).
6. **Memory Layer (`backend/app/memory/`)**: Conversation history, user facts/preferences, and vector-backed semantic retrieval (`pgvector` in a later phase).
7. **Persistence (`backend/app/database/`)**: PostgreSQL accessed via SQLAlchemy ORM and versioned with Alembic migrations.
8. **Background Workers (`backend/app/workers/`)**: Asynchronous job execution for reminders, daily digests, periodic syncs, and long-running research tasks.

---

## 4. Directory Responsibilities

### `backend/app/`
- **`api/`**: FastAPI routers, dependency injection helpers, and HTTP/WebSocket schemas.
- **`agents/`**: Specialized agent definitions, system instructions, and domain-specific reasoning policies.
- **`core/`**: Central configuration (Pydantic settings), structured logging, security utilities, and approval policy definitions.
- **`database/`**: Database connection setup, SQLAlchemy base/models, repositories, and Alembic migration environment.
- **`graph/`**: LangGraph workflow definitions, shared graph state schemas, routing edges, and checkpointing integration.
- **`integrations/`**: Isolated client wrappers and OAuth/webhook adapters for third-party APIs (Google/Gmail/Calendar, LinkedIn, YouTube, Facebook/Instagram, WhatsApp Business, etc.).
- **`memory/`**: Abstractions for episodic memory, user profile/context memory, and semantic vector retrieval.
- **`services/`**: Reusable domain services shared by API endpoints, agent tools, and background workers.
- **`tools/`**: Agent-callable tool wrappers with strict input validation, permission metadata, and approval flags.
- **`workers/`**: Scheduled jobs, background task runners, notification dispatchers, and async queue consumers.

### `frontend/`
- Reserved for the future **Next.js + React + TypeScript + Tailwind CSS** web dashboard. Kept empty during initial backend-first milestones.

### `tests/`
- **`unit/`**: Isolated tests for pure functions, schemas, services, and tool logic with mocked dependencies.
- **`integration/`**: Tests verifying database models, migrations, FastAPI endpoints, and integration boundaries.
- **`agent/`**: Scenario and evaluation tests for LangGraph routing, tool calling, memory usage, and approval pauses.
- **`security/`**: Tests validating authorization checks, approval enforcement on sensitive tools, input sanitization, and secret isolation.

### `docs/`
- Living technical documentation, architectural decision records, project overview, roadmap, and the full [SRS & Project Blueprint](SRS_AND_BLUEPRINT.md).

### `scripts/`
- One-off or repeatable developer utilities (e.g., local bootstrap helpers, seed scripts, maintenance commands).

### `infra/`
- Infrastructure-as-code and deployment assets (Dockerfiles, `docker-compose.yml`, reverse proxy configs) introduced in a later phase.

### Root Files
- **`.gitignore`**: Prevents virtual environments, bytecode, local databases, logs, secrets (`.env`), and future build artifacts from entering Git history.
- **`.env.example`**: Documents expected environment variable names with safe placeholder/empty values.
- **`README.md`**: Primary entry point for contributors and future developers.

---

## 5. Security & Approval Philosophy (Planned)

- **Zero Secrets in Repository**: All credentials live exclusively in local `.env` files or future secret managers.
- **Tiered Action Risk**: Read-only tools (searching notes, listing calendar events) will execute autonomously, whereas write/external actions (sending an email, messaging a contact, publishing content, deleting files) will generate a pending approval record requiring user confirmation before execution.
- **Least-Privilege Integrations**: External OAuth scopes and API tokens will be requested incrementally only as each integration phase is built.
