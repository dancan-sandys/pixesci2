# PixeSci — Master Build Checklist
> **Status:** In Progress  
> **Started:** 2026-04-29  
> **Stack:** Tauri 2 (Rust + React/TypeScript) · FastAPI (Python 3.11+) · SQLite · Ollama + Qwen2.5 · pywinauto · OpenCV  
> **Rule:** Check off an item only when it is tested and working end-to-end. No partial checks.

---

## How to Use This File
- `- [ ]` = not started
- `- [~]` = in progress
- `- [x]` = complete and tested
- Add the completion date in parentheses when checking off: `- [x] Item name (2026-05-03)`
- Never delete items — cross them out and add a note if the approach changes

---

## Software License Reference
> Use this table to decide connector build order. Build and test FREE tools first — they need no license to validate. PAID/instrument-bundled tools can have their connector code written anytime but require access to the actual software to test.

| Tool | License | Cost | Notes |
|---|---|---|---|
| **ImageJ / Fiji** | FREE | Free | Open source, NIH. No restrictions. |
| **CellProfiler** | FREE | Free | Open source, Broad Institute. |
| **LAMMPS** | FREE | Free | Open source, Sandia National Labs. |
| **Quantum ESPRESSO** | FREE | Free | Open source, GPL. |
| **VESTA** | FREE | Free | Free for academic & commercial use. |
| **OVITO Basic** | FREE | Free | Python API included in Basic version. Pro (~€600/yr) not required. |
| **FastQC** | FREE | Free | Open source, Babraham Institute. |
| **Trimmomatic** | FREE | Free | Open source. |
| **BWA** | FREE | Free | Open source. |
| **GATK** | FREE | Free | BSD license, Broad Institute. |
| **Nextflow** | FREE | Free | Open source, Apache 2.0. |
| **MaxQuant** | FREE | Free | Free for academic AND commercial use, Max Planck Institute. |
| **SLURM** | FREE | Free | Open source HPC scheduler. |
| **eLABftw** | FREE | Free | Open source ELN — self-hosted. Priority free alternative to Benchling. |
| **SciNote** | FREE (tier) | Free tier | Open source ELN with free community edition. |
| **Generic REST** | FREE | Free | No license — just HTTP. |
| **Imaris** | LICENSED | Paid | Oxford Instruments. **User has license — build now.** |
| **VASP** | PAID | ~€3,000–8,000 | License required to run. Write connector, test only when access available. |
| **FlowJo** | PAID | ~$500–1,000/yr | BD Biosciences. Need license to test. |
| **GraphPad Prism** | PAID | ~$400–600/yr | Need license to test. |
| **JMP** | PAID | ~$1,500–3,000/yr | SAS. Need license to test. |
| **OriginPro** | PAID | ~$1,500/yr | Need license to test. |
| **Benchling** | FREEMIUM | Free academic / ~$12K+/yr commercial | Has free academic tier for testing. |
| **Chromeleon** | PAID (instrument-bundled) | Bundled with Thermo HPLC | Need instrument access to test. |
| **Empower 3** | PAID (instrument-bundled) | Bundled with Waters HPLC | Need instrument access to test. |
| **OpenLAB CDS** | PAID (instrument-bundled) | Bundled with Agilent instruments | Need instrument access to test. |
| **Xcalibur** | PAID (instrument-bundled) | Bundled with Thermo mass specs | Need instrument access to test. |
| **MassLynx** | PAID (instrument-bundled) | Bundled with Waters mass specs | Need instrument access to test. |
| **Proteome Discoverer** | PAID | ~$5,000–10,000+ | Thermo Fisher. Need license to test. |
| **SoftMax Pro** | PAID (instrument-bundled) | Bundled with Molecular Devices readers | Need instrument access to test. |
| **Gen5** | PAID (instrument-bundled) | Bundled with BioTek/Agilent readers | Need instrument access to test. |
| **BD FACSDiva** | PAID (instrument-bundled) | Bundled with BD cytometers | Need instrument access to test. |
| **Kaluza** | PAID (instrument-bundled) | Bundled with Beckman cytometers | Need instrument access to test. |
| **TissueFAXS** | PAID (instrument-bundled) | Bundled with TissueGnostics scanners | File-based export + RPA. Need instrument access to test. |
| **LabVantage** | PAID | Enterprise pricing | Need customer access to test. |
| **STARLIMS** | PAID | Enterprise pricing | Need customer access to test. |
| **LabWare** | PAID | Enterprise pricing | Need customer access to test. |

**Build priority rule:** Any connector marked FREE above can be fully built, validated, and tested immediately. PAID/instrument-bundled connectors should have their code written but will be validated only when access is available (customer site, demo unit, trial license).

---

## PHASE 0 — Project Scaffold & Environment

### 0.1 Repository & Tooling
- [x] Create `pixesci2/` folder structure as defined in architecture (2026-04-29)
- [x] Initialize `git` repository inside `pixesci2/` (2026-04-29)
- [x] Create `.gitignore` (Python, Node, Rust, secrets, `.env`, SQLite db file) (2026-04-29)
- [x] Create root `README.md` with project overview and local dev setup instructions (2026-04-29)
- [x] Create `.env.example` with all required environment variables documented (2026-04-29)

### 0.2 Backend Environment
- [x] Confirm Python 3.11+ is installed (2026-04-29)
- [x] Create `backend/pyproject.toml` with project metadata (2026-04-29)
- [x] Create `backend/requirements.txt` with pinned versions: (2026-04-29)
  - [x] `fastapi`
  - [x] `uvicorn[standard]`
  - [x] `sqlalchemy`
  - [x] `alembic`
  - [x] `watchdog`
  - [x] `pywinauto`
  - [x] `pyautogui`
  - [x] `opencv-python`
  - [x] `Pillow`
  - [x] `httpx`
  - [x] `pydantic`
  - [x] `python-dotenv`
  - [x] `pyyaml`
  - [x] `aiofiles`
  - [x] `loguru`
  - [x] `pytest`
  - [x] `pytest-asyncio`
- [x] Create Python virtual environment inside `backend/` (2026-04-29)
- [x] Install all dependencies, confirm no conflicts (2026-04-29) — fcsparser/numpy pin conflict resolved; weasyprint replaced with reportlab
- [x] Confirm `uvicorn` starts `backend/app/main.py` with no errors (2026-04-29)

### 0.3 Frontend Environment
- [x] Confirm Node.js 20+ and npm/pnpm installed (2026-04-29)
- [x] Confirm Rust toolchain installed (`rustup`, `cargo`) (2026-04-29)
- [x] Confirm Tauri CLI installed (via npm, not cargo — avoids NASM dependency) (2026-04-29)
- [x] Scaffold Tauri 2 app inside `frontend/` with React + TypeScript template (2026-04-29)
- [x] Install frontend dependencies: (2026-04-29)
  - [x] `zustand` (state management)
  - [x] `@tanstack/react-query` (server state / API calls)
  - [x] `react-router-dom`
  - [x] `tailwindcss@3` (v4 removed init CLI — locked to v3)
  - [x] `lucide-react` (icons)
  - [x] `axios` (HTTP to FastAPI)
- [x] Configure Tailwind CSS directives in `frontend/src/index.css` (2026-04-29)
- [x] Configure ESLint + Prettier for TypeScript (2026-04-29)
- [x] Replace boilerplate App.tsx with PixeSci shell (2026-04-29)
- [x] Configure `tauri.conf.json`: app name "PixeSci", 1280×800 window (2026-04-29)

