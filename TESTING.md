# Testing Guide

## curl examples

### Health check
```bash
curl http://localhost:8000/health
```
Response:
```json
{"status": "ok"}
```

### Version
```bash
curl http://localhost:8000/version
```
Response:
```json
{"app_name": "Universal AI Assistant", "version": "1.0.0", "environment": "development"}
```

### Chat — new conversation
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is a Python decorator?"}'
```
Response:
```json
{
  "response": "A decorator is a function that wraps another function to extend its behavior without modifying its code...",
  "conversation_id": "8bca69fb-0335-4ccc-ab7f-c464bf8832f6",
  "model": "openai/gpt-oss-120b",
  "timestamp": "2026-07-18T05:14:03.722827Z"
}
```

### Chat — continuing a conversation
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Can you show an example?", "conversation_id": "8bca69fb-0335-4ccc-ab7f-c464bf8832f6"}'
```

### Status
```bash
curl http://localhost:8000/status
```
Response:
```json
{"status": "connected", "llm_provider": "groq", "llm_model": "openai/gpt-oss-120b", "active_conversations": 1}
```

### Metrics
```bash
curl http://localhost:8000/metrics
```
Response:
```json
{"total_requests": 2, "total_errors": 0, "active_conversations": 1, "uptime_seconds": 12.4}
```

### Validation error example
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "   "}'
```
Response: `422 Unprocessable Entity` — message fails the "not blank" validator.

---

## Postman Collection

Import this JSON directly into Postman (File → Import → Raw text):

```json
{
  "info": {
    "name": "Universal AI Assistant",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "variable": [
    { "key": "base_url", "value": "http://localhost:8000" }
  ],
  "item": [
    {
      "name": "Health Check",
      "request": { "method": "GET", "url": "{{base_url}}/health" }
    },
    {
      "name": "Version",
      "request": { "method": "GET", "url": "{{base_url}}/version" }
    },
    {
      "name": "Status",
      "request": { "method": "GET", "url": "{{base_url}}/status" }
    },
    {
      "name": "Metrics",
      "request": { "method": "GET", "url": "{{base_url}}/metrics" }
    },
    {
      "name": "Chat - New Conversation",
      "request": {
        "method": "POST",
        "header": [{ "key": "Content-Type", "value": "application/json" }],
        "url": "{{base_url}}/chat",
        "body": {
          "mode": "raw",
          "raw": "{\"message\": \"What is AWS Lambda?\"}"
        }
      }
    }
  ]
}
```

---

## Automated test checklist (manual, no test framework included)

Run through these before every deploy:
- [ ] `/health` returns 200
- [ ] `/chat` with a valid message returns a non-empty response
- [ ] `/chat` with a blank message returns 422
- [ ] `/chat` twice with the same `conversation_id` maintains context
- [ ] `/status` shows `llm_provider: groq` and a real model name
- [ ] `/metrics` increments `total_requests` after each call
- [ ] Frontend loads at `/` and renders the chat UI
- [ ] Sending >30 requests in a minute triggers a 429 (rate limit)
