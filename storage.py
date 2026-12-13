import csv
import json
import os
import shutil
import re
import threading
import time
from datetime import datetime
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

import config
import utils

_SHEETS_LOCK = threading.RLock()
_SPREADSHEET_CACHE_TTL = 60.0
_TAB_VALUES_CACHE_TTL = 20.0
_sheets_cache = {
    "signature": None,
    "client": None,
    "spreadsheet": None,
    "spreadsheet_ts": 0.0,
    "worksheets_map": None,
    "worksheets_ts": 0.0,
    "tab_values": {},  # tab_title -> (timestamp, list[list[str]])
}


def invalidate_sheets_cache(clear_client: bool = False):
    """Clears cached Google Sheets worksheet data (and optionally client/handle)."""
    with _SHEETS_LOCK:
        _sheets_cache["tab_values"] = {}
        _sheets_cache["worksheets_map"] = None
        _sheets_cache["worksheets_ts"] = 0.0
        if clear_client:
            _sheets_cache["signature"] = None
            _sheets_cache["client"] = None
            _sheets_cache["spreadsheet"] = None
            _sheets_cache["spreadsheet_ts"] = 0.0


def _get_sheets_auth_signature(settings: dict) -> tuple:
    """Computes a lightweight signature to auto-invalidate cache on auth/config changes."""
    oauth_mtime = config.OAUTH_TOKEN_PATH.stat().st_mtime if config.OAUTH_TOKEN_PATH.exists() else 0.0
    creds_mtime = config.GOOGLE_CREDENTIALS_PATH.stat().st_mtime if config.GOOGLE_CREDENTIALS_PATH.exists() else 0.0
    return (
        bool(settings.get("google_sheets_enabled", True)),
        str(settings.get("google_sheet_id_or_url") or "").strip(),
        str(settings.get("google_sheet_title") or "").strip(),
        oauth_mtime,
        creds_mtime,
    )


def _get_spreadsheet_cached(settings: dict = None):
    """Returns a cached (gc, sh) tuple for the configured spreadsheet within TTL."""
    if settings is None:
        settings = config.get_settings()
    sig = _get_sheets_auth_signature(settings)
    now = time.monotonic()

    with _SHEETS_LOCK:
        if (
            _sheets_cache["signature"] == sig
            and _sheets_cache["client"] is not None
            and _sheets_cache["spreadsheet"] is not None
            and (now - _sheets_cache["spreadsheet_ts"]) < _SPREADSHEET_CACHE_TTL
        ):
            return _sheets_cache["client"], _sheets_cache["spreadsheet"]

    gc = _get_gspread_client()
    sh = _open_google_spreadsheet(gc, settings)
    with _SHEETS_LOCK:
        if _sheets_cache["signature"] != sig:
            _sheets_cache["tab_values"] = {}
            _sheets_cache["worksheets_map"] = None
            _sheets_cache["worksheets_ts"] = 0.0
        _sheets_cache["signature"] = sig
        _sheets_cache["client"] = gc
        _sheets_cache["spreadsheet"] = sh
        _sheets_cache["spreadsheet_ts"] = time.monotonic()
    return gc, sh


def _get_worksheets_map_cached(sh) -> dict:
    """Returns a {title: worksheet} mapping with short TTL."""
    now = time.monotonic()
    with _SHEETS_LOCK:
        if (
            _sheets_cache["spreadsheet"] is sh
            and _sheets_cache["worksheets_map"] is not None
            and (now - _sheets_cache["worksheets_ts"]) < _SPREADSHEET_CACHE_TTL
        ):
            return _sheets_cache["worksheets_map"]

    ws_map = {w.title: w for w in sh.worksheets()}
    with _SHEETS_LOCK:
        if _sheets_cache["spreadsheet"] is sh:
            _sheets_cache["worksheets_map"] = ws_map
            _sheets_cache["worksheets_ts"] = time.monotonic()
    return ws_map


def _get_cached_tab_values(tab_name: str, settings: dict):
    sig = _get_sheets_auth_signature(settings)
    now = time.monotonic()
    with _SHEETS_LOCK:
        if _sheets_cache["signature"] != sig:
            return None
        entry = _sheets_cache["tab_values"].get(tab_name)
        if entry and (now - entry[0]) < _TAB_VALUES_CACHE_TTL:
            return entry[1]
    return None


def _set_cached_tab_values(tab_name: str, vals: list, settings: dict):
    sig = _get_sheets_auth_signature(settings)
    with _SHEETS_LOCK:
        if _sheets_cache["signature"] == sig:
            _sheets_cache["tab_values"][tab_name] = (time.monotonic(), vals)

STANDARD_HEADERS = [
    "Name",
    "Task",
    "Category",
    "Build / Reconditioning",
    "Code",
    "Date",
    "Time In",
    "Out",
    "Task Total"
]

CSV_HEADERS = [
    "Submission ID",
    "Timestamp",
    "Source",
    "Worker Name",
    "Date",
    "Cart #",
    "Task",
    "Category",
    "Build / Reconditioning",
    "Code",
    "Time In",
    "Time Out",
    "Task Total",
    "Image File"
]

def normalize_cart_tab(raw_cart: str) -> str:
    """
    Normalizes a cart string into a standard tab name:
    e.g. '127' -> 'FC127', 'FC 127' -> 'FC127', '110' -> 'FC110', 'shop' -> 'Shop'
    """
    if not raw_cart:
        return "Shop"
    raw = str(raw_cart).strip()
    if not raw:
        return "Shop"
    
    # Check for shop or yard
    if re.search(r'shop|yard|office', raw, re.IGNORECASE):
        return "Shop"
        
    # Extract number (e.g. 127 from "FC127" or "127")
    match = re.search(r'(\d{2,4})', raw)
    if match:
        num = match.group(1)
        return f"FC{num}"
        
    return raw.upper().replace(" ", "")

def ensure_csv_file():
    """Ensures CSV audit log exists with headers."""
    config.SCANS_DIR.mkdir(parents=True, exist_ok=True)
    if not config.CSV_LOG_PATH.exists():
        with open(config.CSV_LOG_PATH, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADERS)

def ensure_workbook():
    """
    Ensures that the multi-tab FC TIMES Excel workbook exists in Desktop/AFCR_Scans
    as a local template / export backup.
    """
    config.SCANS_DIR.mkdir(parents=True, exist_ok=True)
    target_path = config.EXCEL_FC_WORKBOOK_PATH

    if not target_path.exists():
        if config.TEMPLATE_WORKBOOK_PATH.exists():
            shutil.copy2(config.TEMPLATE_WORKBOOK_PATH, target_path)
            return

        # Create new workbook with standard tabs
        wb = openpyxl.Workbook()
        default_sheet = wb.active
        wb.remove(default_sheet)

        standard_tabs = config.get_cart_tabs()
        for tab_name in standard_tabs:
            init_cart_worksheet(wb, tab_name)

        try:
            wb.save(target_path)
        except Exception as e:
            print(f"[Notice] Could not initialize Excel file: {e}")