### 0.4 Local AI Runtime
- [x] Confirm Ollama is installed and running locally (2026-04-29)
- [x] Qwen2.5-7B already installed as `qwen2.5:7b-instruct-q4_K_M` (2026-04-29)
- [x] Document Ollama endpoint and llama-cpp-python fallback in `.env.example` (2026-04-29)
- [ ] Verify Ollama responds to a test prompt via Python `httpx` call

### 0.5 Dev Tooling
- [x] Configure `ruff` for Python linting (2026-04-29)
- [x] Configure `black` for Python formatting (2026-04-29)
- [x] Configure ESLint + Prettier for TypeScript (2026-04-29)
- [x] Add root `Makefile` with commands: (2026-04-29)
  - [x] `make backend` — start FastAPI dev server
  - [x] `make frontend` — start Tauri dev mode
  - [x] `make test` — run all backend tests
  - [x] `make lint` — run all linters

---

## PHASE 1 — Core Backend Infrastructure

### 1.1 FastAPI Application Skeleton
- [ ] Create `backend/app/main.py` with FastAPI app instance
- [ ] Add CORS middleware (allow localhost only)
- [ ] Add startup/shutdown lifecycle hooks
- [ ] Add global exception handler (returns structured JSON errors)
- [ ] Add health check endpoint: `GET /health` → `{status: ok, version: x.x.x}`
- [ ] Add API versioning prefix `/api/v1`
- [ ] Confirm app starts and health check returns 200

### 1.2 Database Layer
- [ ] Create `backend/app/db/session.py` with SQLAlchemy async engine pointed at local SQLite
- [ ] Create `backend/app/db/base.py` with declarative base
- [ ] Initialize Alembic inside `backend/` for migrations
- [ ] Create migration: initial schema

#### 1.2.1 ORM Models
- [ ] `backend/app/models/workflow.py`
  - [ ] `Workflow` table: id, name, description, yaml_definition, version, created_at, updated_at, is_template
- [ ] `backend/app/models/execution.py`
  - [ ] `Execution` table: id, workflow_id, triggered_by, status (pending/running/success/failed), started_at, completed_at, operator
- [ ] `backend/app/models/step.py`
  - [ ] `StepExecution` table: id, execution_id, step_name, connector_name, tier, status, inputs_json, outputs_json, artifacts_json, metadata_json, started_at, completed_at, error
- [ ] `backend/app/models/audit.py`
  - [ ] `AuditEntry` table: id, execution_id, step_execution_id, event_type, timestamp, actor, details_json, prev_hash, entry_hash
- [ ] `backend/app/models/connector.py`
  - [ ] `ConnectorRegistration` table: id, tool_name, tier, connector_class, is_available, installed_version, last_checked
- [ ] Run `alembic upgrade head` — confirm all tables created cleanly

### 1.3 Workflow YAML Schema
- [ ] Define and document the workflow YAML specification in `docs/workflow_schema.md`
- [ ] Schema fields:
  - [ ] `name` (string)
  - [ ] `version` (semver string)
  - [ ] `description` (string)
  - [ ] `trigger` (manual | file_watch | schedule)
  - [ ] `trigger_config` (path, pattern, cron, etc.)
  - [ ] `steps` (ordered list)
    - [ ] `id` (unique within workflow)
    - [ ] `name` (human readable)
    - [ ] `connector` (tool name — maps to registry)
    - [ ] `config` (connector-specific params)
    - [ ] `inputs` (references to previous step outputs or trigger data)
    - [ ] `outputs` (declared output keys)
    - [ ] `on_failure` (stop | continue | retry)
    - [ ] `retry` (count, delay_seconds)
    - [ ] `oos_rules` (list of threshold checks)
- [ ] Create `backend/app/core/schema_validator.py` — validates YAML against schema, returns errors list
- [ ] Write 5 unit tests for schema validator (valid, missing required, bad trigger, bad step ref, circular dependency)
- [ ] Create bundled example workflow YAML files in `workflows/` folder

### 1.4 Orchestration Engine
- [ ] Create `backend/app/core/orchestrator.py`
  - [ ] `load_workflow(yaml_path_or_string)` — parses and validates YAML, returns internal Workflow object
  - [ ] `resolve_step_order(workflow)` — topological sort of step DAG
  - [ ] `build_execution_plan(workflow, inputs)` — returns ordered list of StepPlan objects
- [ ] Write unit tests:
  - [ ] Linear 3-step workflow resolves correctly
  - [ ] Workflow with invalid step reference raises error
  - [ ] Trigger config is correctly parsed per trigger type

### 1.5 Execution Runner
- [ ] Create `backend/app/core/runner.py`
  - [ ] `ExecutionRunner` class
  - [ ] `start_execution(workflow, operator, inputs)` — creates Execution DB record, starts async execution
  - [ ] `execute_step(step_plan, context)` — calls connector, captures result, writes StepExecution record
  - [ ] `handle_step_failure(step, error, policy)` — stop / continue / retry logic
  - [ ] `check_oos(step_result, oos_rules)` — flags out-of-spec values
  - [ ] `complete_execution(execution, status)` — finalizes DB record
- [ ] Execution is non-blocking (async, does not hold HTTP request)
- [ ] Execution status is queryable via execution ID
- [ ] Write integration tests:
  - [ ] 2-step mock pipeline runs successfully end-to-end
  - [ ] Step failure with `stop` policy halts pipeline and marks failed
  - [ ] Step failure with `retry` policy retries correct number of times
  - [ ] OOS rule triggers flag on result

### 1.6 File Watcher
- [ ] Create `backend/app/core/file_watcher.py`
  - [ ] Uses `watchdog` library
  - [ ] Configurable: watch path, file pattern (glob), debounce delay
  - [ ] On file detected: fires workflow trigger event with file path as input
  - [ ] Runs in background thread, survives across multiple detections
  - [ ] Supports multiple watchers simultaneously (one per workflow with file trigger)
- [ ] Watcher starts automatically on app startup for all workflows with `trigger: file_watch`
- [ ] Write tests:
  - [ ] Watcher fires on new file matching pattern
  - [ ] Watcher does not fire on non-matching file
  - [ ] Watcher survives multiple files dropped in quick succession (debounce)

### 1.7 Data Normalizer
- [ ] Create `backend/app/core/normalizer.py`
  - [ ] Define canonical internal data schema (dict with typed fields)
  - [ ] Parser: CSV (generic + tool-specific column maps)
  - [ ] Parser: TSV
  - [ ] Parser: FCS (flow cytometry standard format) — use `fcsparser` library
  - [ ] Parser: JSON
  - [ ] Parser: XML
  - [ ] Parser: HDF5 — use `h5py` library
  - [ ] Parser: plain text with regex extraction
  - [ ] Each parser returns canonical dict or raises `NormalizerError` with details
- [ ] Write unit tests for each parser with sample files

