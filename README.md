# Universal AI Assistant

A domain-agnostic AI assistant — ask it anything from Python decorators to
SWOT analysis to solving a quadratic equation. Built with a swappable LLM
provider architecture (Groq today, Bedrock/OpenAI/Anthropic/Gemini later —
one file change), a HuggingFace embedding layer ready for future RAG, a
clean-architecture FastAPI backend, and a vanilla JS chat frontend.

---

## Features

- Chat with typing animation, markdown + code-block rendering, copy button
- Dark mode, responsive/mobile-friendly UI, auto-scroll, keyboard shortcuts
  (Enter to send, Shift+Enter for newline, Ctrl+K to clear)
- Conversation history per session
- `/health`, `/version`, `/status`, `/metrics` endpoints for observability
- Rate limiting, CORS, input validation, structured logging
- Swappable LLM provider abstraction (Groq is the default provider)
- HuggingFace embedding service, ready to power future RAG/semantic search
- Docker + Docker Compose for local dev (optional — plain Python also works)
- Deploys to AWS on EC2 + Lambda + API Gateway + S3 + IAM + VPC (see `DEPLOY_AWS.md`)
- GitHub Actions CI check on every push — validates code health (see `.github/workflows/ci.yml`)

---

## Architecture

```
Frontend (HTML/CSS/JS)
        |
        v
   FastAPI (app/main.py)
        |
   +----+----------------------------+
   |                                 |
routers/chat.py                middleware/
   |                          (CORS, rate limit)
   v
services/llm/llm_service.py  <-- the ONE file to edit to change providers
   |
   v
services/llm/groq_provider.py  (implements services/llm/base.py interface)
   |
   v
Groq API (openai/gpt-oss-120b)


services/embedding_service.py  --> HuggingFace sentence-transformers
services/knowledge_service.py  --> RAG interface (stub today, see docstring)
models/conversation.py         --> in-memory chat history
```

**Why this is swappable:** `routers/chat.py` only ever calls `LLMService`,
never a specific provider's SDK. To add Bedrock/OpenAI/Anthropic/Gemini,
write a new class implementing `LLMProvider` (see `services/llm/base.py`)
and add one `elif` branch in `services/llm/llm_service.py`. Nothing else
in the app changes.

---

## Folder Structure

```
universal-ai-assistant/
├── app/
│   ├── main.py                    # FastAPI app, CORS, middleware, routes
│   ├── core/
│   │   ├── config.py               # pydantic-settings, reads .env
│   │   └── logging_config.py       # logging setup
│   ├── middleware/
│   │   └── rate_limiter.py         # sliding-window rate limiter
│   ├── routers/
│   │   └── chat.py                 # /chat /health /version /status /metrics
│   ├── schemas/
│   │   └── chat.py                 # Pydantic request/response models
│   ├── models/
│   │   └── conversation.py         # in-memory conversation store
│   ├── services/
│   │   ├── llm/
│   │   │   ├── base.py             # LLMProvider abstract interface
│   │   │   ├── groq_provider.py    # Groq implementation
│   │   │   └── llm_service.py      # provider factory / facade
│   │   ├── embedding_service.py    # HuggingFace embeddings
│   │   └── knowledge_service.py    # RAG interface (stub, documented)
│   └── utils/
│       └── prompt_templates.py     # system prompt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── lambda_functions/
│   └── interaction_logger/
│       └── lambda_logger.py        # small zip-based Lambda, logs chats to S3
├── requirements.txt
├── .env.example
├── Dockerfile                      # local/dev (Uvicorn) — optional, EC2 can run venv directly
├── docker-compose.yml
├── .github/workflows/ci.yml        # syntax/import check on every push (no auto-deploy)
├── DEPLOY_AWS.md                   # full AWS deployment guide (EC2 + Lambda + API Gateway)
├── TESTING.md                      # curl / Postman examples
└── LICENSE
```

---

## Local Setup (Windows + VS Code)

### 1. Clone and set up a virtual environment
```powershell
git clone <your-repo-url>
cd universal-ai-assistant
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment variables
```powershell
copy .env.example .env
```
Edit `.env` and set:
```
GROQ_API_KEY=your_real_groq_key
HUGGINGFACE_API_KEY=your_real_hf_token   # optional for now, needed for embeddings
```

### 3. Run locally
```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Open **http://localhost:8000** — the chat UI loads directly from the backend.

### 4. Run with Docker Compose instead
```powershell
docker compose up --build
```
Same result, containerized. Edit code in `app/` or `frontend/` and the
container picks it up via the mounted volumes (see `docker-compose.yml`).

---

## API Reference

| Method | Path | Description |
|---|---|---|
| POST | `/chat` | Send a message, get an AI response |
| GET | `/health` | Liveness check |
| GET | `/version` | App name/version/environment |
| GET | `/status` | LLM provider connection status |
| GET | `/metrics` | Request/error counts, uptime |

See `TESTING.md` for curl commands, example requests/responses, and a
Postman collection.

---

## Deploying to AWS

See **`DEPLOY_AWS.md`** for the complete guide: VPC/security group setup,
S3 bucket, IAM roles, EC2 launch and app deployment, plus the Lambda +
API Gateway logging endpoint, environment variables, testing, and cost notes.

---

## Known Limitations (documented, not hidden)

- **Conversation history is in-memory** — it resets whenever the EC2 process
  restarts (e.g. `systemctl restart`). Fine for a demo/single-session use.
  To persist across restarts, swap `models/conversation.py` for a DynamoDB or
  S3-backed store — the router code doesn't need to change.
- **RAG is not implemented yet** — `knowledge_service.py` defines the
  interface and always returns no results today. The embedding service is
  functional and ready to be wired in.
- **Rate limiting is per-process** — fine for a single EC2 instance; if you
  ever scale to multiple instances behind a load balancer, back this with
  Redis/DynamoDB instead for a globally enforced limit.
- **`interaction_logger` Lambda is optional** — the main app works fully
  without it; it only adds a persistent log of chats in S3.

---

## Extending to Other LLM Providers

1. Create `app/services/llm/<provider>_provider.py` implementing `LLMProvider`
   from `base.py` (just `generate()` and `model_name`)
2. Add one `elif` branch in `app/services/llm/llm_service.py`'s `_build_provider()`
3. Set `LLM_PROVIDER=<provider>` in `.env`

No changes needed in routers, schemas, or the frontend.
