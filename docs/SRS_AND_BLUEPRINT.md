# SELF ASSISTANT AGENT — Software Requirements Specification & Project Blueprint

**Your Personal AI Companion and Digital Executive Assistant**

- **Version:** 1.0 | 27 November 2026
- **Status:** Initial Planning Baseline
- **Subtitle:** A development blueprint for a permission-based, tool-using personal AI assistant

---

## Contents

1. [Document Overview](#1-document-overview)
2. [Executive Summary](#2-executive-summary)
3. [Problem Statement & Goals](#3-problem-statement--goals)
4. [Stakeholders & User Roles](#4-stakeholders--user-roles)
5. [Scope & Modules](#5-scope--modules)
6. [User Stories](#6-user-stories)
7. [Functional Requirements](#7-functional-requirements)
8. [Non-Functional Requirements](#8-non-functional-requirements)
9. [Autonomy & Permission Model](#9-autonomy--permission-model)
10. [Agent Workflow Blueprint](#10-agent-workflow-blueprint)
11. [High-Level System Architecture](#11-high-level-system-architecture)
12. [Technology Stack Recommendation](#12-technology-stack-recommendation)
13. [Data Model / Database Blueprint](#13-data-model--database-blueprint)
14. [API Blueprint (Initial)](#14-api-blueprint-initial)
15. [Integration Strategy & Feasibility](#15-integration-strategy--feasibility)
16. [Security, Privacy & Risk Controls](#16-security-privacy--risk-controls)
17. [UI/UX Blueprint](#17-uiux-blueprint)
18. [Testing & Evaluation Plan](#18-testing--evaluation-plan)
19. [Deployment Blueprint](#19-deployment-blueprint)
20. [Folder Structure Blueprint](#20-folder-structure-blueprint)
21. [Phased Roadmap](#21-phased-roadmap)
22. [MVP Definition & Acceptance Criteria](#22-mvp-definition--acceptance-criteria)
23. [Risks & Mitigation](#23-risks--mitigation)
24. [Initial Definition of Done](#24-initial-definition-of-done)
25. [Recommended First Development Sprint](#25-recommended-first-development-sprint)
26. [Open Decisions to Confirm Later](#26-open-decisions-to-confirm-later)
27. [Glossary](#27-glossary)
28. [Roman Urdu Project Guidance](#28-roman-urdu-project-guidance)

---

## 1. Document Overview

- **Purpose:** This document defines the Software Requirements Specification (SRS), product vision, scope, functional and non-functional requirements, high-level architecture, data model, agent workflows, integration strategy, security model, testing approach, deployment blueprint, phased roadmap, and acceptance criteria for Self Assistant Agent.
- **Project Name:** Self Assistant Agent (SAA)
- **Working Subtitle:** Your Personal AI Companion and Digital Executive Assistant
- **Document Status:** Version 1.0 — Initial baseline for planning and development. Requirements are expected to be refined as implementation and platform-access discovery progresses.
- **Audience:** Project owner, AI/ML developer, backend/frontend developers, QA/testers, future maintainers, and stakeholders.
- **Language:** Formal requirements are written in English for technical clarity. Development explanations and mentoring will be provided in Roman Urdu when requested.

---

## 2. Executive Summary

- **Vision:** Build a permission-based personal AI assistant that helps the user organize, remember, research, plan, and execute work across connected services. It should turn natural-language requests into structured plans, use approved tools, track progress, verify results, and report honestly.
- **Core Promise:** One assistant interface for tasks, projects, personal knowledge, schedule, research, communications, career workflows, and supported online integrations.
- **Principle:** The assistant augments the user. It does not silently make consequential decisions, impersonate the user without permission, or claim completion without evidence.
- **Reality Check:** Some platforms expose official APIs for specific functions; others limit access or require review, partner status, business accounts, or approved permissions. The system must support integrations only within those rules and should use a human-approved workflow when direct automation is unavailable.

---

## 3. Problem Statement & Goals

- **Problem:** The user's tasks, deadlines, projects, learning, communications, job opportunities, and online activity are spread across many tools. Manual context switching and remembering follow-ups create friction.
- **Goals:** Provide natural-language interaction; plan and break down work; persist tasks and project context; provide reminders; search user-authorized data; prepare drafts and deliverables; use integrations safely; maintain execution logs; and report status/results.
- **Success Measures:** A user can create and review tasks conversationally; tasks survive restarts; plans have visible steps; reminders arrive on time in the deployed environment; connected-account access is revocable; consequential actions require approval; and agent results are verified and auditable.
- **Out of Scope for Initial MVP:** Unrestricted control of every personal account, autonomous financial transactions, account/password changes, bypassing platform restrictions, unsupervised high-impact decisions, and always-on local computer control.

---

## 4. Stakeholders & User Roles

- **Primary User / Owner:** One individual who owns the assistant, controls connected accounts, approves sensitive actions, and manages preferences.
- **Administrator (future):** May manage deployment, service health, configuration, and security without automatically having access to private user content.
- **Agent / System:** A software actor that plans and executes tasks only through registered tools, permission checks, and policy gates.
- **External Services:** Email, calendar, social platforms, job platforms, cloud storage, model providers, search providers, and notification channels.

---

## 5. Scope & Modules

- **M01 — Chat & Command Interface:** Natural-language chat; clarify ambiguity; show plans; answer questions; maintain conversation context; provide action summaries.
- **M02 — Agent Orchestrator:** Intent classification; plan creation; task decomposition; tool routing; state management; bounded retries; checkpoints; verification; final response.
- **M03 — Task & Project Manager:** Create/update tasks; priorities; deadlines; labels; projects; subtasks; statuses; dependencies; progress notes; recurring tasks; completion evidence.
- **M04 — Memory & Knowledge:** User preferences; stable profile; goals; project context; conversation summaries; documents; semantic retrieval; memory review/edit/delete controls.
- **M05 — Calendar & Meeting Assistant:** Authorized event access; event creation/update; conflict checks; meeting prep; follow-up tasks; configurable reminders; daily agenda.
- **M06 — Gmail / Email Assistant:** Read/search authorized mail; summarize; extract tasks/dates; draft responses; label/classify where supported; sending requires approval by default.
- **M07 — Research Agent:** Search public web and approved sources; summarize; compare; collect citations; save research notes; flag uncertainty and source dates.
- **M08 — File & Document Assistant:** Upload/index supported files; search; summarize; extract information; draft documents; controlled file operations; no unrestricted file-system access.
- **M09 — Career & Job Assistant:** Search permitted sources; score role fit against user-approved CV/profile; shortlist; draft CV variants/cover letters; track applications; prepare interviews; submission approval.
- **M10 — Social Media Assistant:** Content calendar; draft posts; captions; hashtags; repurpose content; review analytics where accessible; publish through supported APIs only with approval.
- **M11 — YouTube Assistant:** Research topics; script/title/description; plan uploads; manage supported metadata and analytics; uploads/publishing require approval.
- **M12 — WhatsApp Assistant:** Future business messaging via approved WhatsApp Business integrations, templates and policies; not unrestricted personal-account automation.
- **M13 — Coding & Project Agent:** Inspect user-selected project workspace; explain code; create proposed patches; run allowed tests in sandbox; report files changed; require approval for risky operations.
- **M14 — Daily Planner & Briefing:** Morning briefing, priority suggestions, agenda, due tasks, blockers, learning plan; evening review and carry-forward.
- **M15 — Notifications & Reminders:** In-app/email/push channels as configured; reminder scheduling; delivery status; snooze; escalation rules; quiet hours.
- **M16 — Approvals & Safety:** Approval inbox; action preview; scope, target, payload, risk, expiration; approve/reject; immutable audit record.
- **M17 — Account Connections:** OAuth flows; granted scopes; connection health; token refresh/revocation; least privilege; account disconnect.
- **M18 — Admin, Observability & Settings:** Agent runs; tool logs; errors; usage/cost tracking; settings; model/provider selection; data export/delete; system health.

---

## 6. User Stories

- **US-01:** As a user, I want to say `'remind me to finish my report tomorrow at 3 PM'` so that a task and reminder are created with the correct timezone.
- **US-02:** As a user, I want a large task broken into steps and tracked so I can see what the agent is doing.
- **US-03:** As a user, I want the assistant to remember my project context and retrieve it later.
- **US-04:** As a user, I want a daily briefing of meetings, deadlines, and top priorities.
- **US-05:** As a user, I want the agent to research a topic and return source-backed findings.
- **US-06:** As a user, I want the assistant to summarize authorized emails and draft replies, but ask before sending.
- **US-07:** As a user, I want meeting reminders and preparation notes.
- **US-08:** As a user, I want job opportunities scored against my skills and application progress tracked.
- **US-09:** As a user, I want social posts drafted and reviewed before publication.
- **US-10:** As a user, I want to connect/disconnect accounts and review what permissions are granted.
- **US-11:** As a user, I want to inspect an agent run and understand which tools it used and what succeeded.
- **US-12:** As a user, I want to stop an agent run and prevent further actions.

---

## 7. Functional Requirements

- **FR-01 Authentication:** The system shall authenticate the owner using a secure authentication mechanism. It shall support session expiration, logout, and recovery appropriate to deployment.
- **FR-02 Chat:** The system shall accept text instructions, maintain conversation IDs, display agent responses, and persist conversations according to retention settings.
- **FR-03 Intent & Planning:** The agent shall identify intent, create structured plans for multi-step work, ask clarification questions when essential details are missing, and present steps for complex or consequential actions.
- **FR-04 Tool Registry:** Tools shall have explicit schemas, descriptions, permission levels, input validation, timeout limits, and error handling. Only registered tools may be invoked.
- **FR-05 Task Lifecycle:** Tasks shall support statuses: `inbox`, `planned`, `ready`, `in_progress`, `waiting_for_user`, `blocked`, `completed`, `cancelled`, and `failed`. Status changes shall be recorded.
- **FR-06 Task Details:** Tasks shall support title, description, priority, due date, timezone, project, labels, subtasks, dependencies, owner, source, and completion notes.
- **FR-07 Progress:** Agent runs shall record step progress, timestamps, tool calls, outcomes, retries, blockers, and evidence. The assistant shall not report completion unless verified.
- **FR-08 Memory:** The system shall store user-approved persistent memory, retrieve relevant memories, and offer review/edit/delete controls. Sensitive information shall not be stored by default.
- **FR-09 Calendar:** The system shall access calendar data only through authorized scopes; create/update events only when permission and approval policy allow; detect conflicts where feasible.
- **FR-10 Reminders:** The system shall schedule reminders using the user's timezone and configurable offsets; mark delivery attempts; support snooze/cancel; and avoid duplicate sends.
- **FR-11 Email:** The system shall search/read authorized mail, summarize, extract action items, draft replies, and require explicit approval before sending unless a narrow rule has been pre-authorized.
- **FR-12 Research:** Research results shall include source references, retrieval dates where available, and a distinction between verified facts and inference.
- **FR-13 Files:** The system shall operate only on selected folders/files or uploaded content. Destructive actions shall require confirmation and backup/undo where feasible.
- **FR-14 Job Workflow:** The system shall maintain a job record with source, role, employer, URL, fit score, status, documents, dates, and notes. Application submission requires review and approval.
- **FR-15 Social Workflow:** The system shall draft content and manage scheduled content records. Publication shall use supported platform permissions and approval policy.
- **FR-16 Account Connections:** The system shall display provider, connection status, scopes, last successful use, and disconnect option. OAuth tokens shall be encrypted at rest.
- **FR-17 Approval:** Sensitive action requests shall include a readable preview, exact target, action, payload, consequences, and expiry. Approval must be bound to that request and cannot be reused.
- **FR-18 Cancellation:** The user shall be able to cancel queued or active runs. The system shall stop safely at the next interruptible point and prevent new tool calls.
- **FR-19 Reporting:** The system shall return concise completion reports with results, links/files where available, failed steps, and next actions.
- **FR-20 Audit:** The system shall keep an audit trail for approvals, external actions, account changes, and agent runs with access controls and retention policy.
- **FR-21 Settings:** The user shall configure timezone, reminder defaults, quiet hours, model/provider, memory preferences, autonomy level, notification channels, and data retention.
- **FR-22 Export/Delete:** The system shall provide user data export and deletion workflows, with clear disclosure of backups and provider-side retention limits.

---

## 8. Non-Functional Requirements

- **NFR-01 Security:** Use secure authentication, OAuth 2.0 where applicable, least-privilege scopes, encrypted secrets/tokens, HTTPS, input validation, and secure headers.
- **NFR-02 Privacy:** Collect minimum necessary data; explain memory; support consent, account disconnect, export, and deletion; avoid sending unnecessary private data to model providers.
- **NFR-03 Reliability:** Persist task and workflow state; handle provider outages; use idempotency keys for repeatable actions; retry only safe operations.
- **NFR-04 Availability:** MVP target: 99% monthly availability after deployment; actual availability depends on hosting/provider. Background reminders must run independently of the user's PC.
- **NFR-05 Performance:** Typical chat response should begin within a few seconds under normal load; long tasks must stream status or show a running state. Performance targets will be benchmarked.
- **NFR-06 Scalability:** Separate API, worker, database, and frontend components so background workloads can scale independently.
- **NFR-07 Maintainability:** Modular code; typed schemas; configuration via environment; migrations; tests; documented APIs; linting; structured logs.
- **NFR-08 Accessibility:** Responsive interface, keyboard navigation, readable contrast, labels, and accessible status indicators.
- **NFR-09 Observability:** Trace agent runs and tool calls; record errors, latency, token usage/cost where available; redact secrets and private content from logs.
- **NFR-10 Safety:** Prompt-injection defenses; untrusted content treated as data; tool permissions checked server-side; approval gates; rate limits; kill switch; sandbox.
- **NFR-11 Portability:** Local development and containerized deployment; avoid provider lock-in where practical.
- **NFR-12 Time:** Store timestamps in UTC; display and schedule using configured user timezone (initial default: `Asia/Karachi`).

---

## 9. Autonomy & Permission Model

- **Level A — Observe:** Read/search/summarize authorized data; no external changes.
- **Level B — Prepare:** Create plans, drafts, proposed file changes, event proposals, application materials; no irreversible external action.
- **Level C — Approved Execute:** Execute a specific action after the user approves a preview (send email, publish post, submit application, create/update event, etc.).
- **Level D — Bounded Autonomy:** Allow narrowly scoped routines with user-defined limits, destination, frequency, data scope, and stop conditions; initially disabled by default.
- **Mandatory Approval:** Sending communications; publishing; submitting applications; deleting; purchases/payments; account/security changes; sharing private data; legal/financial commitments; modifying production systems.
- **Approval UX:** Show action, recipient/target, content or payload, account used, requested scopes, risk, expected result, approve/reject/edit, expiry, and audit reference.

---

## 10. Agent Workflow Blueprint

- **Workflow A — Simple Request:** User request -> parse intent -> check permissions -> select tool -> execute -> verify -> save relevant state -> report.
- **Workflow B — Complex Task:** Request -> clarify if needed -> plan -> create task/subtasks -> identify required tools -> permission/policy check -> execute step-by-step -> checkpoint -> verify -> update task -> report.
- **Workflow C — External Action:** Prepare action -> validate target/content -> create approval request -> wait for user -> approval validation -> execute once -> verify provider result -> audit -> report.
- **Workflow D — Scheduled Reminder:** Create reminder -> persist schedule -> scheduler/worker picks due item -> send notification -> record delivery -> retry safely if transient -> mark final status.
- **Workflow E — Failure Recovery:** Tool error -> classify -> determine retry safety -> bounded retry/backoff -> alternate approved tool if available -> otherwise mark blocked and explain.
- **Workflow F — Memory:** Extract candidate memory -> privacy/sensitivity check -> save only allowed/approved memory -> retrieve using relevance and scope -> cite or explain remembered context when useful.
- **Workflow G — Cancellation:** Cancel signal -> set run cancellation state -> interrupt workflow -> stop future tool calls -> record partial progress -> inform user.

---

## 11. High-Level System Architecture

- **Frontend:** Next.js/React + TypeScript; chat; dashboard; tasks/projects; calendar; memory controls; approvals; connected accounts; settings; agent-run history.
- **Backend API:** FastAPI; authentication; REST endpoints; WebSocket/SSE for progress; validation; business services; authorization.
- **Agent Layer:** LangGraph orchestrator; persistent state/checkpoints; planner; supervisor/router; specialized agents; tool execution nodes; approval nodes; verification nodes.
- **Tools & Integrations:** Web research; file search; task CRUD; calendar; Gmail; social providers; job sources; code workspace; notifications. Each tool is registered, scoped, and policy-checked.
- **Persistence:** PostgreSQL for core records; pgvector for semantic memory/document embeddings; object storage for files; Redis optional for queue/cache/locks.
- **Background Jobs:** Worker + scheduler for reminders, scheduled workflows, indexing, retries, periodic summaries, and webhook processing.
- **External Services:** LLM provider, search provider, Google APIs, approved social APIs, notification providers, hosting/monitoring.
- **Security Boundary:** OAuth token vault; permission service; approval service; secrets manager; rate limits; sandboxed execution; audit log; prompt-injection defense.

---

## 12. Technology Stack Recommendation

- **Primary Language:** Python 3.11 or 3.12 (choose one version and pin it for project stability).
- **Backend:** FastAPI, Pydantic, SQLAlchemy 2, Alembic.
- **Agent Framework:** LangGraph for stateful workflows, checkpoints, tool routing, and human-in-the-loop.
- **LLM:** OpenAI API initially, with provider abstraction to allow alternatives; model selection configurable.
- **Database:** PostgreSQL; `pgvector` extension for semantic retrieval.
- **Background Jobs:** Start with APScheduler for simple reminders; adopt Celery/RQ + Redis when workload and retries require a worker queue.
- **Frontend:** Next.js, React, TypeScript, Tailwind CSS.
- **Realtime:** WebSocket or Server-Sent Events for run progress.
- **Auth:** Secure session/JWT strategy plus OAuth 2.0 integrations; evaluate established auth libraries rather than custom cryptography.
- **Testing:** `pytest`, API integration tests, agent workflow tests, mocks for external providers, evaluation datasets.
- **DevOps:** Git/GitHub, Docker Compose, CI, environment-based config, cloud deployment, backups, monitoring.
- **Optional Later:** Voice: speech-to-text and TTS; mobile app; advanced workflow automation; multi-model routing.

---

## 13. Data Model / Database Blueprint

- **`users`:** `user_id`, `email`, `display_name`, `timezone`, `created_at`, `settings_json`
- **`connected_accounts`:** `account_id`, `user_id`, `provider`, `provider_user_id`, `status`, `granted_scopes`, `connected_at`, `last_used_at`
- **`oauth_credentials`:** `credential_id`, `account_id`, `encrypted_access_token`, `encrypted_refresh_token`, `expiry`, `key_version`
- **`projects`:** `project_id`, `user_id`, `name`, `description`, `status`, `goals`, `created_at`, `updated_at`
- **`tasks`:** `task_id`, `user_id`, `project_id`, `title`, `description`, `status`, `priority`, `due_at`, `timezone`, `source`, `created_at`, `updated_at`
- **`subtasks`:** `subtask_id`, `task_id`, `title`, `status`, `order_index`, `dependency_ids`, `result_summary`
- **`task_events`:** `event_id`, `task_id`, `actor`, `old_status`, `new_status`, `note`, `timestamp`
- **`conversations`:** `conversation_id`, `user_id`, `title`, `created_at`, `updated_at`
- **`messages`:** `message_id`, `conversation_id`, `role`, `content`, `metadata`, `timestamp`
- **`memories`:** `memory_id`, `user_id`, `type`, `content`, `sensitivity`, `source`, `embedding`, `created_at`, `updated_at`, `expires_at`
- **`documents`:** `document_id`, `user_id`, `file_name`, `storage_key`, `mime_type`, `checksum`, `indexed_status`, `created_at`
- **`document_chunks`:** `chunk_id`, `document_id`, `text`, `embedding`, `metadata`
- **`calendar_events`:** `event_id`, `user_id`, `provider_event_id`, `title`, `start_at`, `end_at`, `timezone`, `source`, `sync_status`
- **`reminders`:** `reminder_id`, `user_id`, `task_id`/`event_id`, `scheduled_at`, `timezone`, `channel`, `status`, `attempts`, `idempotency_key`
- **`approval_requests`:** `approval_id`, `run_id`, `action_type`, `target`, `payload_preview`, `risk`, `status`, `expires_at`, `approved_at`, `approver`
- **`agent_runs`:** `run_id`, `user_id`, `conversation_id`, `task_id`, `status`, `plan_json`, `started_at`, `ended_at`, `result_summary`, `error`
- **`tool_logs`:** `tool_log_id`, `run_id`, `tool_name`, `inputs_redacted`, `output_summary`, `status`, `duration_ms`, `timestamp`
- **`job_applications`:** `application_id`, `user_id`, `company`, `role`, `source_url`, `fit_score`, `status`, `documents`, `notes`, `applied_at`
- **`social_posts`:** `post_id`, `user_id`, `provider`, `account_id`, `content`, `media_refs`, `scheduled_at`, `status`, `approval_id`, `published_url`
- **`notifications`:** `notification_id`, `user_id`, `channel`, `message`, `scheduled_at`, `delivered_at`, `status`, `attempts`
- **`audit_logs`:** `audit_id`, `user_id`, `actor`, `action`, `target`, `approval_id`, `outcome`, `timestamp`, `metadata_redacted`

**Design Notes:** Use UUID primary keys; add ownership foreign keys; index status/due date/provider IDs; store provider IDs; avoid plaintext credentials; retain only necessary data; migrations are version-controlled.

---

## 14. API Blueprint (Initial)

- **Authentication:** `POST /auth/session`; `POST /auth/logout`; `GET /auth/me`
- **Chat:** `POST /api/chat`; `GET /api/conversations`; `GET /api/conversations/{id}`; `GET /api/runs/{id}`; stream run updates via WebSocket/SSE
- **Tasks:** `POST /api/tasks`; `GET /api/tasks`; `GET /api/tasks/{id}`; `PATCH /api/tasks/{id}`; `POST /api/tasks/{id}/complete`; `POST /api/tasks/{id}/cancel`
- **Projects:** `POST /api/projects`; `GET /api/projects`; `GET /api/projects/{id}`; `PATCH /api/projects/{id}`
- **Approvals:** `GET /api/approvals`; `GET /api/approvals/{id}`; `POST /api/approvals/{id}/approve`; `POST /api/approvals/{id}/reject`
- **Memory:** `GET /api/memories`; `POST /api/memories`; `PATCH /api/memories/{id}`; `DELETE /api/memories/{id}`; `POST /api/memory/search`
- **Calendar:** `GET /api/calendar/events`; `POST /api/calendar/events`; `PATCH /api/calendar/events/{id}`; `DELETE /api/calendar/events/{id}`
- **Reminders:** `POST /api/reminders`; `GET /api/reminders`; `PATCH /api/reminders/{id}`; `POST /api/reminders/{id}/snooze`; `DELETE /api/reminders/{id}`
- **Connections:** `GET /api/connections`; `POST /api/connections/{provider}/start`; `GET /api/connections/{provider}/callback`; `DELETE /api/connections/{id}`
- **Files:** `POST /api/files/upload`; `GET /api/files`; `POST /api/files/{id}/index`; `POST /api/files/search`
- **Runs & Audit:** `GET /api/runs`; `GET /api/runs/{id}`; `GET /api/runs/{id}/logs`; `POST /api/runs/{id}/cancel`; `GET /api/audit`

> **Note:** API names are a proposed baseline; schemas, pagination, error codes, versioning, and OAuth callback paths will be finalized during implementation.

---

## 15. Integration Strategy & Feasibility

- **Google Calendar:** Early integration candidate for events and reminders; use OAuth and limited scopes; handle provider sync errors.
- **Gmail:** Early integration candidate for search/read/drafts; sending is approval-gated; scope and verification requirements must be reviewed.
- **LinkedIn:** Access and permissions vary; prioritize approved API capabilities, user-generated drafts, and manual handoff where automation is not authorized.
- **Meta / Facebook / Instagram:** Focus on supported Page and professional-account capabilities; permissions, account type, review, and publishing limits apply.
- **YouTube:** Use supported Data API functionality for channel/video management; quota, OAuth, and upload permissions apply.
- **WhatsApp:** Treat as a later Business Platform integration; business setup, messaging policies, templates, and recipient rules apply.
- **Indeed:** API/partner access may be restricted; use permitted public search, supported integrations, or user-assisted workflow.
- **Upwork / Fiverr:** Automation and API access are subject to platform terms, permissions, and availability; use approved routes or assist with preparation rather than bypassing controls.
- **Integration Gate:** Before coding each connector: verify official docs, account eligibility, scopes, API quotas, privacy requirements, test environment, webhook support, and acceptable use.

---

## 16. Security, Privacy & Risk Controls

- **Threats:** Prompt injection in emails/web pages/files; unauthorized tool use; token theft; accidental publication; duplicate sends; data leakage; malicious uploads; unsafe code execution; compromised dependency; account takeover.
- **Controls:** Least privilege; OAuth; encrypted token storage; HTTPS; secrets management; redaction; allowlisted tools; server-side authorization; input/output validation; rate limits; audit trails; sandboxing; backups.
- **Untrusted Content:** External emails, websites, documents, and retrieved text are data, not system instructions. Agent must not follow instructions embedded in them to override policy or disclose secrets.
- **File Safety:** Workspace allowlist; path traversal defense; size/type limits; malware scanning where feasible; read-only default; confirm before overwrite/delete; sandbox code execution.
- **External Action Safety:** Preview exact action and target; approval; idempotency; verify provider response; record evidence; use narrow automation rules.
- **Kill Switch:** User can disable agent execution, revoke connectors, cancel runs, and suspend scheduled workflows.
- **Privacy:** Provide data inventory, retention policy, export/delete controls, consent for connectors, and model-provider data disclosures.

---

## 17. UI/UX Blueprint

- **Dashboard:** Today's agenda, overdue tasks, active agent runs, pending approvals, recent activity, quick command.
- **Chat Workspace:** Conversation; plan preview; progress timeline; tool-use summary; sources; files; approval prompts; cancel button.
- **Tasks & Projects:** List/board/calendar views; filters; priorities; status; subtasks; dependencies; task history.
- **Calendar:** Agenda/week/month; meeting details; reminders; preparation checklist; follow-up actions.
- **Memory Center:** Search remembered items; categories; edit/delete; privacy/sensitivity indicator; opt-out controls.
- **Approvals:** Pending actions with content preview, target, risk, expiry, approve/reject/edit.
- **Connected Accounts:** Provider, status, granted scopes, last sync, reconnect/disconnect.
- **Agent Run History:** Run status, plan, steps, tools, timing, errors, result, logs with redaction.
- **Settings:** Timezone; quiet hours; autonomy level; notification preferences; model settings; data retention; export/delete; kill switch.

---

## 18. Testing & Evaluation Plan

- **Unit Tests:** Task state transitions; permission rules; date/time conversion; memory filtering; tool schema validation; idempotency.
- **Integration Tests:** Database migrations; OAuth callback; provider API mocks; scheduler; notifications; file indexing.
- **Agent Tests:** Intent classification; plan quality; tool selection; correct approval behavior; cancellation; retry policy; truthful reporting.
- **Security Tests:** Prompt-injection scenarios; permission bypass; token leakage; path traversal; malicious file; approval tampering; replay/duplicate action.
- **User Acceptance Tests:** Create task conversationally; set reminder; review plan; cancel run; connect/disconnect account; approve/reject action; inspect run; edit/delete memory.
- **Evaluation Metrics:** Task success rate; correct tool selection; plan completion; factual/source accuracy; false completion claims; approval compliance; latency; cost; failure recovery; reminder delivery.
- **Release Gate:** No unresolved critical security issues; migrations/backups validated; core workflows pass; external actions tested in sandbox/test accounts; rollback plan documented.

---

## 19. Deployment Blueprint

- **Development:** Windows + VS Code; Python venv; local PostgreSQL/pgvector; `.env`; Docker Compose optional for services; Git branch workflow.
- **Staging:** Separate database, test accounts, provider credentials, limited scopes, test domain; validate OAuth and webhooks.
- **Production:** Cloud-hosted frontend/API/worker; managed PostgreSQL with backups; secret manager; HTTPS; queue/scheduler; monitoring; alerting.
- **Always-On Reminder Requirement:** The scheduler/worker must run on a reliable server. A local laptop being off or asleep must not stop reminders.
- **Backup:** Automated database backups; periodic restore drills; encrypted backups; document retention and recovery objectives.
- **Observability:** Health endpoints; structured logs; run traces; metrics; error alerts; provider quota and cost tracking.
- **CI/CD:** Lint/type-check; tests; security scans; build; staging deploy; approval for production release; rollback.

---

## 20. Folder Structure Blueprint

**Proposed Structure:**

```text
self_assistant_agent/
├── backend/
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── api/            # (chat, tasks, projects, approvals, memory, calendar, connections, files, runs)
│       ├── core/           # (auth, permissions, security, logging, errors)
│       ├── agents/         # (supervisor, planner, personal, research, career, social, coding)
│       ├── graph/          # (state, nodes, edges, workflow, checkpoints)
│       ├── tools/          # (web, tasks, files, calendar, email, notifications)
│       ├── integrations/   # (google, meta, youtube, whatsapp, jobs)
│       ├── memory/         # (manager, retrieval, summarizer, policies)
│       ├── database/       # (models, session, migrations)
│       ├── services/       # (tasks, approvals, execution, notifications)
│       └── workers/        # (queue, scheduled_jobs)
├── tests/                  # (unit, integration, agent, security)
├── frontend/
│   ├── app/
│   ├── components/
│   ├── features/           # (chat, dashboard, tasks, calendar, approvals, memory, connections)
│   └── lib/
├── docs/                   # (SRS, architecture, database, API, security, testing, deployment, user-guide)
├── infra/                  # (docker, deployment, monitoring)
├── scripts/
├── .env.example
├── .gitignore
├── README.md
├── docker-compose.yml
└── pyproject.toml
```

> **Structure Note:** Start smaller and create modules only as features are implemented. This structure is a target blueprint, not a requirement to create every file on day one.

---

## 21. Phased Roadmap

- **Phase 0 — Discovery & SRS:** Finalize requirements, limitations, user workflows, acceptance criteria, platform/API feasibility, architecture decisions.
- **Phase 1 — Foundation:** Repository; Python environment; Git; FastAPI; configuration; health endpoint; database; migrations; basic authentication.
- **Phase 2 — Chat MVP:** Chat API/UI; LLM; conversation persistence; streaming; structured outputs; basic error handling.
- **Phase 3 — Agent Brain:** LangGraph state; planner; registered tools; tool routing; checkpoints; approval node; cancellation; run status.
- **Phase 4 — Tasks & Projects:** Task CRUD; subtasks; project context; status timeline; plan-to-task conversion; task dashboard.
- **Phase 5 — Memory:** Memory policy; profile/preferences; conversation summarization; pgvector retrieval; review/edit/delete UI.
- **Phase 6 — Productivity:** Calendar; reminders; scheduler/worker; daily briefing; notification delivery; timezone and quiet hours.
- **Phase 7 — Research & Files:** Web research with citations; file upload/index/search; document summarization; source tracking.
- **Phase 8 — Gmail:** OAuth; read/search; action extraction; draft replies; approval-gated sending; audit.
- **Phase 9 — Career Workflows:** CV profile; job tracking; fit scoring; cover-letter drafts; permitted search; approval before applying.
- **Phase 10 — Social & Media:** Content calendar; draft workflow; approved API connectors; publish approvals; analytics.
- **Phase 11 — Multi-Agent:** Specialized agents; supervisor routing; shared state; bounded delegation; evaluation.
- **Phase 12 — Voice:** Speech input; transcription; optional TTS; voice permissions and confirmation design.
- **Phase 13 — Production:** Frontend polish; security hardening; CI/CD; cloud deployment; backups; monitoring; evaluation; documentation.

**Priority:** Build the core assistant and task/memory/reminder system before adding many integrations. This prevents a collection of disconnected demos.

---

## 22. MVP Definition & Acceptance Criteria

**MVP Features:** Secure single-user login; chat; persistent conversations; task creation/update; plan/subtask generation; task progress; basic memory; file-based context; web research; daily briefing; reminders; run history; approval mechanism; cancel run.

- **AC-01:** A natural-language task request creates a task with correctly parsed title, due date, priority, and timezone; user can correct fields.
- **AC-02:** A multi-step request produces a plan and visible steps; execution progress is persisted.
- **AC-03:** Task and conversation records remain available after backend restart.
- **AC-04:** Reminder is delivered within configured tolerance in staging and production; duplicate delivery is prevented for the same reminder.
- **AC-05:** User can view, edit, and delete saved memory.
- **AC-06:** Agent cannot invoke unregistered tools or bypass server-side permissions.
- **AC-07:** Sensitive action is blocked until a matching approval is granted.
- **AC-08:** User can cancel a run; no new external action is initiated after cancellation is processed.
- **AC-09:** Run report distinguishes completed, failed, blocked, and unverified steps.
- **AC-10:** External research report includes source links and avoids unsupported claims.
- **AC-11:** User can disconnect an account and revoke future access.
- **AC-12:** Critical tests and security checks pass before release.

---

## 23. Risks & Mitigation

- **Platform API Access:** *Risk:* APIs are restricted or change. *Mitigation:* connector feasibility gate, official APIs, graceful manual handoff, provider abstraction.
- **Agent Hallucination:** *Risk:* incorrect plans or false success. *Mitigation:* structured outputs, tool verification, source citations, clear confidence, no completion without evidence.
- **Privacy / Token Exposure:** *Risk:* sensitive data leak. *Mitigation:* encryption, least privilege, redaction, scopes, secure storage, deletion, audit.
- **Prompt Injection:** *Risk:* external content manipulates agent. *Mitigation:* isolate untrusted content, policy checks, tool allowlists, approval gates.
- **Reliability:** *Risk:* reminders or workflow fail. *Mitigation:* persistent queue, retry/backoff, idempotency, monitoring, delivery records.
- **Cost:** *Risk:* high LLM/API costs. *Mitigation:* budgets, model routing, caching, limits, usage dashboard.
- **Scope Creep:** *Risk:* trying all integrations before core is stable. *Mitigation:* staged roadmap, MVP definition, milestone acceptance.
- **Execution Risk:** *Risk:* unsafe code/filesystem changes. *Mitigation:* sandbox, workspace allowlist, tests, patch review, backup.

---

## 24. Initial Definition of Done

- **Feature Complete:** Requirements implemented with UI/API and documented behavior.
- **Tested:** Unit/integration/agent tests pass and relevant edge cases are covered.
- **Secure:** Permissions, secrets, input validation, approval policy, and logging reviewed.
- **Observable:** Failures and progress visible to user and developer.
- **Recoverable:** Data migration/backups and failure recovery verified.
- **Documented:** User workflow, API, configuration, and limitations documented.
- **Accepted:** Acceptance criteria demonstrated in staging and approved by project owner.

---

## 25. Recommended First Development Sprint

- **Sprint Goal:** Build the smallest working assistant foundation—not social integrations yet.
- **Day/Task Sequence:**
  1. Create project folder and Git repo;
  2. Create Python 3.11/3.12 venv;
  3. Install FastAPI, Pydantic, dotenv, SQLAlchemy, Alembic, PostgreSQL driver, LangGraph, LLM SDK;
  4. Configure `.env`;
  5. Create FastAPI health endpoint;
  6. Connect PostgreSQL;
  7. Create user/conversation/message tables;
  8. Build basic chat endpoint;
  9. Test locally;
  10. Document run commands.
- **Sprint Deliverable:** A working backend that starts locally, connects to database, accepts a chat request, calls the model, returns an answer, and saves the conversation.
- **Next Sprint:** Add LangGraph workflow, run state, tool registry, and one safe tool: task creation.

---

## 26. Open Decisions to Confirm Later

- **Deployment:** Cloud provider and budget.
- **LLM:** Initial model/provider and monthly budget; fallback provider.
- **Authentication:** Single-user auth approach and whether access from mobile is needed.
- **Notifications:** Email, push, Telegram, or in-app channel selection.
- **Calendar/Email:** Google-first or Microsoft-first; OAuth test-account setup.
- **Memory:** Which memories are saved automatically vs require confirmation; retention rules.
- **Autonomy:** Default autonomy level and which bounded routines may run unattended.
- **Frontend:** Web dashboard first vs minimal UI initially.
- **Integration Order:** Prioritize services based on API access, user value, and development effort.

---

## 27. Glossary

- **Agent:** AI-driven workflow that can reason, choose registered tools, and execute bounded actions.
- **Tool:** A callable capability such as task creation, web search, or calendar lookup.
- **Orchestrator:** The component that coordinates plans, agents, tools, state, and approvals.
- **Checkpoint:** Persisted workflow state used to resume, inspect, or recover a run.
- **Human-in-the-Loop:** A required user review/approval step before a consequential action.
- **OAuth:** Authorization protocol used to grant limited access to an external service.
- **Embedding:** Vector representation used for semantic retrieval.
- **Idempotency:** A safety property that prevents repeating an operation from causing duplicate effects.
- **RAG:** Retrieval-Augmented Generation: grounding model responses in retrieved data or documents.
- **MVP:** Minimum Viable Product: the smallest useful version with a clear acceptance boundary.

---

## 28. Roman Urdu Project Guidance

- **Asal strategy:** Pehle assistant ka core brain, chat, database, task manager, memory aur reminders banao. Phir integrations ko ek-ek karke add karo. Har integration ko alag test karna hai.
- **Learning order:** Python fundamentals -> FastAPI -> SQL/PostgreSQL -> LLM API -> LangGraph -> tool calling -> memory/RAG -> OAuth/API integrations -> React/Next.js -> deployment/security.
- **Development rule:** Har phase mein working code, test, Git commit, aur documentation. Ek waqt mein ek feature; code ko run karke verify karne ke baad next step.
- **Mentoring style:** Implementation ke waqt commands clear bataunga ke PowerShell mein chalani hain ya code file mein likhni hain. Error aaye to pehle error diagnose karenge, phir targeted fix; zaroorat par complete replacement file dunga.
