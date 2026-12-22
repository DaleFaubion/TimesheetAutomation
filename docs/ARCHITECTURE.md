# Architecture & Gotchas — AFCR Timesheet Automation

On-demand technical reference for agents working in `AFCR_TimesheetAutomation`.
Keep this file concise and aligned with the code whenever routes, OCR routing, storage, or auth flows change.

---

## 1. Where to Edit (Quick Task Map)

| Task | Primary Files |
| :--- | :--- |
| Startup, VC++ check, Python/pip setup, Red-X lifecycle | [`RunWindows.bat`](../RunWindows.bat), [`launcher.py`](../launcher.py) |
| Rotating file logging & diagnostics | [`app_logger.py`](../app_logger.py) |
| Auto-updater & settings backup | [`updater.py`](../updater.py) |
| OCR prompts, Gemini Vision, RapidOCR parsing, code matching | [`ocr_engine.py`](../ocr_engine.py), [`codes.json`](../codes.json) |
| CSV log, Excel export/workbook, Google Sheets sync/CRUD | [`storage.py`](../storage.py) |
| Paths, cart tabs, worker roster, settings allowlist | [`config.py`](../config.py), [`codes.json`](../codes.json) |
| Flask endpoints & upload/PDF handling | [`app.py`](../app.py), [`utils.py`](../utils.py) |
| Manager Hub UI, modals, tables, client state | [`templates/index.html`](../templates/index.html), [`static/js/ui_helpers.js`](../static/js/ui_helpers.js), [`static/js/dashboard.js`](../static/js/dashboard.js), [`static/css/style.css`](../static/css/style.css) |
| Safe mocked unit tests | [`tests/test_core.py`](../tests/test_core.py) |

---

## 2. End-to-End Data Flow

1. **Upload / Scan (`POST /api/scan` in [`app.py`](../app.py))**:
   - Accepts images (`png`, `jpg`, `jpeg`, `webp`, `bmp`, `tiff`) or multi-page `pdf` files.
   - PDFs are rendered to PNG pages at 200 DPI (`scale=2.0`) via `utils.convert_pdf_to_images()` (`pypdfium2`).
   - Multi-page PDFs process page 1 first to seed `scan_context` (`worker_name`, `cart_id`, `date`), then process remaining pages concurrently (`ThreadPoolExecutor(max_workers=2)` to avoid cloud burst limits).
   - Non-fatal page flagging (`_safe_ocr_page()` + `ocr_engine.flag_suspicious_rows()`): per-page OCR exceptions, empty cloud-fallback pages, overlapping shifts on the same date, or inverted/zero durations do **not** abort the scan—instead they emit/mark a flagged `needs_review` row tied to `page` and populate `flagged_pages` so the verification modal jumps straight to that scanned page side-by-side.
   - Progress is tracked in `_current_scan_progress` and polled via `GET /api/scan/progress`.
2. **OCR Extraction (`process_document_ocr()` in [`ocr_engine.py`](../ocr_engine.py))**:
   - Reads `ocr_engine_type` and `gemini_api_key` from `config.get_settings()` (falling back to `GEMINI_API_KEY` env var).
   - **Primary (`cloud`)**: Calls `process_gemini_vision_ocr()` (resizes image up to `2048px` lossless PNG, defaults to `gemini-4-hydrogen` with `3`-attempt transient retry and fallback chain `gemini-3-flash-preview` -> flash-lite models, combines OpenCV `detect_checkboxes()` count and `flag_suspicious_rows()`, injects worker roster & cart tabs from `codes.json`, converts 24-hour box times to 12-hour `AM/PM`). Surfaces explicit `cloud_warning` and `Fallback` engine badge whenever a fallback model is used.
   - **Fallback (`local`)**: On missing key, `ocr_engine_type != "cloud"`, or cloud error, falls back to `_process_document_ocr_local()` (OpenCV preprocessing + `RapidOCR` + `codes.json` fuzzy matching).
   - Supports two physical form types: **Daily Timesheets** (`Task / Job | Time In | Time Out | Cart #`) and **MT / RT Packets** (Line 1 / Line 2 per code).
3. **Human Verification ([`templates/index.html`](../templates/index.html) + [`static/js/dashboard.js`](../static/js/dashboard.js))**:
   - Manager reviews extracted rows in the widened `.verify-table` verification modal (clickable `Pg` pills, flagged-page jump chips, code autocomplete, duration recalculation, exact model/fallback badge) before submitting.