### 1.8 Audit Logger
- [ ] Create `backend/app/core/audit.py`
  - [ ] `AuditLogger` class
  - [ ] Every log entry is appended with: timestamp, actor, event_type, details, SHA-256 hash of (prev_hash + this_entry)
  - [ ] `log_execution_start(execution_id, operator, workflow_version)`
  - [ ] `log_step_start(execution_id, step_id, connector, inputs)`
  - [ ] `log_step_complete(execution_id, step_id, outputs, artifacts, metadata)`
  - [ ] `log_step_failed(execution_id, step_id, error)`
  - [ ] `log_oos_flag(execution_id, step_id, field, value, threshold)`
  - [ ] `log_execution_complete(execution_id, final_status)`
  - [ ] `verify_chain(execution_id)` — walks all entries and verifies hash chain is unbroken
- [ ] Write tests:
  - [ ] Hash chain is valid after 5 entries
  - [ ] Tampering with one entry is detected by verify_chain
  - [ ] All mandatory fields are present in every entry

### 1.9 REST API Routes
- [ ] `backend/app/api/v1/workflows.py`
  - [ ] `GET /workflows` — list all workflows
  - [ ] `GET /workflows/{id}` — get workflow detail + YAML
  - [ ] `POST /workflows` — create workflow from YAML body
  - [ ] `PUT /workflows/{id}` — update workflow (creates new version)
  - [ ] `DELETE /workflows/{id}` — soft delete
  - [ ] `GET /workflows/templates` — list bundled templates
- [ ] `backend/app/api/v1/executions.py`
  - [ ] `POST /executions` — trigger workflow execution
  - [ ] `GET /executions/{id}` — get execution status + step details
  - [ ] `GET /executions/{id}/audit` — get full audit log for execution
  - [ ] `GET /executions/{id}/report` — generate execution report (JSON for now, PDF later)
  - [ ] `GET /executions` — list executions (paginated, filterable by workflow/status/date)
- [ ] `backend/app/api/v1/connectors.py`
  - [ ] `GET /connectors` — list all registered connectors with availability status
  - [ ] `POST /connectors/scan` — re-scan installed software, update registry
  - [ ] `GET /connectors/{tool_name}` — connector detail, version, tier, capabilities
- [ ] `backend/app/api/v1/chat.py`
  - [ ] `POST /chat` — send message, get AI response (streaming)
  - [ ] `POST /chat/generate-workflow` — NL description → YAML workflow draft
  - [ ] `GET /chat/history` — retrieve conversation history
- [ ] All routes return consistent `{data, error, meta}` response envelope
- [ ] Write API tests for all routes (happy path + validation errors)

---

## PHASE 2 — Connector Layer

> **Connector Build Priority**
> Build connectors in this order based on what can be fully validated without needing a paid license:
>
> **Tier 1 — Build & test immediately (FREE):**
> OVITO · ImageJ/Fiji · CellProfiler · LAMMPS · Quantum ESPRESSO · VESTA · FastQC/Trimmomatic/BWA/GATK · MaxQuant · SLURM · eLABftw · SciNote · Generic REST
>
> **Tier 2 — Build now, test when access available (LICENSED/PAID):**
> Imaris (licensed) · Benchling (free academic tier) · FlowJo · GraphPad Prism · JMP · OriginPro · Chromeleon · VASP
>
> **Tier 3 — Build connector code, validate only at customer sites (INSTRUMENT-BUNDLED):**
> Empower · Xcalibur · MassLynx · BD FACSDiva · SoftMax Pro · Gen5 · Kaluza · OpenLAB CDS · Proteome Discoverer · TissueFAXS

### 2.1 Connector Base & Registry
- [ ] Create `backend/app/connectors/base.py`
  - [ ] `StepContext` dataclass (workflow_id, execution_id, step_id, inputs, config, working_dir, operator)
  - [ ] `StepResult` dataclass (success, outputs, artifacts, metadata, error)
  - [ ] `ValidationResult` dataclass (passed, failures list)
  - [ ] `BaseConnector` abstract class with:
    - [ ] `tier: int` class attribute
    - [ ] `tool_name: str` class attribute
    - [ ] `supported_versions: list[str]` class attribute
    - [ ] `is_available() -> bool` abstract method
    - [ ] `get_installed_version() -> str | None` abstract method
    - [ ] `execute(context: StepContext) -> StepResult` abstract method
    - [ ] `validate_output(result: StepResult) -> ValidationResult` abstract method
- [ ] Create `backend/app/connectors/registry.py`
  - [ ] `ConnectorRegistry` singleton
  - [ ] `scan()` — discovers all connector classes in all tier folders, calls `is_available()` on each, writes to DB
  - [ ] `get(tool_name)` — returns best available connector for a tool (highest tier available)
  - [ ] `list_available()` — returns all connectors where `is_available() == True`
  - [ ] Auto-scan runs on backend startup
- [ ] Write tests:
  - [ ] Registry discovers mock connector
  - [ ] Registry returns `None` for unknown tool
  - [ ] Registry prefers Tier 1 over Tier 4 when both available

### 2.2 Tier 4 — RPA Base Layer (Build First — Needed by Most Industry Tools)
- [ ] Create `backend/app/connectors/tier4_rpa/rpa_base.py`
  - [ ] `RPAConnector(BaseConnector)` base class for all RPA connectors
  - [ ] `find_window(title_pattern, timeout)` — find a top-level window by title regex
  - [ ] `ensure_app_open(exe_path, title_pattern, timeout)` — launch if not running, wait until ready
  - [ ] `click_element_by_accessibility(window, selector)` — pywinauto UIA path
  - [ ] `click_element_by_image(template_path, confidence, timeout)` — OpenCV template match + click
  - [ ] `type_text(element, text, clear_first)` — safe text input
  - [ ] `wait_for_element(selector_or_template, timeout)` — poll until element visible
  - [ ] `wait_for_file(path_pattern, timeout)` — wait until output file appears
  - [ ] `take_screenshot(label)` — save screenshot to execution artifacts dir
  - [ ] `close_app(title_pattern)` — gracefully close application
  - [ ] All interactions logged with before/after screenshots saved as execution artifacts
- [ ] Create `backend/app/connectors/tier4_rpa/ui_maps/` folder structure
- [ ] Define `ui_map.yaml` schema:
  - [ ] `tool_name`
  - [ ] `version`
  - [ ] `elements` (dict of element_name → strategy + selector)
  - [ ] Strategy types: `accessibility`, `image`, `coordinate` (last resort)
- [ ] Write unit tests for RPA base using a simple known Windows app (e.g., Notepad) as test target:
  - [ ] `ensure_app_open` opens Notepad
  - [ ] `click_element_by_accessibility` clicks File menu
  - [ ] `type_text` types into Notepad
  - [ ] `take_screenshot` saves file to artifacts

### 2.3 Tier 2 — CLI Connectors
> **Build order: FREE tools first.** All tools in this tier marked FREE can be fully built and tested immediately with no license cost.

#### ImageJ / Fiji [FREE — open source] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier2_cli/imagej.py`
  - [ ] `is_available()` — checks for Fiji installation (checks common install paths)
  - [ ] `get_installed_version()` — reads Fiji version from install
  - [ ] `execute()` — runs Fiji in headless mode with a macro file
  - [ ] Macro file is generated from step config (open image → apply operations → save result)
  - [ ] Captures stdout/stderr, parses for errors
  - [ ] Returns output file paths as artifacts
  - [ ] Validates output files exist and are non-empty
- [ ] Create sample Fiji macros for common operations in `workflows/macros/imagej/`:
  - [ ] `cell_count.ijm` — count cells in fluorescence image
  - [ ] `measure_area.ijm` — measure ROI areas
  - [ ] `batch_convert.ijm` — convert image format
