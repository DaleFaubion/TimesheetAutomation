---
name: verify-app
description: >-
  Use this skill after editing Python, batch, or HTML/JS files in
  AFCR_TimesheetAutomation to run safe syntax, startup, UI, and pipeline checks
  without altering live user spreadsheets or Desktop/AFCR_Scans data.
---

# AFCR App Verification Runbook

Run only the checks relevant to the files you edited, and report exact commands and outcomes.

## Steps

1. **Safe Automated Unit Suite** (runs mocked/isolated checks with zero live data changes):
   ```powershell
   py -3 -m unittest discover -s tests -v
   ```
2. **Python Syntax Check** (for any edited `.py` files):
   ```powershell
   py -3 -m py_compile app.py config.py launcher.py ocr_engine.py storage.py updater.py utils.py
   ```
3. **UI DOM & Listener Safety Check** (after editing `templates/index.html` or `static/js/*.js`):
   ```powershell
   py -3 tools/check_ids.py
   py -3 tools/find_null_listeners.py
   ```
   Confirm both report `0` missing IDs and `0` unsafe `addEventListener` bindings.
3. **Launcher VC++ Detection Check** (after edits to `launcher.py` or `RunWindows.bat`):
   ```powershell
   py -3 -c "import launcher; print(launcher.detect_vc_redist()); launcher.ensure_vc_redist()"
   ```
   Verify it reports `Using existing Microsoft Visual C++ Runtime` on systems where VC++ is installed instead of invoking `curl.exe` or `vc_redist`.
4. **Secrets Safety Check** (before committing or finishing config changes):
   Confirm `settings.json` has `"gemini_api_key": ""` and no credential files (`settings.local.json`, `google_credentials.json`, `oauth_token.json`, `oauth_client_secrets.json`) are staged in `git status`.
5. **Safe Pipeline / Storage Verification** (when changing `ocr_engine.py`, `storage.py`, or `utils.py`):
   - **NEVER** run `py -3 test_pipeline.py` directly against live `Desktop/AFCR_Scans` or live Google Sheets, because `test_pipeline.py` calls `storage.save_submission()` with dummy rows.
   - Instead, run an isolated test using `tempfile.TemporaryDirectory()` (patching `config.SCANS_DIR`, `config.CSV_LOG_PATH`, `config.EXCEL_FC_WORKBOOK_PATH`, and mocking `storage.sync_submission_to_google_sheets` or `google_sheets_enabled=False`) so live user files and spreadsheets stay untouched.