def export_live_excel_workbook() -> Path:
    """
    Generates an up-to-date multi-tab Excel workbook from live data
    (Google Sheets primary, or local CSV fallback). Writes to
    config.EXCEL_FC_WORKBOOK_PATH, or a timestamped fallback in EXPORTS_DIR
    if the main workbook is currently locked open in Excel.
    """
    ensure_workbook()
    wb = openpyxl.Workbook()
    default_sheet = wb.active
    wb.remove(default_sheet)

    cart_tabs = config.get_cart_tabs()
    summaries = get_all_cart_summaries()
    seen = set()
    ordered_tabs = []
    for t in list(cart_tabs) + [s["cart_id"] for s in summaries if s.get("cart_id")]:
        norm = normalize_cart_tab(t)
        if norm not in seen:
            seen.add(norm)
            ordered_tabs.append(norm)

    for tab_name in ordered_tabs:
        ws = init_cart_worksheet(wb, tab_name)
        cart_info = get_cart_data(tab_name)
        for r in cart_info.get("rows", []):
            ws.append([
                r.get("name", ""),
                r.get("task", ""),
                r.get("category", ""),
                r.get("type", "Build"),
                r.get("code", ""),
                r.get("date", ""),
                r.get("time_in", ""),
                r.get("time_out", ""),
                r.get("task_total", ""),
            ])

    target_path = config.EXCEL_FC_WORKBOOK_PATH
    try:
        wb.save(target_path)
        return target_path
    except Exception:
        config.EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        fallback = config.EXPORTS_DIR / f"FC_TIMES_Export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        wb.save(fallback)
        return fallback