- [ ] Write integration tests (requires Fiji installed in CI or skip with marker)

#### CellProfiler [FREE — open source] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier2_cli/cellprofiler.py`
  - [ ] `is_available()` — checks for CellProfiler CLI
  - [ ] `execute()` — runs CellProfiler headless with pipeline file + input images
  - [ ] Pipeline file path or inline pipeline definition from step config
  - [ ] Parses CellProfiler CSV output into canonical schema
  - [ ] Returns per-image and per-object measurement tables

#### LAMMPS [FREE — open source] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier2_cli/lammps.py`
  - [ ] `is_available()` — checks for LAMMPS binary
  - [ ] `execute()` — writes input script from step config, runs LAMMPS
  - [ ] Monitors log file for completion
  - [ ] Parses thermo output (energy, temperature, pressure) into canonical schema

#### Quantum ESPRESSO [FREE — open source] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier2_cli/quantum_espresso.py`
  - [ ] `is_available()` — checks for `pw.x` binary in PATH
  - [ ] `execute()` — writes input file from step config, runs pw.x (DFT) or ph.x (phonons)
  - [ ] Monitors output file for SCF convergence and job completion
  - [ ] Parses total energy, forces, stress tensor from output into canonical schema
  - [ ] Supports common calculation types: scf, relax, vc-relax, nscf, bands

#### VESTA [FREE — free for academic & commercial] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier2_cli/vesta.py`
  - [ ] `is_available()` — checks for VESTA installation
  - [ ] `execute()` — opens crystal structure file (CIF, POSCAR, etc.), exports rendered image or structure data
  - [ ] Supports VESTA batch/script mode for headless export
  - [ ] Returns exported image paths and structure summary as artifacts

#### FastQC / Genomics Pipeline Tools [FREE — open source] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier2_cli/fastqc.py`
  - [ ] Runs FastQC on FASTQ files
  - [ ] Parses HTML/zip report
  - [ ] Returns per-sample quality metrics
- [ ] Create `backend/app/connectors/tier2_cli/trimmomatic.py`
  - [ ] Runs Trimmomatic adapter trimming
  - [ ] Returns trimmed FASTQ paths and trimming stats
- [ ] Create `backend/app/connectors/tier2_cli/bwa.py`
  - [ ] Runs BWA-MEM alignment to reference genome
  - [ ] Returns BAM file path and alignment stats
- [ ] Create `backend/app/connectors/tier2_cli/gatk.py`
  - [ ] Runs GATK HaplotypeCaller variant calling
  - [ ] Returns VCF file path and variant count summary

#### SLURM [FREE — open source] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier2_cli/slurm.py`
  - [ ] `is_available()` — checks for `sbatch`, `sacct` in PATH
  - [ ] `submit(script)` — submits job, returns job_id
  - [ ] `poll_status(job_id)` — polls until complete, failed, or timeout
  - [ ] `get_output(job_id)` — retrieves stdout/stderr files
  - [ ] Used as wrapper by VASP/LAMMPS/QE connectors when HPC mode is configured

#### MaxQuant [FREE — free academic & commercial] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier2_cli/maxquant.py`
  - [ ] `is_available()` — checks for MaxQuant installation
  - [ ] `execute()` — writes MaxQuant `mqpar.xml` config from step config, runs MaxQuant CLI
  - [ ] Waits for completion (can take hours — timeout must be configurable per step)
  - [ ] Parses `proteinGroups.txt`, `peptides.txt` output into canonical schema

#### VASP [PAID — requires license ~€3,000–8,000] ⚠ WRITE CODE, TEST WHEN LICENSE AVAILABLE
- [ ] Create `backend/app/connectors/tier2_cli/vasp.py`
  - [ ] `is_available()` — checks for VASP binary in PATH
  - [ ] `execute()` — writes INCAR/POSCAR/KPOINTS/POTCAR from step config, runs VASP
  - [ ] Monitors OUTCAR for completion and convergence
  - [ ] Parses energy, forces, band structure from OUTCAR into canonical schema
  - [ ] NOTE: connector code is license-free; testing requires a VASP license

### 2.4 Tier 3 — Scripting Engine Connectors
> ImageJ Macro is FREE and should be built first. All others in this tier require paid software to test.

#### ImageJ Macro Runner [FREE — open source] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier3_scripting/imagej_macro.py`
  - [ ] Runs arbitrary ImageJ macros via headless Fiji
  - [ ] Supports parameterized macros (substitutes variables from step config)
  - [ ] Returns output paths declared in macro

#### FlowJo Workspace Scripting [PAID — ~$500–1,000/yr, BD Biosciences] ⚠ TEST WHEN LICENSE AVAILABLE
- [ ] Create `backend/app/connectors/tier3_scripting/flowjo.py`
  - [ ] `is_available()` — checks for FlowJo installation
  - [ ] `execute()` — opens FlowJo workspace, applies gating template, exports statistics via scripting
  - [ ] Parses FlowJo exported CSV (population counts, MFI, % gated) into canonical schema

#### Chromeleon e.WorkFlow [PAID — instrument-bundled, Thermo Fisher] ⚠ TEST WHEN INSTRUMENT ACCESS AVAILABLE
- [ ] Create `backend/app/connectors/tier3_scripting/chromeleon.py`
  - [ ] `is_available()` — checks for Chromeleon installation and e.WorkFlow scripting support
  - [ ] `execute()` — writes e.WorkFlow script from step config, executes via Chromeleon scripting engine
  - [ ] Captures result data and sequence run status
  - [ ] Parses chromatography results (retention time, peak area, purity) into canonical schema

#### JMP JSL Scripting [PAID — ~$1,500–3,000/yr, SAS] ⚠ TEST WHEN LICENSE AVAILABLE
- [ ] Create `backend/app/connectors/tier3_scripting/jmp_jsl.py`
  - [ ] `is_available()` — checks for JMP installation
  - [ ] `execute()` — runs JSL script via JMP batch mode
  - [ ] Returns statistical analysis outputs

#### OriginPro LabTalk [PAID — ~$1,500/yr] ⚠ TEST WHEN LICENSE AVAILABLE
- [ ] Create `backend/app/connectors/tier3_scripting/originpro.py`
  - [ ] `is_available()` — checks for OriginPro installation
  - [ ] `execute()` — runs LabTalk script or uses OriginPro COM interface
  - [ ] Exports graphs and statistical tables as artifacts

### 2.5 Tier 1 — Native API Connectors
> FREE/LICENSED tools first. PAID tools should have their connector code written but validated only when access is available.

#### OVITO Basic (Python API) [FREE — Basic version free] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier1_api/ovito.py`
  - [ ] `is_available()` — checks for `ovito` Python package (`pip install ovito`)
  - [ ] `execute()` — runs OVITO pipeline script from step config
  - [ ] Computes RDF, MSD, coordination numbers, Voronoi analysis
  - [ ] Exports structured results to HDF5/CSV

#### Generic REST / Webhook [FREE — no license needed] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier1_api/generic_rest.py`
  - [ ] Sends HTTP GET/POST/PUT to any configured endpoint
  - [ ] Supports custom headers, auth, body template
  - [ ] Used for any tool with REST API not yet explicitly supported

