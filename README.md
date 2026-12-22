# AFCR Timesheet Automation & Google Sheets Integration

Turnkey OCR scanning web application for **Affordable Food Cart Rentals (AFCR)** built for **Windows**. Scans daily timesheets and build/reconditioning forms (images or multi-page PDFs), extracts structured task rows via **Google Gemini Cloud Vision** (with automatic offline **RapidOCR** fallback), and syncs verified entries to **Google Sheets**, local CSV audit logs, and downloadable Excel workbooks (`FC121`–`FC130`, `Shop`, etc.).

---

## 🎯 Core Features

1. **Food Cart (FC) Tabbed Structure**:
   * Standardized across trailer tabs (`FC121` through `FC130`, `FC110`, `FC119`, `FC107`, `Shop`, plus custom tabs added from **Team & Trailers** or **+ New Trailer**).
   * Standard 9-Column Format matching `FC127`:
     `Name` | `Task` | `Category` | `Build / Reconditioning` | `Code` | `Date` | `Time In` | `Out` | `Task Total`
   * Automatic calculation of task duration (`Task Total`) and trailer total hours (`=SUM(I3:I500)` in Excel exports).

2. **Dual OCR Engine (Gemini Vision + Offline RapidOCR)**:
   * **Primary (Cloud)**: Uses Google Gemini Vision (configured via **AI Vision (Gemini)** in the top toolbar) for high-accuracy handwriting extraction on both Daily Timesheets and multi-page MT/RT forms.
   * **Fallback (Offline)**: Automatically falls back to local **RapidOCR (ONNX)** + OpenCV if no API key is set or offline mode is selected.
   * Auto-matches task descriptions to **MT (Build)**, **OT (Other)**, and **RT (Reconditioning)** codes in `codes.json`.

3. **Google Sheets Live Sync**:
   * Direct synchronization with your Google Drive spreadsheet (`FC TIMES_ FC121-130`).
   * Automatically creates and appends trailer tabs on Google Sheets when verified entries are submitted, with a one-click **Sync All** option.
   * Supports both **Sign in with Google (OAuth)** and **Service Account (`google_credentials.json`)** from the **Google Sheets Config** modal.

4. **Interactive Manager Hub on Windows**:
   * Opens in a standalone Edge/Chrome app window (`http://localhost:5000/manager`).
   * Switch between trailer tabs (`FC121`..`FC130`, `Shop`, etc.), search/filter entries, edit or delete rows inline, and manage workers & trailers via **Team & Trailers**.
   * Interactive multi-row verification modal with side-by-side scanned page preview & page-jump pills, flagged-page/overlap review banners, code autocomplete, duration recalculation, and **Save & Sync to Google Sheets & CSV**.
   * Includes **Run Sample Scan (Daily FC127)** and **Run Sample Scan (MT Form)** buttons for quick testing, plus **Export FC TIMES (.xlsx)** and **Export CSV Audit**.

---

## 🚀 Quick Start on Windows

1. Double-click `run.bat` (or `RunWindows.bat`, or the **AFCR Timesheet OCR** desktop shortcut).
2. The launcher automatically:
   * Locates Python (or installs Python 3.12 if missing) and hands off silently to `pythonw.exe` so the Command Prompt closes immediately.
   * Checks GitHub (`main` branch) for app updates while preserving your local settings and API keys.
   * Checks for an existing Microsoft Visual C++ Runtime (installing it only if missing) and verifies Python dependencies from `requirements.txt`.
   * Opens the **Manager Hub** in a standalone desktop window at `http://localhost:5000/manager`. Closing the window's red **X** shuts down the app cleanly.
3. Click **App Logs** in the top header anytime to view, filter, or copy diagnostic logs (automatically rotated in `Desktop/AFCR_Scans/logs/afcr_app.log`, capped around 4 MB total).
4. *(Optional)* To regenerate the desktop shortcut manually from the repo root, run `py -3 create_shortcut.py` (or `tools\create_desktop_shortcut.bat` from the repo root).

---

## 📊 Google Sheets Setup

1. Open the **Manager Hub** and click **Google Sheets Config** in the top toolbar.
2. Paste your Google Sheet URL from Google Drive.
3. Choose either connection tab:
   * **Easy: Sign in with Google**: Upload your OAuth `client_secrets.json` and click **Sign in with Google**.
   * **Advanced: Service Account**: Upload your `google_credentials.json` service account key and share the spreadsheet with that service account email.
4. Once connected, verified submissions automatically append to Google Sheets and the local CSV audit log. Use **Export FC TIMES (.xlsx)** anytime to download/refresh the multi-tab Excel workbook.

---

## 📁 Storage & Config Locations on Windows

* **CSV Audit Log:** `Desktop/AFCR_Scans/afcr_timesheet_log.csv`
* **Excel Workbook (on export/init):** `Desktop/AFCR_Scans/FC TIMES_ FC121-130.xlsx`
* **Scanned Images & PDF Pages:** `Desktop/AFCR_Scans/Images/`
* **Codes, Cart Tabs & Worker Roster:** `codes.json`
* **Local User Settings & API Key:** `settings.local.json` *(gitignored; preserved automatically across updates)*
