# AI Chat Assistant — Technical Assessment Solution

## What I Built

A chat-based AI assistant that lets users manage ideas (elements) stored in a PostgreSQL database using natural language. Instead of filling in forms, users just type what they want:

- *"Search for ideas about solar energy"*
- *"Create a new idea called Green Energy Initiative"*
- *"Update Project Alpha to Project Zeus"*

---

## Architecture

The solution is built around two AI agents:

```
User message
     ↓
handle_user_input()  ← entry point in main.py
     ↓
Orchestrator Agent (orchestrator.py)
  → sends message to LLM
  → LLM decides: search / create / update
     ↓
Elements Agent (elements_agent.py)
  → runs the right SQL query
  → checks user permissions
  → returns result
     ↓
Response streamed back to chat UI
```

### Files I created

| File                    | Purpose                                                               |
| ----------------------- | --------------------------------------------------------------------- |
| `src/main.py`           | Entry point — connects the chat UI to the orchestrator                |
| `src/orchestrator.py`   | Orchestrator Agent — uses an LLM to decide what action to take        |
| `src/elements_agent.py` | Elements Agent — handles search, create, update against the database  |
| `src/db.py`             | Database helper — runs SQL queries safely using parameterized queries |

---

## How to Run

### Prerequisites
- Docker and Docker Compose installed
- An OpenRouter API key (free, no credit card required)

### Getting an API Key

This project uses [OpenRouter](https://openrouter.ai) to access LLM models for free.

1. Go to https://openrouter.ai and create a free account
2. Go to **Keys** and click **Create Key**
3. Copy the key — you'll need it in the next step

### Setup

1. Clone the repo and create a `.env` file:

```
CHAT_MODE=solution
OPENROUTER_API_KEY=your-key-here
DB_HOST=postgres
DB_PORT=5432
DB_NAME=technical_assessment
DB_USER=postgres
DB_PASSWORD=postgres
```

2. Start everything:

```bash
docker compose up --build dashboard
```

3. Open the chat at http://localhost:8501

That's it — no manual database setup needed. The SQL scripts automatically create the tables, load sample data, and set up permissions for the default user.

---

## How to Use

Try these example messages in the chat:

**Search:**
- "Find ideas about project"
- "Search for elements related to supply"

**Create:**
- "Create a new idea called Solar Energy Innovation"
- "Add an element called My New Project"

**Update:**
- "Update Project Alpha to Project Zeus"
- "Rename Solar Energy to Green Energy 2.0"

---

## Design Decisions

**Why OpenRouter?** It provides access to free LLM models without requiring a credit card. The code is fully compatible with any OpenAI-compatible API — switching to a different provider only requires changing the `base_url` and `model` in `orchestrator.py`.

**Why hardcode `user:alice`?** The app has no authentication system. Alice is granted permissions automatically via `sql/09_user_space_permissions.sql` so everything works out of the box for the reviewer.

**Why DISTINCT in search?** A user can have multiple permission rows for the same space (e.g. both `verb:read` and `verb:write`). Without DISTINCT, each element would appear once per matching permission row.

**SQL injection prevention:** All database queries use parameterized queries (`%s` placeholders with a separate params list) — never string formatting.

---

## Running Type Checks

```bash
docker compose up --build mypy
```