#### Generic LIMS REST [FREE — connector code, no license needed] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier1_api/lims_rest.py`
  - [ ] Configurable REST LIMS connector (LabVantage, STARLIMS, LabWare modern)
  - [ ] `execute()` — POST structured data to configured LIMS endpoint
  - [ ] Auth: API key, OAuth2, or Basic from step config
  - [ ] Returns created record ID and URL

#### eLABftw (Open Source ELN) [FREE — self-hosted, open source] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier1_api/elabftw.py`
  - [ ] `is_available()` — checks API key and host URL config
  - [ ] REST API v2: create experiment, update fields, attach file, add tag
  - [ ] `create_experiment(title, body, category)` — create new ELN entry
  - [ ] `upload_attachment(experiment_id, file_path)` — attach result file
  - [ ] `add_tag(experiment_id, tag)` — tag experiment (e.g. "oos", "complete")
  - [ ] Returns experiment ID and URL
  - [ ] **Priority: use this for all internal testing — spin up eLABftw in Docker locally**

#### SciNote (Open Source ELN) [FREE — community edition] ⬅ BUILD FIRST
- [ ] Create `backend/app/connectors/tier1_api/scinote.py`
  - [ ] `is_available()` — checks API key and SciNote instance URL
  - [ ] REST API: create experiment, log result, attach file
  - [ ] Returns experiment ID and URL

#### Imaris (ImarisXT SDK) [LICENSED — user has access] ⬅ BUILD NOW
- [ ] Create `backend/app/connectors/tier1_api/imaris.py`
  - [ ] `is_available()` — checks for ImarisXT Python SDK
  - [ ] `execute()` — connects to running Imaris instance via ImarisXT
  - [ ] Opens specified `.ims` file
  - [ ] Runs configured analysis (surface rendering, spot detection, filament tracing)
  - [ ] Exports statistics to CSV or HDF5
  - [ ] Returns file paths and summary stats as outputs

#### Benchling (ELN) [FREEMIUM — free academic tier usable for testing]
- [ ] Create `backend/app/connectors/tier1_api/benchling.py`
  - [ ] `is_available()` — checks API key config and connectivity
  - [ ] Authentication via API key from `.env`
  - [ ] `create_entry(notebook_id, title, fields)` — create ELN entry
  - [ ] `update_entry(entry_id, fields)` — update existing entry
  - [ ] `attach_file(entry_id, file_path)` — upload file as attachment
  - [ ] `create_result(schema_id, fields)` — log structured result
  - [ ] `search_entries(query)` — find existing entries
  - [ ] Rate limiting handled, retries on 429
  - [ ] Returns entry ID and URL as output

#### GraphPad Prism (COM) [PAID — ~$400–600/yr] ⚠ TEST WHEN LICENSE AVAILABLE
- [ ] Create `backend/app/connectors/tier1_api/graphpad_prism.py`
  - [ ] `is_available()` — checks for Prism COM server registration
  - [ ] `execute()` — opens Prism via COM, imports data, runs configured analysis
  - [ ] Exports graphs (PNG/PDF) and stats table as artifacts
  - [ ] Closes Prism cleanly after export

#### Xcalibur — Thermo Mass Spec (COM) [PAID — instrument-bundled] ⚠ TEST WHEN INSTRUMENT ACCESS AVAILABLE
- [ ] Create `backend/app/connectors/tier1_api/xcalibur.py`
  - [ ] `is_available()` — checks for Xcalibur COM interface
  - [ ] `execute()` — opens RAW file, exports peak list and chromatogram data
  - [ ] Parses exported data into canonical schema

### 2.6 Tier 4 — RPA Connectors (Industry-Critical Tools)
> All Tier 4 connectors target instrument-bundled or paid software. Build the connector code now; validate on real instrument access. The RPA base (section 2.2) must be complete before building any of these.

#### Generic LIMS RPA [FREE to build — test against any LIMS install] ⬅ BUILD FIRST (use for RPA base validation)
- [ ] Create `backend/app/connectors/tier4_rpa/lims_rpa.py`
  - [ ] Template-based RPA connector — UI map driven entirely by YAML, no hardcoded selectors
  - [ ] User configures UI map for their specific LIMS version
  - [ ] Use as the reference implementation and RPA base smoke-test

#### TissueFAXS (TissueGnostics — tissue scanning & analysis) [PAID — instrument-bundled] ⚠ TEST WHEN INSTRUMENT ACCESS AVAILABLE
- [ ] Create `backend/app/connectors/tier4_rpa/tissuefax.py`
  - [ ] `is_available()` — checks for TissueFAXS / TissueQuest / StrataQuest installation
  - [ ] Create `ui_maps/tissuefax_7.yaml` (TissueFAXS v7 UI map)
  - [ ] `execute()`:
    - [ ] Launch / attach to TissueFAXS
    - [ ] Open scan project or load existing scan
    - [ ] Configure analysis parameters from step config
    - [ ] Run tissue cytometry analysis
    - [ ] Export cell population statistics (CSV) and overlay images
    - [ ] Wait for export completion and verify output files exist
  - [ ] Parse TissueFAXS exported CSV (cell counts, marker intensities, tissue regions) into canonical schema
  - [ ] Screenshot at each major step saved as artifact
  - [ ] NOTE: File-based export also possible — connector should detect exported files via file watcher as fallback

#### Empower 3 (Waters Chromatography — major pharma QC) [PAID — instrument-bundled] ⚠ TEST WHEN INSTRUMENT ACCESS AVAILABLE
- [ ] Create `backend/app/connectors/tier4_rpa/empower.py`
  - [ ] `is_available()` — checks for Empower installation
  - [ ] Create `ui_maps/empower_3.6.yaml` and `ui_maps/empower_3.7.yaml`
  - [ ] `execute()`:
    - [ ] Launch/attach Empower
    - [ ] Log in with configured credentials
    - [ ] Navigate to project
    - [ ] Open sample set
    - [ ] Run specified processing method
    - [ ] Export results to CSV (configured path)
    - [ ] Wait for export completion
    - [ ] Log out / close
  - [ ] Parse Empower CSV export (RT, area, height, purity, pass/fail) into canonical schema
  - [ ] Screenshot at each major step saved as artifact

#### SoftMax Pro (Molecular Devices — plate reader) [PAID — instrument-bundled] ⚠ TEST WHEN INSTRUMENT ACCESS AVAILABLE
- [ ] Create `backend/app/connectors/tier4_rpa/softmax_pro.py`
  - [ ] Create `ui_maps/softmax_pro_7.yaml`
  - [ ] `execute()`:
    - [ ] Launch SoftMax Pro
    - [ ] Open plate template
    - [ ] Read plate data
    - [ ] Export to CSV
  - [ ] Parse exported plate data (OD, RLU, fluorescence by well) into canonical schema

#### Gen5 (BioTek/Agilent — plate reader) [PAID — instrument-bundled] ⚠ TEST WHEN INSTRUMENT ACCESS AVAILABLE
- [ ] Create `backend/app/connectors/tier4_rpa/gen5.py`
  - [ ] Create `ui_maps/gen5_3.yaml`
  - [ ] `execute()`: open experiment → read → export

