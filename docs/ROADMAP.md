# Development Roadmap — Self Assistant Agent

This roadmap outlines the incremental build plan for **Self Assistant Agent**. Each phase produces a testable, modular milestone before moving to the next layer of complexity.

---

## Phase 0: Workspace & Documentation Initialization *(Current — Task 01 Complete)*
- [x] Inspect workspace and initialize clean monorepo directory structure
- [x] Create `README.md`, `docs/PROJECT_OVERVIEW.md`, and `docs/ROADMAP.md`
- [x] Add Python `.gitignore` and safe `.env.example` placeholder template
- [ ] Initialize Git repository / initial commit (pending user review)

---

## Phase 1: Backend Foundation & Core Configuration *(Planned)*
- Set up Python 3.11 dependency management (`pyproject.toml` / `requirements.txt`)
- Implement `core/` configuration management with Pydantic Settings and structured logging
- Create FastAPI application entrypoint with `/health` and metadata endpoints
- Configure `pytest` and write initial unit/integration smoke tests

---

## Phase 2: Database & Core Domain Models *(Planned)*
- Configure PostgreSQL connection, SQLAlchemy async/sync session management, and Alembic migrations
- Design and migrate foundational domain models:
  - Projects, Tasks, Subtasks, Deadlines, and Status Tracking
  - Notes / Knowledge items
  - Audit logs and Pending Approval records
- Implement `services/` and REST API endpoints for core task & project management

---

## Phase 3: Provider-Configurable LLM & Core LangGraph Assistant *(Planned)*
- Build provider-configurable LLM client abstraction in `core/` or `services/`
- Implement initial LangGraph state machine (`graph/`) and conversational chat endpoint
- Add first read/write internal tools (`tools/`) for managing tasks and projects via natural language
- Add `tests/agent/` evaluation tests for graph execution and tool selection

---

## Phase 4: Human-in-the-Loop Approval System & Guardrails *(Planned)*
- Classify tools by risk level (read-only vs. sensitive/external mutation)
- Implement LangGraph interrupt/resume checkpoints for sensitive actions
- Build approval queue services, endpoints, and `tests/security/` test suite

---

## Phase 5: Personal Memory & Knowledge Retrieval *(Planned)*
- Implement short-term thread/conversation persistence
- Add long-term structured memory (preferences, goals, facts)
- Integrate `pgvector` for semantic document and memory retrieval
- Build File & Document Assistant capabilities

---

## Phase 6: Background Workers, Scheduling & Daily Planning *(Planned)*
- Implement `workers/` for scheduled jobs and asynchronous background processing
- Add calendar/meeting reminder workflows, daily planning summaries, and notification delivery

---

## Phase 7: External Integrations & Specialized Assistants *(Planned)*
Add external platform adapters incrementally in `integrations/` alongside domain agents in `agents/`:
- **Productivity & Comms**: Google Calendar & Gmail Assistant, Web Research Assistant
- **Career & Learning**: Career / Job-Search Assistant, Learning & Coding/Project Assistant
- **Social & Messaging**: LinkedIn Assistant, YouTube Assistant, Facebook & Instagram Assistant, WhatsApp Business integration

---

## Phase 8: Multi-Agent Architecture & Web Dashboard *(Planned)*
- Evolve orchestration into coordinated multi-agent workflows (supervisor + domain specialists)
- Initialize `frontend/` with **Next.js, React, TypeScript, and Tailwind CSS**
- Build dashboard views for chat, tasks/projects, calendar, memory/knowledge, and pending approvals

---

## Phase 9: Containerization, Hardening & Voice *(Later Phase)*
- Add Dockerfiles and compose configurations in `infra/`
- Production observability, rate limiting, and security hardening
- Explore Voice Assistant interface (speech-to-text / text-to-speech)
