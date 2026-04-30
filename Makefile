.PHONY: backend frontend test lint fmt install

PYTHON := backend/.venv/Scripts/python
UVICORN := backend/.venv/Scripts/uvicorn

# ── Dev servers ────────────────────────────────────────────────
backend:
	cd backend && $(UVICORN) app.main:app --host 127.0.0.1 --port 8000 --reload

frontend:
	cd frontend && npm run tauri dev

# ── Tests ──────────────────────────────────────────────────────
test:
	cd backend && $(PYTHON) -m pytest tests/ -v

test-rpa:
	cd backend && $(PYTHON) -m pytest tests/ -v -m rpa

test-integration:
	cd backend && $(PYTHON) -m pytest tests/ -v -m integration

# ── Code quality ───────────────────────────────────────────────
lint:
	cd backend && $(PYTHON) -m ruff check app/ tests/
	cd frontend && npm run lint

fmt:
	cd backend && $(PYTHON) -m black app/ tests/
	cd backend && $(PYTHON) -m ruff check --fix app/ tests/
	cd frontend && npm run format 2>/dev/null || true

# ── Setup ──────────────────────────────────────────────────────
install:
	cd backend && python -m venv .venv && $(PYTHON) -m pip install -r requirements.txt
	cd frontend && npm install

health:
	curl -s http://127.0.0.1:8000/health | python -m json.tool
