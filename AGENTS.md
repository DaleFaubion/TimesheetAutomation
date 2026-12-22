# AGENTS.md — AFCR Timesheet Automation

Project instructions for AI coding agents working in `AFCR_TimesheetAutomation`.
For data flow, API routes, auth precedence, and gotchas, read [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## 1. Session Continuity & Keeping Docs Up to Date

### At Session Start (Zero-Memory Catch-Up)
1. Read [`.agents/HANDOFF.md`](.agents/HANDOFF.md) first if present to see current state, recent decisions, known gotchas, and next steps.
2. Run `git status` (never assume prior chat memory or unverified state).
3. If your task touches OCR, Google Sheets, routes, UI wiring, or config/auth, read [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) before editing.

### Keep Project Docs Current (Required Maintenance)
Update the relevant docs **in the same task** whenever your changes affect them—never leave stale instructions or chat-only lessons behind:
- **[`.agents/HANDOFF.md`](.agents/HANDOFF.md)**: Update before finishing any non-trivial task (replace stale items rather than appending endlessly). Include modified files, exact verification commands/results, and remaining work or gotchas.
- **[`AGENTS.md`](AGENTS.md)**: Update whenever startup flow, core file roles, secrets boundaries, schema invariants, or agent workflows change. Keep it concise—push deep technical detail to `docs/ARCHITECTURE.md` and runbooks to `.agents/skills/`.
- **[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)**: Update whenever you add/rename Flask routes, alter OCR dispatch or storage/sync behavior, change auth/config precedence, or solve a non-obvious Windows/runtime gotcha.
- **[`README.md`](README.md)**: Update when user-facing setup, launch commands, or visible features change.
- **Capture corrections & drift immediately**: If the user corrects an approach, if a new recurring trap is discovered, or if you spot docs that disagree with the code, fix the relevant doc right away so future conversations start aligned. Verify cited file paths and symbols against current code before trusting old notes.

---

## 2. Project Overview & Runtime Flow

**AFCR Timesheet Automation** is a Windows-first Flask web app (opened in a standalone Edge/Chrome `--app` shell) for **Affordable Food Cart Rentals (AFCR)**. It scans paper timesheets and build/reconditioning forms (images or PDFs), extracts structured rows via OCR (Gemini Vision cloud OCR or local RapidOCR/ONNX), and writes verified entries to local CSV/Excel files and Google Sheets.

### Startup Chain
1. [`run.bat`](run.bat) -> [`RunWindows.bat`](RunWindows.bat): Locates or installs Python 3.12 (`py -3`, `python`, common paths, or downloads `python-3.12.8-amd64.exe`), then spawns [`launcher.py`](launcher.py) silently via `pythonw.exe` / `pyw -3` so the Command Prompt closes immediately.
2. [`launcher.py`](launcher.py):
   - Initializes rotating file logging via [`app_logger.py`](app_logger.py) (`Desktop/AFCR_Scans/logs/afcr_app.log`, 1 MB x 3 backups = ~4 MB max).
   - Runs `updater.auto_update_on_startup(verbose=True)` from [`updater.py`](updater.py) (pulls `origin/main` while backing up/restoring user settings).
   - Runs `verify_dependencies()` -> `ensure_vc_redist()` + hash-stamped `pip` check.
   - Ensures minimized desktop shortcut via [`create_shortcut.py`](create_shortcut.py).
   - Starts [`app.py`](app.py) silently (`CREATE_NO_WINDOW`, `AFCR_MANAGED_BY_LAUNCHER=1`), opens Edge/Chrome `--app` with an isolated `--user-data-dir`, and shuts down `app.py` when the browser window's Red X is clicked.
3. [`app.py`](app.py): Flask server serving the Manager Dashboard ([`templates/index.html`](templates/index.html) + [`static/js/ui_helpers.js`](static/js/ui_helpers.js) + [`static/js/dashboard.js`](static/js/dashboard.js)) and `/api/*` endpoints (including `/api/logs` and lifecycle endpoints).

### Core File Map
| File | Responsibility |
| :--- | :--- |
| [`app.py`](app.py) | Flask routes, upload/scan endpoints, Google Sheets/AI settings APIs, logs/lifecycle endpoints, exports. |
| [`app_logger.py`](app_logger.py) | Rotating log setup (`Desktop/AFCR_Scans/logs/afcr_app.log`, ~4 MB cap), stdio tee, unhandled exception capture, log reader. |
| [`ocr_engine.py`](ocr_engine.py) | `process_document_ocr()` dispatcher: cloud Gemini Vision (`process_gemini_vision_ocr`) and local RapidOCR/OpenCV (`_process_document_ocr_local`), plus time/name/code matching. |
| [`storage.py`](storage.py) | CSV audit log (`afcr_timesheet_log.csv`), Excel workbook (`FC TIMES_ FC121-130.xlsx`), and Google Sheets (`gspread`) sync/CRUD. |
| [`config.py`](config.py) | Paths (`Desktop/AFCR_Scans`), default cart tabs/worker roster, `get_settings()` / `save_settings()`, `codes.json` helpers. |
| [`updater.py`](updater.py) | `APP_VERSION`, GitHub `origin/main` update checks/pulls, `backup_user_settings()` / `restore_user_settings()`. |
| [`utils.py`](utils.py) | Local IP lookup, QR code generation, PDF-to-PNG rendering (`pypdfium2`), shared time math. |
| [`launcher.py`](launcher.py) | Auto-update trigger, VC++ runtime check/install (`detect_vc_redist` / `ensure_vc_redist`), `pip` verify, standalone window launch. |
| [`codes.json`](codes.json) | Cart tabs, worker roster, standard columns, and `mt_codes` / `ot_codes` / `rt_codes` lookup tables. |
| [`templates/index.html`](templates/index.html) | Manager Hub HTML shell (tabs, scan/verification modal, Google Sheets & AI settings modals). Note: `/m` and `/mobile` redirect to `/manager` (`mobile.html` / `mobile.js` are legacy). |
| [`static/js/ui_helpers.js`](static/js/ui_helpers.js) | Shared frontend helpers (`AFCRUtils`: `escapeHtml`, `calculateDuration`, `showToast`, `Escape` modal closing). |
| [`static/js/dashboard.js`](static/js/dashboard.js) | Manager Hub frontend logic (search before reading). |
| [`static/css/style.css`](static/css/style.css) | Manager Hub styles. |
| [`tests/`](tests/) | Safe, mocked `unittest` suite (`py -3 -m unittest discover -s tests -v`). |
| [`tools/`](tools/) | Build/check utilities (`check_ids.py`, `find_null_listeners.py`, `build_standalone.py`, `run.ps1`, `create_desktop_shortcut.bat`). |

---

## 3. Non-Negotiable Rules & Invariants

### Secrets & Config Separation
- **NEVER** commit, stage, or print private credentials or API keys:
  - Ignored secret files in [`.gitignore`](.gitignore): `settings.local.json`, `google_credentials.json`, `oauth_client_secrets.json`, `oauth_token.json`, `.env`.
  - [`settings.json`](settings.json) is tracked in git and **must stay sanitized** (`"gemini_api_key": ""`). Private keys and user overrides belong in `settings.local.json` (handled by `config.save_settings()` and `updater.py`).
- **Gemini model allowlist & owner default**: `config.get_settings()` validates `gemini_model` against `SUPPORTED_GEMINI_MODELS` in [`config.py`](config.py) and pins `gemini_model` to the repository's [`settings.json`](settings.json) (`DEFAULT_GEMINI_MODEL`), ignoring local `settings.local.json` overrides so accidental UI changes don't persist across users. If adding or changing supported models in UI/OCR, update that allowlist and [`settings.json`](settings.json) too.

### Data, Sheet Schema & Live-Data Safety
- Standard 9-column sheet format (`storage.STANDARD_HEADERS` and `codes.json`):
  `Name`, `Task`, `Category`, `Build / Reconditioning`, `Code`, `Date`, `Time In`, `Out`, `Task Total`.
- Tab normalization (`storage.normalize_cart_tab()`): maps numbers like `"127"` -> `"FC127"`, shop/yard/office -> `"Shop"`.
- Runtime output directory on Windows is `Desktop/AFCR_Scans` (resolved via Registry in `config.get_desktop_dir()` for OneDrive Desktop support).
- **Protect live user data**: **NEVER** run [`test_pipeline.py`](test_pipeline.py) directly against live `Desktop/AFCR_Scans` or live Google Sheets—it calls `storage.save_submission()` with dummy rows (`Israel`, `FC127`, `Shop`) that append to the real CSV and Google Sheet. Use mocked/temp-dir tests unless the user explicitly asks to test live sync.

### Windows & Startup Compatibility
- Target environment is **Windows** (cmd `.bat` + Windows PowerShell 5.1 + Python 3.10–3.13).
- Keep the VC++ Runtime check centralized in `launcher.py` (`detect_vc_redist` / `ensure_vc_redist`). Do **not** reintroduce `if not exist "%SystemRoot%\System32\vcruntime140_1.dll"` checks in `.bat` files (WOW64 redirection hides 64-bit `System32` DLLs and causes repeated reinstalls).
- Remember [`updater.py`](updater.py) pulls `origin/main` on startup; preserve `backup_user_settings()` / `restore_user_settings()` and entrypoints called by `RunWindows.bat` / `create_shortcut.py`. Changes are only live on other machines after committing and pushing to `main` (only commit/push when the user asks).

---

## 4. Working Style & Verification

- **Stay aligned before big changes**: If requirements are ambiguous or a change affects OCR heuristics, Google Sheets sync, or UI structure, state a brief plan or clarify first. Preserve unrelated comments/docstrings.
- **Read economically**: `ocr_engine.py`, `storage.py`, `app.py`, `templates/index.html`, and `static/js/dashboard.js` are large (800–2,800+ lines). Search for symbol/ID locations first and read targeted line ranges.
- **Scratch experiments**: Put one-off scripts or debug outputs in `scratch/` (already gitignored), not at the repo root.
- **Verify after edits**:
  - Safe automated test suite: `py -3 -m unittest discover -s tests -v` (runs mocked/temp-dir checks without touching `AFCR_Scans` or Google Sheets).
  - Python edits: `py -3 -m py_compile <modified.py>`.
  - HTML/JS edits (`templates/index.html` or `static/js/*.js`): run `py -3 tools/check_ids.py` and `py -3 tools/find_null_listeners.py` (baseline is `0` missing / `0` unsafe listeners).
  - Launcher/updater/storage/OCR edits: run isolated/mocked checks without mutating live `AFCR_Scans` or Google Sheets.
  - Only report checks as passing if you ran them after your final edit and observed every assertion pass.
