# Contributing

## Development setup
```bash
python -m venv venv
source venv/bin/activate   # venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env       # then fill in your real API keys
uvicorn app.main:app --reload
```

## Project conventions
- Type hints on all function signatures
- Docstrings on all public classes/functions
- New LLM providers implement `app/services/llm/base.py`'s `LLMProvider`
  interface and register in `app/services/llm/llm_service.py` — no other
  files should need changes
- Keep secrets out of code — always read from `app/core/config.py` /
  environment variables, never hardcode
- Run `python -m py_compile app/**/*.py` (or your linter of choice) before
  committing

## Adding a new LLM provider
1. Create `app/services/llm/<name>_provider.py` implementing `LLMProvider`
2. Add a branch for it in `_build_provider()` in `llm_service.py`
3. Document required env vars in `.env.example`
4. Update the provider table in `README.md`

## Pull requests
- Keep PRs focused on one change
- Update `TESTING.md` if you add new endpoints or change existing behavior
