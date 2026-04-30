# PixeSci

**Integration, Automation & Compliance Infrastructure for Scientific Software**

PixeSci is a local-first workflow orchestration platform that connects and automates fragmented scientific software tools. Scientists describe what they want in plain language; PixeSci drives the tools, moves the data, and logs every step — producing audit-ready execution records without any human intervention.

---

## Stack

| Layer | Technology |
|---|---|
| Desktop shell | Tauri 2 (Rust + React/TypeScript) |
| Backend API | FastAPI (Python 3.11+) |
| Database | SQLite via SQLAlchemy + Alembic |
| Local AI | Ollama + Qwen2.5-7B |
| RPA engine | pywinauto + OpenCV |
| Workflow format | YAML |

---

## Prerequisites

- Python 3.11+
- Node.js 20+
- Rust + Cargo (`rustup`)
- Tauri CLI (`cargo install tauri-cli`)
- Ollama with `qwen2.5:7b-instruct-q4_K_M` pulled

---

## Local Development Setup

### 1. Clone and enter the project
```bash
git clone <repo-url>
cd pixesci2
```

### 2. Set up environment variables
```bash
cp .env.example .env
# Edit .env with your values
```

### 3. Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
alembic upgrade head             # run migrations
uvicorn app.main:app --reload    # start dev server
```

### 4. Frontend
```bash
cd frontend
npm install
npm run tauri dev               # starts Tauri desktop app in dev mode
```

### 5. Verify
- Backend health: http://127.0.0.1:8000/health
- Ollama: `ollama list` should show `qwen2.5:7b-instruct-q4_K_M`

---

## Project Structure

```
pixesci2/
├── backend/              FastAPI backend
│   ├── app/
│   │   ├── api/v1/       REST route handlers
│   │   ├── core/         Orchestrator, runner, audit, recorder
│   │   ├── connectors/   Scientific tool adapters (tier1–4)
│   │   ├── ai/           Ollama client + workflow agent
│   │   ├── models/       SQLAlchemy ORM models
│   │   └── db/           Session, migrations
│   └── tests/
├── frontend/             Tauri 2 desktop app (React/TypeScript)
├── workflows/            Bundled YAML workflow templates
├── docs/                 Developer documentation
└── BUILDPLAN.md          Master build checklist
```

---

## Build Plan

See [BUILDPLAN.md](BUILDPLAN.md) for the full phased build checklist.

---

## Connector Tiers

| Tier | Method | Examples |
|---|---|---|
| 1 | Native API / SDK | Benchling REST, ImarisXT, OVITO Python API |
| 2 | CLI / Headless process | ImageJ/Fiji, CellProfiler, LAMMPS, MaxQuant |
| 3 | Tool-native scripting | ImageJ macros, Chromeleon e.WorkFlow, JMP JSL |
| 4 | UI automation (RPA) | Empower, SoftMax Pro, TissueFAXS, FACSDiva |