#### BD FACSDiva (flow cytometry instrument software) [PAID — instrument-bundled] ⚠ TEST WHEN INSTRUMENT ACCESS AVAILABLE
- [ ] Create `backend/app/connectors/tier4_rpa/bd_facsdiva.py`
  - [ ] Create `ui_maps/bd_facsdiva_8.yaml` and `ui_maps/bd_facsdiva_9.yaml`
  - [ ] `execute()`:
    - [ ] Attach to running FACSDiva
    - [ ] Navigate to experiment
    - [ ] Set gating template
    - [ ] Export statistics

#### MassLynx (Waters Mass Spec) [PAID — instrument-bundled] ⚠ TEST WHEN INSTRUMENT ACCESS AVAILABLE
- [ ] Create `backend/app/connectors/tier4_rpa/masslynx.py`
  - [ ] Create `ui_maps/masslynx_4.2.yaml`
  - [ ] `execute()`: open raw file → process → export to CSV

#### Kaluza (Beckman Coulter flow cytometry) [PAID — instrument-bundled] ⚠ TEST WHEN INSTRUMENT ACCESS AVAILABLE
- [ ] Create `backend/app/connectors/tier4_rpa/kaluza.py`
  - [ ] Create `ui_maps/kaluza_2.yaml`
  - [ ] `execute()`: open FCS → apply template → export stats

#### OpenLAB CDS (Agilent chromatography) [PAID — instrument-bundled] ⚠ TEST WHEN INSTRUMENT ACCESS AVAILABLE
- [ ] Create `backend/app/connectors/tier4_rpa/openlab_cds.py`
  - [ ] `execute()`: navigate sequence → process → export

#### Proteome Discoverer (Thermo proteomics) [PAID — ~$5,000–10,000+] ⚠ TEST WHEN LICENSE AVAILABLE
- [ ] Create `backend/app/connectors/tier4_rpa/proteome_discoverer.py`
  - [ ] `execute()`: open study → run workflow → export peptide/protein tables

---

## PHASE 3 — AI Agent & Natural Language Interface

### 3.1 Ollama Integration
- [ ] Create `backend/app/ai/ollama_client.py`
  - [ ] Async HTTP client for Ollama API
  - [ ] `chat(messages, model, stream)` — streaming and non-streaming
  - [ ] `list_models()` — returns available local models
  - [ ] Health check on startup, graceful degradation if Ollama not running
  - [ ] Configurable model name via `.env`

### 3.2 Workflow Agent
- [ ] Create `backend/app/ai/agent.py`
  - [ ] `WorkflowAgent` class
  - [ ] System prompt includes:
    - [ ] Connector registry (tool names, tiers, capabilities, config schema)
    - [ ] Workflow YAML schema
    - [ ] Available workflow templates
    - [ ] Instruction: always return structured YAML, always ask for confirmation before execution
  - [ ] `parse_user_intent(message)` → identifies if user wants to: create workflow, run workflow, query history, get help, or general chat
  - [ ] `generate_workflow(description)` → returns YAML workflow draft + explanation
  - [ ] `suggest_connectors(tools_mentioned)` → returns matching connectors from registry
  - [ ] `explain_workflow(workflow_yaml)` → plain English explanation of what a workflow does
  - [ ] `diagnose_failure(execution_id)` → reads audit log, explains what went wrong and why

### 3.3 System Prompt Engineering
- [ ] Create `backend/app/ai/prompts.py`
  - [ ] `build_system_prompt(registry, templates)` — dynamically builds system prompt from current connector registry
  - [ ] Prompt sections:
    - [ ] Role definition (PixeSci scientific workflow assistant)
    - [ ] Available connectors and their config schemas
    - [ ] YAML workflow format with examples
    - [ ] Rules: always confirm before execution, flag ambiguous tool names, ask about data paths
    - [ ] Example conversation pairs (few-shot examples in prompt)
  - [ ] Prompt is regenerated whenever connector registry is updated

### 3.4 Workflow Recording Engine
- [ ] Create `backend/app/core/recorder.py`
  - [ ] `WorkflowRecorder` class
  - [ ] `start_recording(session_name)` — begins monitoring
  - [ ] Monitors active window focus changes (win32api / Xlib)
  - [ ] Monitors file system events (watchdog) — file created, modified, moved
  - [ ] Stores event log: `{timestamp, event_type, app_name, file_path}`
  - [ ] `stop_recording()` — stops monitoring, returns raw event log
  - [ ] `analyze_recording(event_log)` → sends to AI agent → returns YAML workflow draft
  - [ ] Recorded workflows presented to user for review before saving
- [ ] API endpoint: `POST /recorder/start`
- [ ] API endpoint: `POST /recorder/stop`
- [ ] Frontend: "Learn Workflow" button triggers start, shows recording indicator, stop button generates draft

### 3.5 Chat History
- [ ] Create `backend/app/models/chat.py`
  - [ ] `ChatMessage` table: id, session_id, role (user/assistant), content, timestamp, workflow_id (nullable)
- [ ] Persist conversation history per session
- [ ] Include relevant history in Ollama context window (last N messages)

---

## PHASE 4 — Frontend (Tauri + React)

### 4.1 Tauri Shell Configuration
- [ ] Configure `tauri.conf.json`:
  - [ ] App name: PixeSci
  - [ ] Window title: PixeSci — Scientific Workflow Automation
  - [ ] Default window size: 1280x800, min: 900x600
  - [ ] No system decorations (custom titlebar)
  - [ ] Single instance enforcement (no duplicate windows)
  - [ ] System tray icon with "PixeSci is running" on minimize
- [ ] Configure allowed API endpoints (localhost only)
- [ ] App icon (all sizes: 32x32, 64x64, 128x128, 256x256)
- [ ] Confirm Tauri build produces a single `.exe` installer

### 4.2 Global State & API Layer
- [ ] Create `frontend/src/stores/workflowStore.ts` (Zustand)
  - [ ] Workflow list, selected workflow, loading/error states
- [ ] Create `frontend/src/stores/executionStore.ts` (Zustand)
  - [ ] Active executions, step statuses, polling logic
- [ ] Create `frontend/src/api/client.ts`
  - [ ] Axios instance pointed at `http://localhost:8000/api/v1`
  - [ ] Interceptors: add request ID header, log errors
- [ ] Create typed API functions for all backend endpoints

### 4.3 Home Screen ("Good Afternoon" page)
- [ ] Matches mockup from pitch deck slide 6
- [ ] Greeting: "Good Afternoon, [name]" — name from settings
- [ ] Subtitle: "What would you like to automate today?"
- [ ] Four quick action buttons:
  - [ ] "Learn workflow" → starts recorder
  - [ ] "Run automation" → opens workflow picker
  - [ ] "View workflows" → navigates to workflows page
  - [ ] "Get help" → opens chat in help mode
- [ ] Suggested prompts section (4 example prompts)
- [ ] Chat input bar at bottom (always present)
- [ ] Navigation sidebar (icons only, left edge):
  - [ ] PixeSci logo / home
  - [ ] Chat icon
  - [ ] Workflows icon
  - [ ] Settings icon (bottom)
  - [ ] Help icon (bottom)
  - [ ] Logout icon (bottom)
- [ ] "Full Chat Mode" button top right

### 4.4 Chat Interface
- [ ] Chat message thread — user messages right, assistant left
- [ ] Streaming response (characters appear as they generate)
- [ ] Workflow proposal card: when agent generates YAML, show structured card with:
  - [ ] Workflow name, step count, tools involved
  - [ ] "View YAML" expandable section
  - [ ] "Confirm & Save" button
  - [ ] "Edit" button (opens workflow builder with pre-filled data)
  - [ ] "Cancel" button