4. **Persistence (`storage.save_submission()` in [`storage.py`](../storage.py))**:
   - Validates/normalizes row times and maps codes against `codes.json` (`mt_codes`, `ot_codes`, `rt_codes`).
   - Appends rows to the local CSV audit log (`Desktop/AFCR_Scans/afcr_timesheet_log.csv`).
   - Batch-appends rows to Google Sheets (`sync_submission_to_google_sheets()`) as the primary remote store (avoids background `openpyxl` writes on every submit to prevent Windows Excel file-locking issues; clicking **Export Excel** / `GET /api/export/excel` calls `storage.export_live_excel_workbook()` to generate an up-to-date workbook with a fallback file in `EXPORTS_DIR` if the main `.xlsx` is locked open).

---

## 3. Config, Secrets & Auth Precedence

### App Settings (`config.get_settings()` / `config.save_settings()`)
1. Reads tracked defaults from [`settings.json`](../settings.json).
2. Overlays gitignored [`settings.local.json`](../settings.local.json) for user-specific values (API key, Sheet URL/title, Cloud/Offline toggle).
3. Pins `gemini_model` to the repository default from [`settings.json`](../settings.json) validated against `SUPPORTED_GEMINI_MODELS` in `config.py` (`["gemini-4-hydrogen", "gemini-3-flash-preview", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-flash-lite-latest"]`, default `gemini-4-hydrogen`), ignoring accidental/stale `gemini_model` values in `settings.local.json`.
4. `save_settings()` saves user overrides (`gemini_api_key`, Sheet URL, engine toggle) only to `settings.local.json`, leaving tracked `settings.json` clean and sanitized (`"gemini_api_key": ""`).
5. `updater.backup_user_settings()` / `restore_user_settings()` back up user-local keys to `%TEMP%\afcr_settings_backup.json`, strip stale `gemini_model` overrides, and unmark `--assume-unchanged` on `settings.json` so repo model updates pull cleanly from `origin/main`.

### Google Sheets Auth (`storage._get_gspread_client()`)
1. **OAuth Token (priority 1)**: `oauth_token.json` (auto-refreshes expired token; configured via `oauth_client_secrets.json` + `/api/google-sheets/oauth-start`).
2. **Service Account JSON (fallback)**: `google_credentials.json` (uploaded via `/api/google-sheets/upload-credentials`).
3. Spreadsheet lookup (`_open_google_spreadsheet()`): tries `google_sheet_id_or_url` (URL -> key) -> `google_sheet_title` -> matching accessible spreadsheet.

---

## 4. Flask API Surface ([`app.py`](../app.py))

| Group | Endpoints |
| :--- | :--- |
| **UI** | `GET /`, `GET /m`, `GET /mobile` (redirect to `/manager`), `GET /manager` |
| **Scan & OCR** | `POST /api/scan`, `GET /api/scan/progress`, `POST /api/test-scan`, `POST /api/test-scan-mt` |
| **Submissions & Carts** | `POST /api/submit`, `GET /api/carts/summary`, `GET /api/cart/<cart_id>`, `POST /api/cart/<cart_id>/row`, `PUT/POST /api/cart/<cart_id>/row/<row_idx>`, `DELETE/POST /api/cart/<cart_id>/row/<row_idx>`, `POST/DELETE /api/cart/<cart_id>/clear`, `POST /api/cart/<cart_id>/init-mt`, `POST /api/admin/clear-entries` |
| **History & Exports** | `GET /api/history`, `DELETE/POST /api/submission/<submission_id>`, `GET /api/image/<filename>`, `GET /api/export/excel`, `GET /api/export/csv`, `POST /api/open-folder` |
| **Google Sheets & AI** | `GET /api/google-sheets/status`, `POST /api/google-sheets/sync-all`, `GET/POST /api/google-sheets/settings`, `POST /api/google-sheets/upload-credentials`, `POST /api/google-sheets/upload-client-secrets`, `POST /api/google-sheets/oauth-start`, `GET /api/google-sheets/oauth-status`, `POST /api/google-sheets/oauth-disconnect`, `GET/POST /api/ai/settings`, `POST /api/ai/test-key` |
| **Reference Data, Logs & Updates** | `GET /api/codes`, `GET/POST/DELETE /api/workers`, `GET/POST/DELETE /api/carts/tabs`, `GET /api/app/version`, `GET /api/app/check-update`, `POST /api/app/update`, `POST /api/app/heartbeat`, `POST /api/app/window-closed`, `POST /api/app/shutdown`, `GET /api/logs`, `POST /api/logs/clear`, `POST /api/feedback` |