def init_cart_worksheet(wb, tab_name: str):
    """Initializes an Excel worksheet with standard AFCR headers and formatting."""
    ws = wb.create_sheet(title=tab_name)
    
    # Row 1: Trailer info & Total Time
    ws.cell(row=1, column=1, value=f"Trailer Number: {tab_name}")
    ws.cell(row=1, column=8, value="Total Time:")
    ws.cell(row=1, column=9, value="=SUM(I3:I500)")
    
    title_font = Font(name="Calibri", size=11, bold=True, color="1E3A8A")
    ws.cell(row=1, column=1).font = title_font
    ws.cell(row=1, column=8).font = title_font
    ws.cell(row=1, column=9).font = Font(name="Calibri", size=11, bold=True, color="047857")

    # Row 2: Standard column headers
    header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
    header_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin_border = Border(
        left=Side(style='thin', color='CBD5E1'),
        right=Side(style='thin', color='CBD5E1'),
        top=Side(style='thin', color='CBD5E1'),
        bottom=Side(style='medium', color='0F172A')
    )

    ws.append(STANDARD_HEADERS)
    ws.row_dimensions[2].height = 24

    for col_num in range(1, len(STANDARD_HEADERS) + 1):
        cell = ws.cell(row=2, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_alignment
        cell.border = thin_border

    widths = [16, 32, 22, 18, 10, 14, 12, 12, 14]
    for col_idx, width in enumerate(widths, 1):
        col_letter = get_column_letter(col_idx)
        ws.column_dimensions[col_letter].width = width

    return ws

def save_submission(record: dict) -> dict:
    """
    Saves a verified submission record.
    1. Validates all rows (ensuring start and end times are populated).
    2. Appends directly to the local CSV audit log (Desktop/AFCR_Scans/afcr_timesheet_log.csv).
    3. Pushes directly to Google Sheets as the PRIMARY source of truth (batch-appending per cart tab).
    Eliminates openpyxl background disk writes to avoid Windows file-locking crashes.
    """
    ensure_csv_file()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    submission_id = f"AFCR-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    source = str(record.get("source") or "Office Scanner").strip() or "Office Scanner"
    image_name = str(record.get("image_name") or "").strip()
    worker_name = str(record.get("worker_name") or "").strip() or "Unknown Worker"
    date_val = str(record.get("date") or "").strip() or datetime.now().strftime("%m/%d/%y")

    # If payload contains structured multi-rows
    raw_rows = record.get("rows")
    rows = [r for r in raw_rows if isinstance(r, dict)] if isinstance(raw_rows, list) else []
    if not rows:
        single_task = record.get("notes") or record.get("task") or "Timesheet Entry"
        single_cart = record.get("cart_id") or (config.get_cart_tabs()[0] if config.get_cart_tabs() else "Shop")
        single_hours = record.get("hours_worked") or "01:00:00"
        single_code = record.get("job_code") or ""
        rows = [{
            "task": single_task,
            "category": "General",
            "type": "Build",
            "code": single_code,
            "time_in": "08:00 AM",
            "time_out": "09:00 AM",
            "duration": single_hours,
            "cart_id": single_cart
        }]

    # Look up codes database for category & build type normalization
    codes_db = config.get_codes_db()
    code_meta_map = {}
    for code_list in [codes_db.get("mt_codes", []), codes_db.get("ot_codes", []), codes_db.get("rt_codes", [])]:
        for c_item in code_list:
            if c_item.get("code"):
                code_meta_map[c_item["code"].upper()] = c_item

    # Validate and normalize rows
    validated_rows = []
    for idx, item in enumerate(rows):
        t_in = str(item.get("time_in") or "").strip()
        t_out = str(item.get("time_out") or "").strip()

        # If time_out is missing, check if next row has time_in
        if not t_out and idx + 1 < len(rows):
            next_in = str(rows[idx + 1].get("time_in") or "").strip()
            if next_in:
                t_out = next_in

        # If time_in is missing, inherit from previous row's time_out
        if not t_in and idx > 0 and len(validated_rows) > 0:
            prev_out = validated_rows[-1]["time_out"]
            if prev_out:
                t_in = prev_out

        # If time_out is still missing, calculate from duration or default
        if not t_out and t_in:
            dur = str(item.get("duration") or "").strip()
            in_min = utils.parse_time_minutes(t_in)
            if in_min is not None and dur and dur != "0:00:00":
                dur_min = utils.parse_time_minutes(dur)
                if dur_min is not None:
                    t_out = utils.format_minutes_to_time((in_min + dur_min) % 1440)
            if not t_out and in_min is not None:
                t_out = utils.format_minutes_to_time((in_min + 30) % 1440)

        if not t_in:
            t_in = "08:00 AM"
            if not t_out:
                t_out = "09:00 AM"

        # Calculate exact duration
        dur_final = utils.calculate_time_duration(t_in, t_out)
        
        code_val = str(item.get("code") or "").strip().upper()
        meta = code_meta_map.get(code_val, {})
        
        task_name = str(item.get("task") or "").strip() or meta.get("task") or "General Work"
        category = str(item.get("category") or "").strip() or meta.get("category") or "Misc."
        build_type = str(item.get("type") or "").strip() or meta.get("type") or "Build"

        row_cart = str(item.get("cart_id") or "").strip() or str(record.get("cart_id") or "").strip() or "Shop"
        row_date = str(item.get("date") or "").strip() or date_val

        v_item = {
            "task": task_name,
            "category": category,
            "type": build_type,
            "code": code_val,
            "time_in": t_in,
            "time_out": t_out,
            "duration": dur_final,
            "cart_id": normalize_cart_tab(row_cart),
            "date": row_date
        }
        validated_rows.append(v_item)

    synced_tabs = set()
    csv_rows_to_write = []

    for v_item in validated_rows:
        tab_name = v_item["cart_id"]
        synced_tabs.add(tab_name)

        csv_rows_to_write.append([
            submission_id,
            timestamp,
            source,
            worker_name,
            v_item["date"],
            tab_name,
            v_item["task"],
            v_item["category"],
            v_item["type"],
            v_item["code"],
            v_item["time_in"],
            v_item["time_out"],
            v_item["duration"],
            image_name
        ])

    # 1. Append to local CSV audit log
    try:
        with open(config.CSV_LOG_PATH, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            for r in csv_rows_to_write:
                writer.writerow(r)
    except Exception as e:
        print(f"[CSV Log Write Error] {e}")

    # 2. Synchronize directly to Google Sheets (Primary Database)
    google_sync_res = sync_submission_to_google_sheets(worker_name, date_val, validated_rows)

    return {
        "status": "success",
        "submission_id": submission_id,
        "timestamp": timestamp,
        "rows_saved": len(validated_rows),
        "tabs_updated": list(synced_tabs),
        "csv_path": str(config.CSV_LOG_PATH),
        "google_sync": google_sync_res
    }

def _get_gspread_client():
    """
    Returns an authenticated gspread client.
    Priority: OAuth token > Service Account JSON.
    """
    import gspread
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request

    SCOPES = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive.file'
    ]

    # 1. Try OAuth token first
    oauth_err = None
    if config.OAUTH_TOKEN_PATH.exists():
        try:
            token_data = json.loads(config.OAUTH_TOKEN_PATH.read_text(encoding='utf-8'))
            creds = Credentials(
                token=token_data.get("token"),
                refresh_token=token_data.get("refresh_token"),
                token_uri=token_data.get("token_uri", "https://oauth2.googleapis.com/token"),
                client_id=token_data.get("client_id"),
                client_secret=token_data.get("client_secret"),
                scopes=token_data.get("scopes", SCOPES)
            )
            if creds.expired and creds.refresh_token:
                creds.refresh(Request())
                token_data["token"] = creds.token
                config.OAUTH_TOKEN_PATH.write_text(json.dumps(token_data, indent=2), encoding='utf-8')
            return gspread.authorize(creds)
        except Exception as e:
            oauth_err = str(e)
            print(f"[OAuth] Token auth failed, falling back to service account: {e}")

    # 2. Fall back to service account JSON
    if config.GOOGLE_CREDENTIALS_PATH.exists():
        return gspread.service_account(filename=str(config.GOOGLE_CREDENTIALS_PATH))

    if oauth_err:
        if "invalid_grant" in oauth_err.lower() or "expired" in oauth_err.lower() or "revoked" in oauth_err.lower():
            raise RuntimeError("Google sign-in expired (invalid_grant). Click Reconnect Google to sign in again.")
        raise RuntimeError(f"Google OAuth error: {oauth_err}")

    raise Exception("No Google credentials found. Please connect your Google account in Settings.")

def _open_google_spreadsheet(gc, settings: dict = None):
    """
    Centralized, resilient helper to open Elijah's Google Spreadsheet.
    Attempts: URL -> Key/ID -> Title -> Accessible spreadsheets.
    """
    if settings is None:
        settings = config.get_settings()
    sheet_id_or_url = str(settings.get("google_sheet_id_or_url") or "").strip()
    sheet_title = str(settings.get("google_sheet_title") or "").strip() or "FC TIMES_ FC121-130"

    # 1. Open by URL if provided
    if sheet_id_or_url:
        if "docs.google.com" in sheet_id_or_url:
            return gc.open_by_url(sheet_id_or_url)
        else:
            try:
                return gc.open_by_key(sheet_id_or_url)
            except Exception:
                pass

    # 2. Open by Title
    if sheet_title:
        try:
            return gc.open(sheet_title)
        except Exception:
            pass

    # 3. Fallback: Search accessible spreadsheets
    try:
        all_sheets = gc.openall()
        if all_sheets:
            for s in all_sheets:
                if sheet_title.lower() in s.title.lower() or "timesheet" in s.title.lower() or "fc" in s.title.lower():
                    return s
            return all_sheets[0]
    except Exception:
        pass

    raise Exception(f"Could not open Google Sheet '{sheet_title}'. Please verify the Google Sheet URL in Settings.")

def sync_submission_to_google_sheets(worker_name: str, date_val: str, rows: list) -> dict:
    """
    Fast batch-append of timesheet rows to Elijah's Google Sheets tabs.
    Groups rows by cart tab and sends all rows for a tab in a SINGLE API call.
    Auto-creates and formats the cart tab if it does not yet exist.
    """
    settings = config.get_settings()
    if not settings.get("google_sheets_enabled", True):
        return {"status": "skipped", "message": "Google Sheets sync disabled in settings"}

    has_oauth = config.OAUTH_TOKEN_PATH.exists()
    has_service = config.GOOGLE_CREDENTIALS_PATH.exists()
    if not has_oauth and not has_service:
        return {
            "status": "not_configured",
            "message": "No Google credentials found. Connect your Google account in Settings."
        }

    try:
        gc, sh = _get_spreadsheet_cached(settings)

        # Group rows by cart tab
        rows_by_tab = {}
        for item in rows:
            cart_raw = item.get("cart_id") or "Shop"
            tab_name = normalize_cart_tab(cart_raw)
            if tab_name not in rows_by_tab:
                rows_by_tab[tab_name] = []

            row_to_push = [
                worker_name,
                str(item.get("task") or "").strip() or "General Work",
                str(item.get("category") or "").strip() or "Misc.",
                str(item.get("type") or "Build").strip() or "Build",
                str(item.get("code") or "").strip(),
                str(item.get("date") or date_val).strip() or date_val,
                str(item.get("time_in") or "").strip(),
                str(item.get("time_out") or "").strip(),
                str(item.get("duration") or "").strip()
            ]
            rows_by_tab[tab_name].append(row_to_push)

        tabs_pushed = {}
        for tab_name, tab_rows in rows_by_tab.items():
            try:
                ws = sh.worksheet(tab_name)
            except Exception:
                ws = sh.add_worksheet(title=tab_name, rows=500, cols=12)
                ws.append_row([f"Trailer Number: {tab_name}", "", "", "", "", "", "", "Total Time:", "=SUM(I3:I500)"], value_input_option='USER_ENTERED')
                ws.append_row(STANDARD_HEADERS, value_input_option='USER_ENTERED')

            # Ensure header rows exist if worksheet was completely empty
            try:
                first_row = ws.row_values(1)
                if not first_row:
                    ws.update('A1:I2', [
                        [f"Trailer Number: {tab_name}", "", "", "", "", "", "", "Total Time:", "=SUM(I3:I500)"],
                        STANDARD_HEADERS
                    ], value_input_option='USER_ENTERED')
            except Exception:
                pass

            # Fast single-request batch append for this cart tab
            ws.append_rows(tab_rows, value_input_option='USER_ENTERED')
            tabs_pushed[tab_name] = len(tab_rows)

        invalidate_sheets_cache()
        return {
            "status": "success",
            "spreadsheet_title": sh.title,
            "spreadsheet_url": sh.url,
            "tabs_updated": tabs_pushed
        }

    except Exception as e:
        print(f"[Google Sheets Error] {e}")
        return {"status": "error", "message": str(e)}

def test_google_sheets_connection() -> dict:
    """Tests connection to Google Sheets and returns spreadsheet info."""
    has_oauth = config.OAUTH_TOKEN_PATH.exists()
    has_service = config.GOOGLE_CREDENTIALS_PATH.exists()
    if not has_oauth and not has_service:
        return {
            "connected": False,
            "error": "No Google credentials found. Sign in with Google or upload a service account JSON in Settings."
        }

    try:
        _, sh = _get_spreadsheet_cached()

        worksheets = [w.title for w in sh.worksheets()]
        return {
            "connected": True,
            "title": sh.title,
            "url": sh.url,
            "worksheets": worksheets
        }
    except Exception as e:
        err_msg = str(e)
        cause = getattr(e, '__cause__', None)
        if not err_msg and cause:
            err_msg = str(cause)
        if not err_msg:
            err_msg = repr(e)
        if "Google Sheets API has not been used" in err_msg or "it is disabled" in err_msg:
            err_msg = "Google Sheets API is disabled in your Google Cloud project. Please visit https://console.developers.google.com/apis/api/sheets.googleapis.com/overview and click Enable."
        elif isinstance(e, PermissionError):
            if cause:
                err_msg = f"Permission error: {cause}"
            else:
                err_msg = "Permission denied. Ensure the Google Sheets API is enabled and your account has access to the sheet."

        return {
            "connected": False,
            "oauth_expired": ("invalid_grant" in err_msg.lower() or "expired" in err_msg.lower()),
            "error": err_msg
        }

def _parse_sheet_tab_rows(all_vals: list) -> tuple[list, str]:
    """Parses 2D worksheet values into normalized row dicts and total time string."""
    if not all_vals:
        return [], "0:00:00"

    total_time_str = "0:00:00"
    if len(all_vals) >= 1 and len(all_vals[0]) >= 9:
        total_time_str = all_vals[0][8]

    rows = []
    for idx, r in enumerate(all_vals[2:], start=3):
        if not any(r):
            continue
        name = r[0] if len(r) > 0 else ""
        task = r[1] if len(r) > 1 else ""
        category = r[2] if len(r) > 2 else ""
        build_type = r[3] if len(r) > 3 else ""
        code = r[4] if len(r) > 4 else ""
        date_val = r[5] if len(r) > 5 else ""
        time_in = r[6] if len(r) > 6 else ""
        time_out = r[7] if len(r) > 7 else ""
        task_total = r[8] if len(r) > 8 else ""

        if not task and not time_in and not time_out and not code:
            continue

        if (not task_total or task_total == "0:00:00" or task_total.startswith("=")) and time_in and time_out:
            task_total = utils.calculate_time_duration(time_in, time_out)

        rows.append({
            "row_idx": idx,
            "name": name,
            "task": task,
            "category": category,
            "type": build_type,
            "code": code,
            "date": date_val,
            "time_in": time_in,
            "time_out": time_out,
            "task_total": task_total
        })

    if (not total_time_str or total_time_str == "0:00:00" or total_time_str.startswith("=") or "total" in total_time_str.lower()) and rows:
        total_time_str = calculate_rows_total_time(rows)

    return rows, total_time_str


def get_cart_data(cart_id: str) -> dict:
    """
    Returns the headers, rows, and total hours for a specific cart sheet tab.
    Priority 1: Read live from Google Sheets if connected (with short-TTL cache).
    Priority 2: Fall back to local CSV audit log if offline or unconfigured.
    Priority 3: Fall back to local Excel in read-only mode if available.
    """
    cart_tab = normalize_cart_tab(cart_id)

    # Priority 1: Google Sheets (Source of Truth)
    settings = config.get_settings()
    if settings.get("google_sheets_enabled", True) and (config.OAUTH_TOKEN_PATH.exists() or config.GOOGLE_CREDENTIALS_PATH.exists()):
        try:
            all_vals = _get_cached_tab_values(cart_tab, settings)
            if all_vals is None:
                _, sh = _get_spreadsheet_cached(settings)
                try:
                    ws = sh.worksheet(cart_tab)
                    all_vals = ws.get_all_values()
                    _set_cached_tab_values(cart_tab, all_vals, settings)
                except Exception:
                    all_vals = None

            if all_vals:
                rows, total_time_str = _parse_sheet_tab_rows(all_vals)
                return {
                    "cart_id": cart_tab,
                    "exists": True,
                    "total_time": total_time_str,
                    "rows": rows,
                    "source": "google_sheets"
                }
        except Exception as e:
            print(f"[Google Sheets Cart Read Notice] {e}")

    # Priority 2: Fall back to local CSV audit log
    ensure_csv_file()
    csv_rows = []
    if config.CSV_LOG_PATH.exists():
        try:
            with open(config.CSV_LOG_PATH, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for idx, row in enumerate(reader, start=3):
                    if normalize_cart_tab(row.get("Cart #", "")) == cart_tab:
                        t_in = row.get("Time In", "")
                        t_out = row.get("Time Out", "")
                        t_tot = row.get("Task Total", "")
                        if (not t_tot or t_tot == "0:00:00") and t_in and t_out:
                            t_tot = utils.calculate_time_duration(t_in, t_out)

                        csv_rows.append({
                            "row_idx": idx,
                            "name": row.get("Worker Name", ""),
                            "task": row.get("Task", ""),
                            "category": row.get("Category", ""),
                            "type": row.get("Build / Reconditioning", "Build"),
                            "code": row.get("Code", ""),
                            "date": row.get("Date", ""),
                            "time_in": t_in,
                            "time_out": t_out,
                            "task_total": t_tot
                        })
        except Exception as e:
            print(f"[CSV Cart Read Error] {e}")

    if csv_rows:
        return {
            "cart_id": cart_tab,
            "exists": True,
            "total_time": calculate_rows_total_time(csv_rows),
            "rows": csv_rows,
            "source": "csv_audit_log"
        }

    # Priority 3: Fall back to Excel file in read-only mode if exists
    if config.EXCEL_FC_WORKBOOK_PATH.exists():
        try:
            wb = openpyxl.load_workbook(config.EXCEL_FC_WORKBOOK_PATH, data_only=True, read_only=True)
            if cart_tab in wb.sheetnames:
                ws = wb[cart_tab]
                rows = []
                for r_idx, row in enumerate(ws.iter_rows(min_row=3, values_only=True), start=3):
                    if not row or not any(row):
                        continue
                    name = str(row[0] or "") if len(row) > 0 else ""
                    task = str(row[1] or "") if len(row) > 1 else ""
                    t_in = format_time_cell(row[6]) if len(row) > 6 else ""
                    t_out = format_time_cell(row[7]) if len(row) > 7 else ""
                    t_tot = format_duration_cell(row[8]) if len(row) > 8 else ""

                    if not task and not t_in and not t_out:
                        continue

                    if (not t_tot or t_tot == "0:00:00" or t_tot.startswith("=")) and t_in and t_out:
                        t_tot = utils.calculate_time_duration(t_in, t_out)

                    rows.append({
                        "row_idx": r_idx,
                        "name": name,
                        "task": task,
                        "category": str(row[2] or "") if len(row) > 2 else "",
                        "type": str(row[3] or "Build") if len(row) > 3 else "Build",
                        "code": str(row[4] or "") if len(row) > 4 else "",
                        "date": format_date_cell(row[5]) if len(row) > 5 else "",
                        "time_in": t_in,
                        "time_out": t_out,
                        "task_total": t_tot
                    })
                wb.close()
                return {
                    "cart_id": cart_tab,
                    "exists": True,
                    "total_time": calculate_rows_total_time(rows),
                    "rows": rows,
                    "source": "excel_readonly"
                }
            wb.close()
        except Exception:
            pass

    return {
        "cart_id": cart_tab,
        "exists": False,
        "rows": [],
        "total_time": "0:00:00",
        "source": "none"
    }

def calculate_rows_total_time(rows: list) -> str:
    """Calculates sum of HH:MM:SS durations across rows."""
    total_seconds = 0
    for r in rows:
        val = r.get("task_total", "")
        if ":" in str(val):
            parts = str(val).split(":")
            try:
                hrs = int(parts[0])
                mins = int(parts[1]) if len(parts) > 1 else 0
                secs = int(parts[2]) if len(parts) > 2 else 0
                total_seconds += (hrs * 3600) + (mins * 60) + secs
            except ValueError:
                pass
    hrs = total_seconds // 3600
    mins = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    return f"{hrs}:{mins:02d}:{secs:02d}"

def _fetch_all_tab_values_batched(sh, tab_names: list, available_worksheets: dict, settings: dict) -> dict:
    """Fetches all existing cart tab ranges in 1 Google Sheets batch API call."""
    existing_tabs = [t for t in tab_names if t in available_worksheets]
    results = {}
    missing_for_batch = []

    for tab in existing_tabs:
        cached = _get_cached_tab_values(tab, settings)
        if cached is not None:
            results[tab] = cached
        else:
            missing_for_batch.append(tab)

    if not missing_for_batch:
        return results

    if hasattr(sh, "values_batch_get"):
        try:
            ranges = [f"'{t.replace(chr(39), chr(39)*2)}'!A:I" for t in missing_for_batch]
            resp = sh.values_batch_get(ranges)
            value_ranges = resp.get("valueRanges", []) if isinstance(resp, dict) else []
            if len(value_ranges) == len(missing_for_batch):
                for tab, vr in zip(missing_for_batch, value_ranges):
                    vals = vr.get("values", []) if isinstance(vr, dict) else []
                    results[tab] = vals
                    _set_cached_tab_values(tab, vals, settings)
                return results
        except Exception as e:
            print(f"[Google Sheets Batch Read Notice] {e}")

    for tab in missing_for_batch:
        vals = available_worksheets[tab].get_all_values()
        results[tab] = vals
        _set_cached_tab_values(tab, vals, settings)
    return results


def get_all_cart_summaries() -> list:
    """Returns summaries of all cart tabs (number of tasks, total time)."""
    cart_tabs = config.get_cart_tabs()
    summaries = []

    # Check if Google Sheets is connected
    settings = config.get_settings()
    sh = None
    if settings.get("google_sheets_enabled", True) and (config.OAUTH_TOKEN_PATH.exists() or config.GOOGLE_CREDENTIALS_PATH.exists()):
        try:
            _, sh = _get_spreadsheet_cached(settings)
        except Exception:
            sh = None

    if sh:
        try:
            available_worksheets = _get_worksheets_map_cached(sh)
            norm_tabs = [normalize_cart_tab(t) for t in cart_tabs]
            tab_values_map = _fetch_all_tab_values_batched(sh, norm_tabs, available_worksheets, settings)

            for norm_tab in norm_tabs:
                if norm_tab in tab_values_map:
                    vals = tab_values_map[norm_tab]
                    rows, total_time = _parse_sheet_tab_rows(vals)
                    summaries.append({
                        "cart_id": norm_tab,
                        "entry_count": len(rows),
                        "total_time": total_time
                    })
                else:
                    summaries.append({
                        "cart_id": norm_tab,
                        "entry_count": 0,
                        "total_time": "0:00:00"
                    })
            return summaries
        except Exception as e:
            print(f"[Google Sheets Summaries Error] {e}")

    # Fallback: Calculate from CSV audit log
    ensure_csv_file()
    tab_counts = {normalize_cart_tab(t): [] for t in cart_tabs}
    try:
        with open(config.CSV_LOG_PATH, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                ct = normalize_cart_tab(row.get("Cart #", ""))
                if ct not in tab_counts:
                    tab_counts[ct] = []
                tab_counts[ct].append(row)
    except Exception:
        pass

    for tab_name in cart_tabs:
        norm_tab = normalize_cart_tab(tab_name)
        rows = tab_counts.get(norm_tab, [])
        dur_rows = [{"task_total": r.get("Task Total", "")} for r in rows]
        summaries.append({
            "cart_id": norm_tab,
            "entry_count": len(rows),
            "total_time": calculate_rows_total_time(dur_rows)
        })

    return summaries

def format_date_cell(val) -> str:
    if val is None:
        return ""
    if hasattr(val, "strftime"):
        return val.strftime("%m/%d/%y")
    return str(val)

def format_time_cell(val) -> str:
    if val is None:
        return ""
    if hasattr(val, "strftime"):
        return val.strftime("%I:%M %p")
    return str(val)

def format_duration_cell(val) -> str:
    if val is None:
        return "0:00:00"
    if hasattr(val, "total_seconds"):
        total_secs = int(val.total_seconds())
        hrs = total_secs // 3600
        mins = (total_secs % 3600) // 60
        secs = total_secs % 60
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"
    return str(val)

def get_recent_history(limit: int = 50) -> list:
    """Retrieves recent entries from CSV log."""
    ensure_csv_file()
    records = []
    try:
        with open(config.CSV_LOG_PATH, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append(row)
    except Exception as e:
        print(f"Error reading history: {e}")

    return list(reversed(records))[:limit]

def delete_submission(submission_id: str) -> bool:
    """Removes submission from CSV."""
    if not submission_id:
        return False

    if config.CSV_LOG_PATH.exists():
        rows = []
        headers = None
        try:
            with open(config.CSV_LOG_PATH, mode='r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader, None)
                for row in reader:
                    if row and row[0].strip() != submission_id.strip():
                        rows.append(row)

            if headers:
                with open(config.CSV_LOG_PATH, mode='w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(headers)
                    writer.writerows(rows)
            return True
        except Exception as e:
            print(f"Error deleting row: {e}")
            return False

    return False

def sync_tab_to_google_sheets(tab_name: str) -> dict:
    """
    Syncs the contents of a specific cart tab into Google Sheets.
    Pulls data from CSV audit log or Excel and uploads to Google Sheets.
    """
    settings = config.get_settings()
    if not settings.get("google_sheets_enabled", True):
        return {"status": "skipped", "message": "Google Sheets sync disabled in settings"}

    has_oauth = config.OAUTH_TOKEN_PATH.exists()
    has_service = config.GOOGLE_CREDENTIALS_PATH.exists()
    if not has_oauth and not has_service:
        return {"status": "not_configured", "message": "No Google credentials found."}

    try:
        _, sh = _get_spreadsheet_cached(settings)

        norm_tab = normalize_cart_tab(tab_name)
        try:
            ws = sh.worksheet(norm_tab)
        except Exception:
            ws = sh.add_worksheet(title=norm_tab, rows=500, cols=12)

        cart_info = get_cart_data(norm_tab)
        rows = cart_info.get("rows", [])

        header_row1 = [f"Trailer Number: {norm_tab}", "", "", "", "", "", "", "Total Time:", "=SUM(I3:I500)"]
        all_values = [header_row1, STANDARD_HEADERS]
        for r in rows:
            all_values.append([
                r.get("name", ""),
                r.get("task", ""),
                r.get("category", ""),
                r.get("type", "Build"),
                r.get("code", ""),
                r.get("date", ""),
                r.get("time_in", ""),
                r.get("time_out", ""),
                r.get("task_total", "")
            ])

        ws.clear()
        ws.update('A1', all_values, value_input_option='USER_ENTERED')
        invalidate_sheets_cache()
        return {"status": "success", "message": f"Tab {norm_tab} synced to Google Sheets"}
    except Exception as e:
        print(f"[Google Sheets Sync Tab Error] {e}")
        return {"status": "error", "message": str(e)}

def sync_all_tabs_to_google_sheets() -> dict:
    """
    Syncs all cart tabs into Google Sheets.
    """
    cart_tabs = config.get_cart_tabs()
    synced = []
    errors = []
    for tab in cart_tabs:
        res = sync_tab_to_google_sheets(tab)
        if res.get("status") == "success":
            synced.append(tab)
        else:
            errors.append(f"{tab}: {res.get('message')}")
    return {
        "status": "success" if synced else "error",
        "synced": synced,
        "errors": errors,
        "count": len(synced)
    }

def update_cart_row(cart_id: str, row_idx: int, updated_data: dict) -> dict:
    """
    Updates an existing entry by hand in Google Sheets and CSV log.
    Eliminates openpyxl file locking.
    """
    cart_tab = normalize_cart_tab(cart_id)
    new_cart_raw = updated_data.get("cart_id")
    new_cart_tab = normalize_cart_tab(new_cart_raw) if new_cart_raw else cart_tab

    time_in = str(updated_data.get("time_in") or "").strip()
    time_out = str(updated_data.get("time_out") or "").strip()
    duration = str(updated_data.get("task_total") or "").strip()

    if time_in and time_out:
        duration = utils.calculate_time_duration(time_in, time_out)
    elif not duration or duration == "0:00:00":
        duration = "0:00:00"

    worker_name = str(updated_data.get("name") or "").strip()
    task_name = str(updated_data.get("task") or "").strip()
    category = str(updated_data.get("category") or "").strip() or "Misc."
    build_type = str(updated_data.get("type") or "Build").strip() or "Build"
    code = str(updated_data.get("code") or "").strip()
    date_val = str(updated_data.get("date") or "").strip()

    # Update Google Sheets if connected
    try:
        _, sh = _get_spreadsheet_cached()
        ws = sh.worksheet(cart_tab)

        if new_cart_tab != cart_tab:
            # Delete from old tab
            ws.delete_rows(row_idx)
            # Add to new tab
            try:
                target_ws = sh.worksheet(new_cart_tab)
            except Exception:
                target_ws = sh.add_worksheet(title=new_cart_tab, rows=500, cols=12)
                target_ws.append_row([f"Trailer Number: {new_cart_tab}", "", "", "", "", "", "", "Total Time:", "=SUM(I3:I500)"], value_input_option='USER_ENTERED')
                target_ws.append_row(STANDARD_HEADERS, value_input_option='USER_ENTERED')
            target_ws.append_row([worker_name, task_name, category, build_type, code, date_val, time_in, time_out, duration], value_input_option='USER_ENTERED')
        else:
            # Update in place in Google Sheets
            ws.update(f'A{row_idx}:I{row_idx}', [[worker_name, task_name, category, build_type, code, date_val, time_in, time_out, duration]], value_input_option='USER_ENTERED')
        invalidate_sheets_cache()
    except Exception as e:
        print(f"[Google Sheets Row Update Notice] {e}")

    # Also update in local CSV if found
    try:
        ensure_csv_file()
        if config.CSV_LOG_PATH.exists():
            rows = []
            with open(config.CSV_LOG_PATH, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader, None)
                for r in reader:
                    if r and len(r) >= 13 and r[5] == cart_tab and r[3] == worker_name and r[9] == code:
                        r[3] = worker_name
                        r[4] = date_val
                        r[5] = new_cart_tab
                        r[6] = task_name
                        r[7] = category
                        r[8] = build_type
                        r[9] = code
                        r[10] = time_in
                        r[11] = time_out
                        r[12] = duration
                    rows.append(r)
            if headers:
                with open(config.CSV_LOG_PATH, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(headers)
                    writer.writerows(rows)
    except Exception as ex:
        print(f"[CSV Row Update Notice] {ex}")

    return {
        "status": "success",
        "message": f"Updated entry for {worker_name} ({task_name})",
        "cart_id": new_cart_tab
    }

def delete_cart_row(cart_id: str, row_idx: int, row_data: dict = None) -> dict:
    """
    Deletes an entry from Excel, CSV audit log, and Google Sheets.
    Uses row_idx and optional row_data fields for precision matching across sources.
    Fully tied across all pages and tabs (works seamlessly from 'All' or specific cart tabs).
    """
    if row_data is None:
        row_data = {}

    cart_raw = str(cart_id or "").strip()
    cand_cart = row_data.get("cart_id") or row_data.get("Cart #") or row_data.get("cart") or ""
    if cart_raw.upper() in ["__ALL__", "ALL", "ALL AUDIT LOG", "ALLAUDITLOG"] and cand_cart:
        cart_tab = normalize_cart_tab(cand_cart)
    else:
        cart_tab = normalize_cart_tab(cart_raw) if cart_raw else normalize_cart_tab(cand_cart)

    w_name = str(row_data.get("name", "") or row_data.get("Worker Name", "")).strip()
    t_task = str(row_data.get("task", "") or row_data.get("Task", "")).strip()
    t_in = str(row_data.get("time_in", "") or row_data.get("Time In", "")).strip()
    t_out = str(row_data.get("time_out", "") or row_data.get("Time Out", "")).strip()
    t_code = str(row_data.get("code", "") or row_data.get("Code", "")).strip()
    date_val = str(row_data.get("date", "") or row_data.get("Date", "")).strip()
    sub_id = str(row_data.get("submission_id", "") or row_data.get("Submission ID", "")).strip()

    deleted_from = []

    # 1. Delete from local Excel workbook
    if config.EXCEL_FC_WORKBOOK_PATH.exists():
        try:
            wb = openpyxl.load_workbook(config.EXCEL_FC_WORKBOOK_PATH)
            target_sheet_name = None
            target_r = None

            if cart_tab in wb.sheetnames:
                sheets_to_search = [cart_tab]
            else:
                sheets_to_search = [s for s in wb.sheetnames if s.startswith("FC") or s == "Shop"]

            for sname in sheets_to_search:
                ws = wb[sname]
                if w_name or t_task:
                    for r_i in range(3, ws.max_row + 1):
                        cell_name = str(ws.cell(r_i, 1).value or "").strip()
                        cell_task = str(ws.cell(r_i, 2).value or "").strip()
                        
                        w_match = not w_name or (w_name.lower() in cell_name.lower() or cell_name.lower() in w_name.lower())
                        t_match = not t_task or (t_task.lower() in cell_task.lower() or cell_task.lower() in t_task.lower())
                        if w_match and t_match:
                            target_sheet_name = sname
                            target_r = r_i
                            break
                if target_r is None and sname == cart_tab and 3 <= row_idx <= ws.max_row:
                    target_sheet_name = sname
                    target_r = row_idx
                if target_r:
                    break

            if target_sheet_name and target_r:
                ws = wb[target_sheet_name]
                ws.delete_rows(target_r, 1)
                wb.save(config.EXCEL_FC_WORKBOOK_PATH)
                cart_tab = target_sheet_name
                deleted_from.append(f"Excel ({target_sheet_name})")
                print(f"[Excel] Deleted row {target_r} from {target_sheet_name}")
        except Exception as ex:
            print(f"[Excel Delete Row Error] {ex}")

    # 2. Delete matching entry from CSV audit log
    if config.CSV_LOG_PATH.exists():
        try:
            rows = []
            deleted_csv = False
            with open(config.CSV_LOG_PATH, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader, None)
                for r in reader:
                    if not deleted_csv and r and len(r) >= 12:
                        # Match by Submission ID if provided
                        if sub_id and r[0].strip() == sub_id:
                            deleted_csv = True
                            continue
                        
                        r_cart = normalize_cart_tab(r[5]) if len(r) > 5 else ""
                        r_worker = r[3].strip() if len(r) > 3 else ""
                        r_task = r[6].strip() if len(r) > 6 else ""

                        cart_matches = (not cart_tab or cart_tab.upper() in ["__ALL__", "ALL"] or r_cart == cart_tab)
                        w_match = not w_name or (w_name.lower() in r_worker.lower() or r_worker.lower() in w_name.lower())
                        t_match = not t_task or (t_task.lower() in r_task.lower() or r_task.lower() in t_task.lower())

                        if cart_matches and w_match and t_match:
                            deleted_csv = True
                            continue
                    rows.append(r)
            if headers and deleted_csv:
                with open(config.CSV_LOG_PATH, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(headers)
                    writer.writerows(rows)
                deleted_from.append("CSV Log")
                print(f"[CSV] Deleted row matching {w_name} / {t_task}")
        except Exception as ex:
            print(f"[CSV Delete Row Error] {ex}")

    # 3. Delete from Google Sheets if connected
    settings = config.get_settings()
    if settings.get("google_sheets_enabled", True) and (config.OAUTH_TOKEN_PATH.exists() or config.GOOGLE_CREDENTIALS_PATH.exists()):
        try:
            _, sh = _get_spreadsheet_cached(settings)
            if cart_tab and cart_tab.upper() not in ["__ALL__", "ALL"]:
                try:
                    ws = sh.worksheet(cart_tab)
                    all_vals = ws.get_all_values()
                    target_gs_row = None
                    if w_name or t_task:
                        for g_idx, r_vals in enumerate(all_vals[2:], start=3):
                            g_name = r_vals[0].strip() if len(r_vals) > 0 else ""
                            g_task = r_vals[1].strip() if len(r_vals) > 1 else ""
                            w_m = not w_name or (w_name.lower() in g_name.lower() or g_name.lower() in w_name.lower())
                            t_m = not t_task or (t_task.lower() in g_task.lower() or g_task.lower() in t_task.lower())
                            if w_m and t_m:
                                target_gs_row = g_idx
                                break
                    if target_gs_row is None and 3 <= row_idx <= ws.row_count:
                        target_gs_row = row_idx

                    if target_gs_row and 3 <= target_gs_row <= ws.row_count:
                        ws.delete_rows(target_gs_row)
                        invalidate_sheets_cache()
                        deleted_from.append(f"Google Sheets ({cart_tab})")
                        print(f"[Google Sheets] Deleted row {target_gs_row} from {cart_tab}")
                except Exception as ws_err:
                    print(f"[Google Sheets Delete Row Error on {cart_tab}] {ws_err}")
        except Exception as e:
            print(f"[Google Sheets Delete Row Notice] {e}")

    return {
        "status": "success",
        "message": f"Row deleted from {cart_tab} ({', '.join(deleted_from) if deleted_from else 'local storage'})",
        "deleted_from": deleted_from
    }

def clear_cart_tab(cart_id: str) -> dict:
    """
    Clears all timesheet entries from a specific food cart tab across Excel,
    CSV audit log, and Google Sheets while preserving Row 1 (header title & formula)
    and Row 2 (column headers).
    If cart_id is '__ALL__' or 'All', clears all entries across all tabs simultaneously.
    """
    if str(cart_id).strip().upper() in ["__ALL__", "ALL", "ALL AUDIT LOG", "ALLAUDITLOG", "ALL CARTS", "ALLCARTS"]:
        print("[Storage] Clearing all timesheet entries across ALL trailer tabs...")
        return clear_all_timesheet_entries()

    cart_tab = normalize_cart_tab(cart_id)
    cleared_from = []

    # 1. Clear in local Excel workbook
    if config.EXCEL_FC_WORKBOOK_PATH.exists():
        try:
            wb = openpyxl.load_workbook(config.EXCEL_FC_WORKBOOK_PATH)
            if cart_tab in wb.sheetnames:
                ws = wb[cart_tab]
                if ws.max_row > 2:
                    ws.delete_rows(3, ws.max_row - 2)
                ws.cell(1, 1, value=f"Trailer Number: {cart_tab}")
                ws.cell(1, 8, value="Total Time:")
                ws.cell(1, 9, value="=SUM(I3:I500)")
                for c_idx, h_name in enumerate(STANDARD_HEADERS, start=1):
                    ws.cell(2, c_idx, value=h_name)
                wb.save(config.EXCEL_FC_WORKBOOK_PATH)
                cleared_from.append("Excel")
                print(f"[Excel] Cleared all entries for {cart_tab}")
        except Exception as ex:
            print(f"[Excel Clear Cart Error] {ex}")

    # 2. Clear all rows matching this cart from CSV audit log
    if config.CSV_LOG_PATH.exists():
        try:
            kept_rows = []
            with open(config.CSV_LOG_PATH, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader, None)
                for r in reader:
                    if r and len(r) >= 6:
                        if normalize_cart_tab(r[5]) != cart_tab:
                            kept_rows.append(r)
                    else:
                        kept_rows.append(r)
            if headers:
                with open(config.CSV_LOG_PATH, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(headers)
                    writer.writerows(kept_rows)
                cleared_from.append("CSV")
                print(f"[CSV] Cleared entries for {cart_tab}")
        except Exception as ex:
            print(f"[CSV Clear Cart Error] {ex}")

    # 3. Clear data in Google Sheets worksheet
    settings = config.get_settings()
    if settings.get("google_sheets_enabled", True) and (config.OAUTH_TOKEN_PATH.exists() or config.GOOGLE_CREDENTIALS_PATH.exists()):
        try:
            gc = _get_gspread_client()
            sh = _open_google_spreadsheet(gc, settings)
            try:
                ws = sh.worksheet(cart_tab)
                if ws.row_count > 2:
                    header_r1 = [f"Trailer Number: {cart_tab}", "", "", "", "", "", "", "Total Time:", "=SUM(I3:I500)"]
                    ws.clear()
                    ws.update('A1:I2', [header_r1, STANDARD_HEADERS], value_input_option='USER_ENTERED')
                    invalidate_sheets_cache()
                    cleared_from.append("Google Sheets")
                    print(f"[Google Sheets] Cleared entries for {cart_tab}")
            except Exception:
                pass
        except Exception as ex:
            print(f"[Google Sheets Clear Cart Error] {ex}")

    return {
        "status": "success",
        "message": f"All data for trailer {cart_tab} cleared successfully.",
        "cart_id": cart_tab,
        "cleared_from": cleared_from
    }

def add_cart_row(cart_id: str, data: dict) -> dict:
    """Directly adds a single row by hand to a specific cart tab."""
    time_in = str(data.get("time_in") or "08:00 AM").strip() or "08:00 AM"
    time_out = str(data.get("time_out") or "09:00 AM").strip() or "09:00 AM"
    dur = data.get("task_total") or data.get("duration") or ""
    if time_in and time_out:
        dur = utils.calculate_time_duration(time_in, time_out)

    return save_submission({
        "source": "Manual Hand Input",
        "worker_name": data.get("name") or data.get("worker_name") or "",
        "date": data.get("date") or datetime.now().strftime("%m/%d/%y"),
        "rows": [{
            "task": data.get("task") or "General Work",
            "category": data.get("category") or "Misc.",
            "type": data.get("type") or "Build",
            "code": data.get("code") or "",
            "time_in": time_in,
            "time_out": time_out,
            "duration": dur or "01:00:00",
            "cart_id": cart_id
        }]
    })

def initialize_cart_with_mt_codes(cart_id: str) -> dict:
    """
    Formats the given food cart tab with all MT build codes organized by category.
    Sets up the worksheet in Google Sheets.
    """
    cart_tab = normalize_cart_tab(cart_id)
    codes_db = config.get_codes_db()
    mt_codes = codes_db.get("mt_codes", [])

    rows_to_seed = []
    current_cat = None
    for item in mt_codes:
        cat = item.get("category", "General")
        if cat != current_cat:
            current_cat = cat
            rows_to_seed.append([f"=== {cat.upper()} ===", "", "", "", "", "", "", "", ""])

        rows_to_seed.append([
            "",
            item.get("task", ""),
            cat,
            item.get("type", "Build"),
            item.get("code", ""),
            "",
            "",
            "",
            ""
        ])

    # Push to Google Sheets if connected
    try:
        gc = _get_gspread_client()
        sh = _open_google_spreadsheet(gc)
        try:
            ws = sh.worksheet(cart_tab)
            ws.clear()
        except Exception:
            ws = sh.add_worksheet(title=cart_tab, rows=500, cols=12)

        header_row1 = [f"Trailer Number: {cart_tab}", "", "", "", "", "", "", "Total Time:", "=SUM(I3:I500)"]
        all_values = [header_row1, STANDARD_HEADERS] + rows_to_seed
        ws.update('A1', all_values, value_input_option='USER_ENTERED')
        invalidate_sheets_cache()
    except Exception as e:
        print(f"[Init MT Codes Google Sheets Notice] {e}")

    return {
        "status": "success",
        "cart_id": cart_tab,
        "total_codes": len(mt_codes),
        "message": f"Successfully initialized {cart_tab} with {len(mt_codes)} MT build codes."
    }

def clear_all_timesheet_entries() -> dict:
    """
    Clears all timesheet entries across all cart tabs in Google Sheets and local audit log
    so Elijah can start fresh with production data.
    Automatically saves a timestamped backup before clearing.
    Preserves Row 1 (Trailer Number & Total Time formula) and Row 2 (Headers).
    """
    ensure_csv_file()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = config.EXPORTS_DIR
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_filename = f"afcr_timesheet_backup_{timestamp}.csv"
    backup_path = backup_dir / backup_filename

    # 1. Create safety backup of the CSV audit log
    if config.CSV_LOG_PATH.exists():
        shutil.copy2(config.CSV_LOG_PATH, backup_path)

    # 2. Reset afcr_timesheet_log.csv to empty headers
    with open(config.CSV_LOG_PATH, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADERS)

    # 3. Clear data rows in Google Sheets tabs (keeping Row 1 & 2 intact)
    cleared_tabs = []
    settings = config.get_settings()
    if settings.get("google_sheets_enabled", True) and (config.OAUTH_TOKEN_PATH.exists() or config.GOOGLE_CREDENTIALS_PATH.exists()):
        try:
            gc = _get_gspread_client()
            sh = _open_google_spreadsheet(gc, settings)
            for ws in sh.worksheets():
                tab_title = ws.title
                try:
                    # Keep Row 1 and Row 2 intact, clear everything below
                    total_rows = ws.row_count
                    if total_rows > 2:
                        header_row1 = [f"Trailer Number: {tab_title}", "", "", "", "", "", "", "Total Time:", "=SUM(I3:I500)"]
                        ws.clear()
                        ws.update('A1:I2', [header_row1, STANDARD_HEADERS], value_input_option='USER_ENTERED')
                        cleared_tabs.append(tab_title)
                except Exception as ex:
                    print(f"[Clear Tab Error {tab_title}] {ex}")
            invalidate_sheets_cache()
        except Exception as e:
            print(f"[Google Sheets Clear All Error] {e}")

    # 4. Safely clear local Excel workbook if it exists without crashing on lock
    if config.EXCEL_FC_WORKBOOK_PATH.exists():
        try:
            wb = openpyxl.load_workbook(config.EXCEL_FC_WORKBOOK_PATH)
            for sname in wb.sheetnames:
                ws_x = wb[sname]
                if ws_x.max_row > 2:
                    ws_x.delete_rows(3, ws_x.max_row - 2)
                ws_x.cell(1, 1, value=f"Trailer Number: {sname}")
                ws_x.cell(1, 8, value="Total Time:")
                ws_x.cell(1, 9, value="=SUM(I3:I500)")
            wb.save(config.EXCEL_FC_WORKBOOK_PATH)
        except Exception as e:
            print(f"[Local Excel Clear Notice - Ignored] {e}")

    return {
        "status": "success",
        "message": f"All timesheet entries cleared successfully. Fresh production state ready.",
        "backup_file": str(backup_path),
        "backup_name": backup_filename,
        "cleared_tabs": cleared_tabs
    }