- [ ] File attachment button (attach sample data for context)
- [ ] Send on Enter, newline on Shift+Enter
- [ ] Copy button on each assistant message

### 4.5 Workflow Builder
- [ ] Visual pipeline view — left-to-right step cards connected by arrows
- [ ] Each step card shows:
  - [ ] Tool name + tier badge (API / CLI / Script / RPA)
  - [ ] Step name (editable)
  - [ ] Status indicator (not run / running / success / failed)
  - [ ] Click to expand config
- [ ] Add step button — opens connector picker (searchable list of available connectors)
- [ ] Step config panel — renders fields based on connector config schema
- [ ] Trigger selector (manual / file watch / schedule)
- [ ] Save, Run, Duplicate, Delete workflow actions
- [ ] YAML view toggle — switch between visual and raw YAML editor

### 4.6 Pipeline Monitor
- [ ] Live execution view — auto-refreshes via polling or WebSocket
- [ ] Step timeline: each step shows start time, duration, status
- [ ] Expandable step detail: inputs, outputs, artifacts (file links), metadata
- [ ] OOS flags highlighted in orange
- [ ] Failure detail: error message + stack trace (expandable)
- [ ] "View Audit Log" button → opens audit log viewer for this execution
- [ ] "Generate Report" button → triggers report endpoint, downloads PDF

### 4.7 Audit Log Viewer
- [ ] Table of all executions: workflow name, triggered by, date, status, duration
- [ ] Click row → drill into execution steps
- [ ] Step-level view: all events in chronological order with timestamps
- [ ] Hash chain integrity indicator (green = valid, red = tampered)
- [ ] Filter by: date range, workflow, status, operator
- [ ] Export to CSV

### 4.8 Connector Status Page
- [ ] Grid of all connectors (available + unavailable)
- [ ] Each card: tool logo placeholder, name, tier badge, version, availability status
- [ ] "Scan for installed software" button → calls `/connectors/scan`
- [ ] Unavailable connectors shown greyed out with install instructions link

### 4.9 Settings Page
- [ ] User name (used in greeting)
- [ ] Ollama model selection (dropdown of available local models)
- [ ] Default working directory for workflow artifacts
- [ ] File watcher root paths
- [ ] Connector credentials (per-tool: API keys, usernames — stored in local encrypted keystore)
- [ ] Audit log retention policy

---

## PHASE 5 — Workflow Template Library

### 5.1 Regulated Life Sciences Templates
- [ ] `workflows/life_sciences/flowcytometry_lims.yaml`
  - [ ] FlowJo gating export → GraphPad Prism figures → Benchling ELN logging
  - [ ] OOS rules: gate % below minimum threshold
- [ ] `workflows/life_sciences/chromeleon_batch_record.yaml`
  - [ ] Chromeleon sequence run → export CSV → LIMS batch record population → OOS flag
  - [ ] OOS rules: purity < 98%, RT drift > 0.1 min
- [ ] `workflows/life_sciences/cellprofiler_benchling.yaml`
  - [ ] CellProfiler headless → cell count/morphology stats → Benchling result logging
  - [ ] OOS rules: cell count below minimum, viability below threshold
- [ ] `workflows/life_sciences/massspec_proteomics.yaml`
  - [ ] Xcalibur RAW → MaxQuant → R statistical analysis → LIMS registration
- [ ] `workflows/life_sciences/imagej_quantification.yaml`
  - [ ] ImageJ/Fiji macro → fluorescence quantification → CSV → Benchling logging
- [ ] `workflows/life_sciences/platereader_assay.yaml`
  - [ ] SoftMax Pro plate read → Gen5 analysis → normalization → curve fitting → LIMS

### 5.2 Physical Sciences / National Lab Templates
- [ ] `workflows/physical_sciences/vasp_analysis_reporting.yaml`
  - [ ] VASP DFT run (via SLURM) → OUTCAR parsing → VESTA visualization → OriginPro plotting → HDF5 logging
- [ ] `workflows/physical_sciences/lammps_ovito_postprocess.yaml`
  - [ ] LAMMPS MD run → OVITO trajectory analysis (RDF, MSD) → Python post-processing → HDF5 output
- [ ] `workflows/physical_sciences/genomics_pipeline.yaml`
  - [ ] FastQC → Trimmomatic → BWA → GATK → annotation → Benchling ELN registration

### 5.3 Template Parameterization
- [ ] All templates use `{{variable}}` syntax for user-specific values (file paths, thresholds, credentials)
- [ ] Template metadata: author, version, validated_on_software_versions, compliance_tags
- [ ] Template instantiation: user fills in parameters → generates concrete workflow YAML

---

## PHASE 6 — Compliance & Reporting

### 6.1 Execution Report Generator
- [ ] Create `backend/app/core/report_generator.py`
  - [ ] Accepts `execution_id`
  - [ ] Queries all StepExecution records, AuditEntry records
  - [ ] Builds structured report data dict
  - [ ] Generates HTML report using Jinja2 template
  - [ ] Converts HTML to PDF using `weasyprint` or `reportlab`
  - [ ] Report sections:
    - [ ] Cover page: workflow name, execution ID, operator, date/time, status
    - [ ] Workflow definition: version, steps summary
    - [ ] Execution summary: total time, steps passed/failed, OOS flags
    - [ ] Per-step detail: connector, inputs, outputs, artifacts, duration
    - [ ] OOS flags table: field, value, threshold, action taken
    - [ ] Audit trail: full chronological event list with hashes
    - [ ] Artifact manifest: list of all files produced with checksums
    - [ ] Hash chain verification result
  - [ ] Report is saved as artifact of the execution
- [ ] API endpoint: `GET /executions/{id}/report` returns PDF

### 6.2 OOS / Alert System
- [ ] OOS rules evaluated after every step that produces numeric outputs
- [ ] Configurable rules: `field`, `operator` (lt/gt/eq/ne/between), `threshold`
- [ ] OOS events:
  - [ ] Logged to audit trail
  - [ ] Execution marked with `has_oos_flags: true`
  - [ ] Desktop notification via Tauri
  - [ ] Optional: write OOS record to LIMS automatically (if LIMS connector configured)

### 6.3 Workflow Versioning
- [ ] Every workflow save creates a new version (semver auto-increment)
- [ ] Previous versions retained, not overwritten
- [ ] Execution always records which workflow version ran
- [ ] `GET /workflows/{id}/versions` — list all versions
- [ ] `GET /workflows/{id}/versions/{version}` — retrieve specific version YAML
- [ ] Diff view between two versions (frontend)

---

## PHASE 7 — Packaging & Deployment

### 7.1 Backend Packaging
- [ ] PyInstaller spec file for FastAPI backend
  - [ ] Bundles Python runtime, all dependencies, Alembic migrations
  - [ ] Produces single-folder distributable
  - [ ] Includes Ollama binary and Qwen2.5 model files (air-gap requirement)
  - [ ] Auto-runs database migrations on first launch
- [ ] Backend starts as background process when Tauri app launches
- [ ] Backend stops when Tauri app closes
- [ ] Port conflict detection (configurable port, fallback if 8000 is taken)

