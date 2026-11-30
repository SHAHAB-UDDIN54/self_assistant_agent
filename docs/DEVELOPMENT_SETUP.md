# Development Setup, Groq Chat & LangGraph Guide (Windows PowerShell)

This guide explains how to configure, run, and test the **Self Assistant Agent** backend, PostgreSQL database, Groq Free API integration, and LangGraph orchestration layer on Windows.

> **Important Security Warning:**
> This development API currently has **no authentication or authorization**. Keep it local (`127.0.0.1`) and **do not expose it publicly or deploy it to the internet**.
> Never commit `.env` or share/paste your real Groq API key in chat logs or screenshots.

---

## 1. LangGraph Orchestration Architecture (Task 07)

- **Why LangGraph is used:** Instead of calling the LLM directly from business services, **LangGraph** models the assistant turn as an explicit, typed state machine (`StateGraph`). This cleanly separates orchestration from HTTP routes (`backend/app/api/`), database persistence (`backend/app/database/`), and the LLM provider (`backend/app/services/llm_service.py`), preparing the codebase for future planning, tools, and approval nodes.
- **Basic Graph Structure (`backend/app/graph/graph.py`):**
  ```text
  START ──▶ llm ──▶ END
  ```
- **Role of Agent State (`backend/app/graph/state.py`):** `AgentState` is a minimal `TypedDict` containing:
  - `messages`: Ordered list of conversational turns (`{"role": "user" | "assistant", "content": "..."}`) loaded for the active conversation.
  - `assistant_response`: The validated reply text produced by the `llm` node.
- **Role of the LLM Node (`backend/app/graph/nodes.py`):** `create_llm_node()` reads `state["messages"]`, reuses the existing `GroqLLMService` with `DEFAULT_ASSISTANT_INSTRUCTIONS`, validates that the generated reply is non-empty, and writes `{"assistant_response": reply}` back into state.
- **How the Chat Endpoint Invokes the Graph (`backend/app/services/chat_service.py`):**
  1. `POST /api/v1/conversations/{conversation_id}/chat` calls `send_chat_message(...)`.
  2. `send_chat_message` validates the conversation (`404` if missing) and persists the incoming user message (`role="user"`).
  3. It loads up to `CHAT_CONTEXT_MESSAGE_LIMIT` recent `user`/`assistant` messages for that conversation in chronological order.
  4. It invokes `run_chat_graph(history, llm_service=llm_service)`, which executes `START -> llm -> END`.
  5. It persists the returned `assistant_response` as `role="assistant"` and returns both messages.
- **Failure Behavior:** If Groq fails, times out, hits a rate limit, or the key is missing, the user's message stays safely persisted in PostgreSQL, no fake assistant message is created, and the API returns `503` (unavailable/unconfigured/rate-limited) or `502` (upstream provider error/timeout) without exposing keys or raw provider errors.

Official Groq references:
- [Groq Documentation Overview](https://console.groq.com/docs/overview)
- [Groq Free-Tier Rate Limits](https://console.groq.com/docs/rate-limits)

---

## 2. Configure Groq API Key & Model in `.env`

1. Create a free Groq API key in the [Groq Console](https://console.groq.com/docs/overview) (no credit card required for the Free plan).
2. Open your local `.env` file (copied from `.env.example`) and set your local values:

```ini
# PostgreSQL settings
DB_HOST=localhost
DB_PORT=5432
DB_NAME=self_assistant_agent
DB_USER=postgres
DB_PASSWORD=your_local_postgres_password

# Groq Free API settings
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-20b
GROQ_BASE_URL=https://api.groq.com/openai/v1
LLM_TIMEOUT_SECONDS=30
CHAT_CONTEXT_MESSAGE_LIMIT=20
```

- **Changing Models:** Update `GROQ_MODEL` in `.env` to another currently supported Groq model and restart Uvicorn.
- **Free-Plan Rate-Limit Warning:** Groq's Free plan limits requests per minute/day (RPM/RPD) and tokens per minute/day (TPM/TPD). Rapid bursts can trigger HTTP `429` rate limits (returned safely as HTTP `503` with `max_retries=0` so there are no retry loops). Review limits at [https://console.groq.com/docs/rate-limits](https://console.groq.com/docs/rate-limits).

---

## 3. Install Dependencies & Start the Backend (PowerShell)

Run these **PowerShell commands** from `D:\self_assistant_agent`:

```powershell
# 1. Activate Python 3.11 virtual environment
.\.venv\Scripts\Activate.ps1

# 2. Install / verify dependencies (including langgraph)
python -m pip install -r requirements.txt

# 3. Verify database migrations are current
python -m alembic current

# 4. Start the FastAPI backend
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

Open Swagger UI in your browser: `http://127.0.0.1:8000/docs`

---

## 4. Using the Chat API (PowerShell)

1. **Bootstrap the assistant owner (first time only):**
   ```powershell
   python scripts/create_owner.py
   ```
   Copy the printed `<USER_ID>`.

2. **Create a conversation:**
   ```powershell
   $convBody = @{ title = "My First LangGraph Chat" } | ConvertTo-Json
   $conv = Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/v1/users/<USER_ID>/conversations" -ContentType "application/json" -Body $convBody
   $conv.id
   ```

3. **Send a message through the AI chat endpoint (`POST /api/v1/conversations/{conversation_id}/chat`):**
   ```powershell
   $chatBody = @{ content = "Hello, who are you?" } | ConvertTo-Json
   Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/v1/conversations/<CONVERSATION_ID>/chat" -ContentType "application/json" -Body $chatBody
   ```

4. **Retrieve saved conversation history:**
   ```powershell
   Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/conversations/<CONVERSATION_ID>/messages?limit=50&offset=0"
   ```

---

## 5. Run Automated Tests (No API Key Required)

All unit, LangGraph, integration, and security tests mock the LLM response so you can run the full test suite without a real API key or consuming Groq quota:

```powershell
# Run full test suite
python -m pytest -v

# List all collected tests
python -m pytest --collect-only -q
```

---

## 6. Optional Real Groq API Test

Once your `GROQ_API_KEY` is saved inside your local `.env` and Uvicorn is running:

1. Create a user (`python scripts/create_owner.py`) and a conversation.
2. Send one small verification prompt in **PowerShell**:
   ```powershell
   $body = @{ content = "Reply with exactly: Groq connection successful." } | ConvertTo-Json
   Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/v1/conversations/<CONVERSATION_ID>/chat" -ContentType "application/json" -Body $body
   ```
3. Confirm the assistant response text is `"Groq connection successful."` and verify both messages appear in `GET /api/v1/conversations/<CONVERSATION_ID>/messages`.