---

## 5. Known Gotchas & Design Decisions

- **VC++ Runtime Check (`launcher.py` only)**: `onnxruntime` imports `VCRUNTIME140.dll`, `VCRUNTIME140_1.dll`, `MSVCP140.dll`, and `MSVCP140_1.dll`. Checking `%SystemRoot%\System32\vcruntime140_1.dll` from a 32-bit process triggers WOW64 redirection to `SysWOW64` (where 64-bit `vcruntime140_1.dll` never exists) and causes repeated installs on every launch. Keep detection centralized in `launcher.detect_vc_redist()` / `ensure_vc_redist()`.
- **Google Sheets Caching & Batching (`storage.py`)**: `storage._get_spreadsheet_cached()` caches the `gspread` client/spreadsheet handle (60s TTL, auto-invalidated on auth/settings mtime changes) and `get_all_cart_summaries()` fetches all tabs in 1 `sh.values_batch_get()` request (20s TTL), warming `get_cart_data()`. Every Google Sheets mutation and settings/OAuth endpoint calls `storage.invalidate_sheets_cache()`.
- **Launcher Fast-Path (`launcher.py`)**: `is_server_running()` opens the dashboard if port `5000` is already active instead of failing on duplicate bind, and `_dependencies_need_install()` uses a `%TEMP%` hash stamp + `importlib.util.find_spec` check to skip redundant `pip install` runs.
- **Windowless Launch & Red-X Shutdown (`RunWindows.bat` + `launcher.py` + `app.py`)**: `RunWindows.bat` spawns `launcher.py` via `pythonw.exe` / `pyw -3` so no Command Prompt remains open, and `launcher.py` pre-seeds `First Run` + `Default/Preferences` (`_ensure_clean_browser_profile`) and launches Edge/Chrome `--app` with `--user-data-dir` (`%LOCALAPPDATA%\AFCR_Timesheet\BrowserProfile`) + `--disable-features=msEdgeFirstRunExperience,msEdgeSignInOnStartup,msEdgeSync` so closing the Red X exits the child browser process and triggers `/api/app/shutdown` without prompting to import browser data (with a 4s reload-safe `/api/app/window-closed` beacon fallback in `ui_helpers.js`).
- **Rotating App Logs (`app_logger.py`)**: All `print()`, Flask errors, and unhandled exceptions go to `Desktop/AFCR_Scans/logs/afcr_app.log` (`1 MB` x `3` backups = ~4 MB max) and can be viewed/filtered/copied inside the UI via the **App Logs** button (`GET /api/logs`).
- **UI ID / Listener Coupling**: `static/js/dashboard.js` and `static/js/ui_helpers.js` bind elements by `document.getElementById(...)`. Always run `py -3 tools/check_ids.py` and `py -3 tools/find_null_listeners.py` after editing `templates/index.html` or `static/js/*.js` (both currently pass with `0` missing / `0` unsafe listeners).
- **Time Math**: `ocr_engine.parse_time_minutes()` and `ocr_engine.calculate_time_duration()` delegate to [`utils.py`](../utils.py), and frontend `AFCRUtils.calculateDuration()` lives in [`static/js/ui_helpers.js`](../static/js/ui_helpers.js).
- **`tools/` Path Fixes**: [`tools/build_standalone.py`](../tools/build_standalone.py) resolves `BASE_DIR` to repo root (`parent.parent`) and [`tools/create_desktop_shortcut.bat`](../tools/create_desktop_shortcut.bat) runs `cd /d "%~dp0.."` before invoking `create_shortcut.py`.
- **OneDrive Desktop Redirection**: `config.get_desktop_dir()` queries `HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders` (`Desktop`) before falling back to `~/OneDrive/Desktop` or `~/Desktop`. Never hardcode `C:\Users\<name>\Desktop`.
- **Auto-Update on Launch**: `launcher.main()` calls `updater.auto_update_on_startup(verbose=True)` before `verify_dependencies()`. When testing `launcher.py` locally with uncommitted changes, be aware `apply_update()` runs `git pull --autostash origin main` if `origin/main` is ahead.
- **No-Cache Headers**: `app.py` sets `Cache-Control: no-store` on all responses so edits to `templates/index.html` and static assets reflect immediately on reload.