### 7.2 Tauri Build
- [ ] Configure Tauri updater (optional — disabled for air-gapped deployments)
- [ ] Windows NSIS installer configuration
- [ ] Code signing configuration (placeholder — for distribution)
- [ ] Installer places app in `%PROGRAMFILES%/PixeSci/`
- [ ] Creates Start Menu shortcut and optional Desktop shortcut
- [ ] Uninstaller removes all app files (does not remove user data / db)
- [ ] Build pipeline produces single `.exe` installer

### 7.3 Air-Gap Deployment Package
- [ ] All Ollama models bundled in installer (no download required post-install)
- [ ] All Python dependencies bundled (no pip install required)
- [ ] Dependency on internet: zero after installation
- [ ] Installation guide document for IT administrators
- [ ] Network requirement document: localhost only, no outbound connections required

### 7.4 Data Directory
- [ ] User data stored in `%APPDATA%/PixeSci/`:
  - [ ] `pixesci.db` — SQLite database
  - [ ] `workflows/` — user workflow YAMLs
  - [ ] `artifacts/` — execution artifacts (screenshots, reports, exported files)
  - [ ] `logs/` — application logs
- [ ] Data directory never inside Program Files (survives updates)

---

## PHASE 8 — Testing & Quality Assurance

### 8.1 Unit Tests
- [ ] Coverage target: 80%+ on core modules (orchestrator, runner, audit, normalizer, schema_validator)
- [ ] All connector `is_available()` methods tested with mocked tool detection
- [ ] All connector `validate_output()` methods tested with good and bad results
- [ ] YAML schema validator: minimum 10 test cases
- [ ] Audit hash chain: integrity and tamper detection
- [ ] Data normalizer: each parser has at least 3 test files (valid, malformed, empty)

### 8.2 Integration Tests
- [ ] End-to-end: 3-step mock pipeline (mock connectors) runs from API trigger to completion
- [ ] End-to-end: file watcher triggers pipeline on file drop
- [ ] End-to-end: OOS rule fires, execution marked, audit entry written
- [ ] End-to-end: failed step with retry policy retries and then fails
- [ ] End-to-end: execution report generated for completed execution
- [ ] AI agent: NL description → YAML → valid workflow (using real Ollama)

### 8.3 RPA Connector Tests
- [ ] RPA base: Notepad automation test (open, type, close) — runs in CI
- [ ] Each RPA connector: smoke test against installed version (skip with `@pytest.mark.rpa` if tool not installed)
- [ ] Screenshot artifacts captured for every RPA test run

### 8.4 Manual QA Checklist (before each release)
- [ ] App installs cleanly on fresh Windows 10 machine
- [ ] App installs cleanly on fresh Windows 11 machine
- [ ] Ollama starts and chat responds within 30 seconds on M8 RAM machine
- [ ] Create workflow via chat → runs successfully → audit log correct
- [ ] Learn Workflow recording → generates valid YAML
- [ ] Execution report PDF renders correctly
- [ ] Hash chain verification passes on clean execution
- [ ] Hash chain verification fails when DB record is manually altered (tamper detection)
- [ ] Uninstall removes app files, leaves user data intact

---

## PHASE 9 — First Customer Demo Readiness

### 9.1 Demo Mode
- [ ] "Demo Mode" toggle in settings
- [ ] Pre-loaded synthetic workflow with realistic scientific data
- [ ] Demo execution runs without any real tools installed
- [ ] All steps complete with synthetic outputs and realistic timing
- [ ] Compliance report generated from demo execution
- [ ] Used in first sales meeting — no customer software required

### 9.2 Onboarding Flow
- [ ] First-launch wizard:
  - [ ] Step 1: Enter name
  - [ ] Step 2: PixeSci scans for installed software → shows detected tools
  - [ ] Step 3: Configure working directory
  - [ ] Step 4: Optional — configure Benchling/LIMS API keys
  - [ ] Step 5: Choose or create first workflow (template picker or chat)
- [ ] "Get started" prompt in empty states throughout UI

### 9.3 Documentation (Internal)
- [ ] `docs/connector_development_guide.md` — how to build a new connector (Tier 1–4 examples)
- [ ] `docs/workflow_schema.md` — complete YAML spec with examples
- [ ] `docs/rpa_ui_map_guide.md` — how to create and calibrate a UI map for a new tool version
- [ ] `docs/deployment_guide.md` — IT administrator on-prem installation guide

---

## Current Progress Tracker

| Phase | Status | Target Date | Completed Date |
|---|---|---|---|
| Phase 0 — Scaffold & Environment | Not Started | | |
| Phase 1 — Core Backend Infrastructure | Not Started | | |
| Phase 2 — Connector Layer | Not Started | | |
| Phase 3 — AI Agent & NL Interface | Not Started | | |
| Phase 4 — Frontend | Not Started | | |
| Phase 5 — Workflow Template Library | Not Started | | |
| Phase 6 — Compliance & Reporting | Not Started | | |
| Phase 7 — Packaging & Deployment | Not Started | | |
| Phase 8 — Testing & QA | Not Started | | |
| Phase 9 — Demo Readiness | Not Started | | |

---

## Decisions Log
> Record key architectural decisions here as they are made during build.

| Date | Decision | Rationale |
|---|---|---|
| 2026-04-29 | Qwen2.5-7B as primary LLM via Ollama | Local-first, air-gap compatible, sufficient capability for workflow generation |
| 2026-04-29 | SQLite for initial persistence | Zero-config, embedded, no server required, upgradeable to Postgres later if multi-user needed |
| 2026-04-29 | pywinauto as primary RPA driver, OpenCV as fallback | Accessibility API is stable across tool versions; image matching as last resort only |
| 2026-04-29 | YAML as workflow definition format | Human-readable, versionable in git, easily templated |
| 2026-04-29 | Tauri 2 for desktop shell | Native performance, small binary, Rust security guarantees, works offline |
| 2026-04-29 | Build free connectors first (ImageJ, CellProfiler, LAMMPS, OVITO, QE, VESTA, MaxQuant, FastQC, eLABftw) | No license cost, can be fully validated immediately; paid/instrument-bundled connectors written but tested only when access is available |
| 2026-04-29 | Added TissueFAXS (TissueGnostics) to Tier 4 RPA | Referenced in early traction testimonial ("tissue fax used to take 5 hours"); file-based export + RPA automation |
| 2026-04-29 | eLABftw prioritized over Benchling for internal ELN testing | eLABftw is fully open source and self-hosted — spin up in Docker with zero cost; use for all internal workflow validation before connecting to customer Benchling |
| 2026-04-29 | LLM backend: Ollama for dev, llama-cpp-python for production/air-gap | Both use same GGUF model (Qwen2.5-7B). `Settings.use_embedded_llm` switches at runtime. llama-cpp-python commented out in requirements until cmake is available; Ollama covers all dev needs today. Production installer will bundle pre-built wheel. |

---

## Known Blockers & Open Questions
> Track issues that need resolution before a phase can complete.

- [ ] Confirm ImarisXT SDK license terms allow our integration approach
- [ ] Confirm Empower 3 RPA approach is acceptable under Waters license (UI automation of licensed software)
- [ ] Determine minimum spec hardware for Qwen2.5-7B inference (RAM requirement)
- [ ] Decide: ship Ollama + model in installer (large, ~5GB) or require separate Ollama install
- [ ] Confirm which LIMS systems first 2–3 enterprise clients are using (drives connector priority)
