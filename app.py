import os
import sys
import time
import uuid
import json
import subprocess
import platform
import threading
import webbrowser
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for, session
from werkzeug.utils import secure_filename

import config
import utils
import ocr_engine
import storage
import updater
import app_logger

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024 * 1024  # 32MB max upload
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
app.secret_key = os.urandom(24)  # for session

@app.after_request
def add_no_cache_headers(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '-1'
    return response

OAUTH_SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive.file'
]

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'bmp', 'tiff', 'pdf'}

def is_allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def is_mobile_user_agent(ua_string: str) -> bool:
    if not ua_string:
        return False
    ua_lower = ua_string.lower()
    return any(device in ua_lower for device in ['mobile', 'android', 'iphone', 'ipad', 'ipod'])

@app.errorhandler(Exception)
def handle_unhandled_exception(err):
    """Logs unexpected backend exceptions with traceback for diagnostics."""
    import logging
    from werkzeug.exceptions import HTTPException
    if isinstance(err, HTTPException):
        return err
    logging.getLogger("afcr.app").exception("Unhandled server error on %s %s", request.method, request.path)
    if request.path.startswith("/api/"):
        return jsonify({"status": "error", "message": f"Server error: {str(err)}"}), 500
    return f"Internal server error: {err}", 500


_lifecycle_lock = threading.Lock()
_shutdown_timer = None


def _cancel_pending_shutdown():
    global _shutdown_timer
    with _lifecycle_lock:
        if _shutdown_timer is not None:
            _shutdown_timer.cancel()
            _shutdown_timer = None


def _schedule_graceful_shutdown(delay_secs: float = 4.0):
    """Schedules server exit after window close unless a reload/heartbeat cancels it."""
    global _shutdown_timer
    if os.environ.get("AFCR_MANAGED_BY_LAUNCHER") != "1":
        return
    with _lifecycle_lock:
        if _shutdown_timer is not None:
            _shutdown_timer.cancel()

        def _do_exit():
            print("[LIFECYCLE] No active window heartbeat after close; shutting down server.")
            os._exit(0)

        _shutdown_timer = threading.Timer(delay_secs, _do_exit)
        _shutdown_timer.daemon = True
        _shutdown_timer.start()


@app.route('/')
def index():
    return redirect(url_for('manager_dashboard'))

@app.route('/m')
@app.route('/mobile')
def mobile_scanner():
    """Redirect mobile visitors to manager desktop dashboard."""
    return redirect(url_for('manager_dashboard'))

@app.route('/manager')
def manager_dashboard():
    """Manager & Assistant Desktop Hub."""
    _cancel_pending_shutdown()
    local_ip = utils.get_local_ip()
    port = config.DEFAULT_PORT
    mobile_url = f"http://{local_ip}:{port}/manager"
    qr_code_data_url = utils.generate_qr_code_data_url(mobile_url)
    
    settings = config.get_settings()
    has_creds = config.GOOGLE_CREDENTIALS_PATH.exists()
    
    return render_template(
        'index.html',
        local_ip=local_ip,
        port=port,
        mobile_url=mobile_url,
        qr_code_data_url=qr_code_data_url,
        scans_folder=str(config.SCANS_DIR),
        google_sheets_enabled=settings.get("google_sheets_enabled", True),
        has_google_credentials=has_creds,
        google_sheet_title=settings.get("google_sheet_title", "FC TIMES_ FC121-130"),
        app_version=updater.get_current_version(),
        ai_engine_type=settings.get("ocr_engine_type", "cloud"),
        has_gemini_key=bool(settings.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY")),
        gemini_model=settings.get("gemini_model", config.DEFAULT_GEMINI_MODEL)
    )

@app.route('/api/app/version', methods=['GET'])
def api_app_version():
    """Returns the current installed application version."""
    return jsonify({"version": updater.get_current_version()})

@app.route('/api/app/check-update', methods=['GET'])
def api_check_update():
    """Checks for latest releases on GitHub."""
    info = updater.check_for_updates()
    return jsonify(info)

@app.route('/api/app/update', methods=['POST'])
def api_apply_update():
    """Applies update if running from repository."""
    res = updater.apply_update()
    return jsonify(res)

@app.route('/api/app/heartbeat', methods=['POST'])
def api_app_heartbeat():
    """Keeps managed server alive while a dashboard window is open."""
    _cancel_pending_shutdown()
    return jsonify({"status": "ok"})

@app.route('/api/app/window-closed', methods=['POST'])
def api_app_window_closed():
    """Triggered on window close; waits briefly in case the user merely reloaded."""
    _schedule_graceful_shutdown(delay_secs=4.0)
    return jsonify({"status": "scheduled"})

@app.route('/api/app/shutdown', methods=['POST'])
def api_app_shutdown():
    """Allows the launcher on localhost to stop the managed server cleanly."""
    if os.environ.get("AFCR_MANAGED_BY_LAUNCHER") != "1":
        return jsonify({"status": "ignored", "message": "Server not managed by launcher"}), 400
    if request.remote_addr not in ("127.0.0.1", "::1"):
        return jsonify({"status": "forbidden"}), 403

    def _exit_soon():
        time.sleep(0.15)
        os._exit(0)

    threading.Thread(target=_exit_soon, daemon=True).start()
    return jsonify({"status": "shutting_down"})

@app.route('/api/logs', methods=['GET'])
def api_get_logs():
    """Returns recent lines from the rotating afcr_app.log file."""
    level_filter = request.args.get("filter", "")
    try:
        limit = min(500, max(20, int(request.args.get("limit", 250))))
    except ValueError:
        limit = 250
    return jsonify({"status": "success", **app_logger.get_recent_logs(max_lines=limit, level_filter=level_filter)})

@app.route('/api/logs/clear', methods=['POST'])
def api_clear_logs():
    """Clears the active log file."""
    ok = app_logger.clear_logs()
    if ok:
        print("[LOGS] Log file cleared from dashboard.")
        return jsonify({"status": "success"})
    return jsonify({"status": "error", "message": "Could not clear log file"}), 500

_current_scan_progress = {
    "active": False,
    "total_pages": 1,
    "current_page": 0,
    "percent": 0,
    "message": "",
    "phase": "idle"
}

@app.route('/api/scan/progress', methods=['GET'])
def api_scan_progress():
    return jsonify(_current_scan_progress)

def _build_flagged_page_result(page_num: int, reason: str, context: dict = None, empty_fallback: bool = False) -> dict:
    """Builds a non-fatal placeholder OCR result so the manager can verify the page side-by-side."""
    ctx = context or {}
    short_reason = str(reason or "OCR could not read this page cleanly").strip()[:160]
    task_label = (
        f"Check Page {page_num} manually (fallback found 0 rows)"
        if empty_fallback
        else f"Manual entry needed for Page {page_num}"
    )
    return {
        "status": "success",
        "worker_name": ctx.get("worker_name", ""),
        "date": ctx.get("date", ""),
        "cart_id": ctx.get("cart_id", ""),
        "rows": [{
            "task": task_label,
            "code": "",
            "category": "Misc.",
            "type": "Build",
            "date": ctx.get("date", ""),
            "time_in": "",
            "time_out": "",
            "duration": "0:00:00",
            "cart_id": ctx.get("cart_id", ""),
            "is_partial": True,
            "page": page_num,
            "review_reason": short_reason,
            "status": "needs_review",
        }],
        "blank_rows": [],
        "raw_text": f"[Flagged for manual review on Page {page_num}] {short_reason}",
        "checkbox_count": 0,
        "engine": "Manual Review Needed",
        "cloud_warning": short_reason,
        "page_flagged": True,
    }


def _json_body() -> dict:
    """Safely parses JSON request body without raising BadRequest on malformed payloads."""
    body = request.get_json(silent=True)
    return body if isinstance(body, dict) else {}


def _finalize_single_page_scan_result(ocr_result: dict, image_name: str) -> dict:
    """Runs post-OCR validation and populates canonical single-page modal metadata."""
    rows = ocr_result.get("rows")
    if not isinstance(rows, list):
        rows = []
        ocr_result["rows"] = rows
    ocr_engine.flag_suspicious_rows(rows)
    image_url = f"/api/image/{image_name}"
    ocr_result["image_name"] = image_name
    ocr_result["image_url"] = image_url
    ocr_result["page_urls"] = [image_url]
    ocr_result["total_pages"] = 1
    ocr_result["partial_count"] = sum(1 for r in rows if isinstance(r, dict) and r.get("is_partial"))
    if ocr_result.get("page_flagged") or ocr_result["partial_count"] > 0:
        ocr_result["flagged_pages"] = [{
            "page": 1,
            "reason": ocr_result.get("cloud_warning") or "Partial or incomplete fields detected",
        }]
    else:
        ocr_result["flagged_pages"] = []
    return ocr_result


def _safe_ocr_page(page_num: int, path_str: str, context: dict) -> dict:
    """Runs OCR on one page and converts unexpected errors into a flagged review row."""
    import logging
    try:
        res = ocr_engine.process_document_ocr(path_str, context=context)
        if not isinstance(res, dict) or res.get("status") != "success":
            err_msg = (res or {}).get("message", "Unknown OCR failure") if isinstance(res, dict) else "Invalid OCR result"
            return _build_flagged_page_result(page_num, err_msg, context=context)
        # If cloud vision errored and local fallback returned 0 rows, flag the page for manual check
        if res.get("cloud_warning") and not res.get("rows"):
            flagged = _build_flagged_page_result(
                page_num,
                res["cloud_warning"],
                context=context,
                empty_fallback=True,
            )
            flagged["raw_text"] = res.get("raw_text") or flagged["raw_text"]
            flagged["engine"] = res.get("engine") or flagged["engine"]
            return flagged
        return res
    except Exception as exc:
        logging.getLogger("afcr.app").exception("OCR failed on page %s (%s)", page_num, path_str)
        return _build_flagged_page_result(page_num, str(exc), context=context)


@app.route('/api/scan', methods=['POST'])
def api_scan():
    """
    Receives an uploaded file (image or PDF), runs preprocessing & OCR,
    and returns recognized fields & multi-row task entries.
    """
    global _current_scan_progress
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file uploaded"}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({"status": "error", "message": "Empty file name"}), 400
        
    if not is_allowed_file(file.filename):
        return jsonify({"status": "error", "message": "Unsupported file format. Please upload JPG, PNG, or PDF."}), 400
        
    _current_scan_progress = {
        "active": True,
        "total_pages": 1,
        "current_page": 0,
        "percent": 5,
        "message": "Uploading file...",
        "phase": "upload"
    }

    ext = file.filename.rsplit('.', 1)[1].lower()
    timestamp_prefix = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = f"{timestamp_prefix}_{uuid.uuid4().hex[:6]}.{ext}"
    config.IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    saved_path = config.IMAGES_DIR / safe_name
    file.save(saved_path)
    
    processing_image_path = str(saved_path)
    if ext == 'pdf':
        try:
            _current_scan_progress["message"] = "Rendering PDF pages..."
            _current_scan_progress["percent"] = 8
            rendered_pages = utils.convert_pdf_to_images(str(saved_path), config.IMAGES_DIR)
            if not rendered_pages:
                _current_scan_progress["active"] = False
                return jsonify({"status": "error", "message": "Failed to render PDF pages"}), 500
            
            total_pages = len(rendered_pages)
            _current_scan_progress["total_pages"] = total_pages
            _current_scan_progress["percent"] = 10
            _current_scan_progress["message"] = f"Extracted {total_pages} pages. Starting neural OCR..."

            all_rows = []
            all_blank_codes = []
            page_urls = [f"/api/image/{Path(p).name}" for p in rendered_pages]
            worker_name = ""
            cart_id = ""
            date_val = ""
            raw_text_parts = []
            scan_context = {"worker_name": "", "cart_id": "", "date": ""}
            scan_start_time = time.time()
            page_durations = []
            cloud_warnings = []
            flagged_pages = []
            last_engine_name = "Cloud Vision"

            def _update_page_progress(completed_count: int, message: str):
                elapsed_now = int(time.time() - scan_start_time)
                avg_speed = (sum(page_durations) / len(page_durations)) if page_durations else 8.0
                pages_remaining = max(0, total_pages - completed_count)
                real_eta = max(1, int(avg_speed * pages_remaining)) if pages_remaining else 0
                pct = int(10 + (85 * completed_count / total_pages))
                _current_scan_progress.update({
                    "current_page": min(total_pages, completed_count + (1 if completed_count < total_pages else 0)),
                    "total_pages": total_pages,
                    "percent": pct,
                    "message": message,
                    "eta_secs": real_eta,
                    "elapsed_secs": elapsed_now,
                    "active_worker": scan_context.get("worker_name", ""),
                    "active_cart": scan_context.get("cart_id", ""),
                })

            page_results = {}

            # Process page 1 first so worker/cart/date context propagates to remaining pages.
            p1_start = time.time()
            _update_page_progress(0, f"Analyzing Page 1 of {total_pages}...")
            page_results[1] = _safe_ocr_page(1, rendered_pages[0], scan_context)
            page_durations.append(time.time() - p1_start)
            completed_pages = 1
            _update_page_progress(completed_pages, f"Completed Page 1 of {total_pages}")

            # Process remaining pages concurrently (bounded to avoid Gemini burst limits).
            if total_pages > 1:
                base_ctx = dict(scan_context)
                _update_page_progress(
                    completed_pages,
                    f"Analyzing Pages 2-{total_pages} of {total_pages}...",
                )

                def _ocr_page(page_num: int, path_str: str):
                    t0 = time.time()
                    res = _safe_ocr_page(page_num, path_str, dict(base_ctx))
                    return page_num, res, time.time() - t0

                with ThreadPoolExecutor(max_workers=min(2, total_pages - 1)) as pool:
                    futures = [
                        pool.submit(_ocr_page, p_idx, p_path)
                        for p_idx, p_path in enumerate(rendered_pages[1:], start=2)
                    ]
                    for fut in as_completed(futures):
                        p_idx, p_res, dur = fut.result()
                        page_results[p_idx] = p_res
                        page_durations.append(dur)
                        completed_pages += 1
                        _update_page_progress(completed_pages, f"Completed {completed_pages} of {total_pages} pages")

            for p_idx in range(1, total_pages + 1):
                p_res = page_results[p_idx]
                p_engine = p_res.get("engine") or ""
                if p_engine and not p_res.get("page_flagged"):
                    if "Fallback" not in last_engine_name or "Fallback" in p_engine:
                        last_engine_name = p_engine
                if p_res.get("cloud_warning"):
                    cloud_warnings.append(f"Page {p_idx}: {p_res['cloud_warning']}")
                if p_res.get("page_flagged") or any(r.get("is_partial") for r in p_res.get("rows", [])):
                    flagged_pages.append({
                        "page": p_idx,
                        "reason": p_res.get("cloud_warning") or "Partial or incomplete fields detected",
                    })

                if not worker_name and p_res.get("worker_name"):
                    worker_name = p_res["worker_name"]
                if not cart_id and p_res.get("cart_id"):
                    cart_id = p_res["cart_id"]
                if not date_val and p_res.get("date"):
                    date_val = p_res["date"]

                if p_res.get("raw_text"):
                    raw_text_parts.append(f"--- Page {p_idx} ---\n{p_res['raw_text']}")

                for r in p_res.get("rows", []):
                    r["page"] = p_idx
                    all_rows.append(r)

                for b in p_res.get("blank_rows", []):
                    b["page"] = p_idx
                    all_blank_codes.append(b)

            if not cart_id:
                cart_id = scan_context.get("cart_id", "")
            if not worker_name:
                worker_name = scan_context.get("worker_name", "")
            if not date_val:
                date_val = scan_context.get("date") or datetime.now().strftime("%m/%d/%y")

            # Propagate cart_id to rows that didn't have one if cart_id was found
            if cart_id:
                for r in all_rows:
                    if not r.get("cart_id"):
                        r["cart_id"] = cart_id

            # Auto-detect Food Cart number and see if we need to add a new food cart tab
            is_new_cart = False
            if cart_id:
                norm_cart = storage.normalize_cart_tab(cart_id)
                cur_tabs = config.get_cart_tabs()
                if norm_cart not in cur_tabs:
                    cur_tabs.append(norm_cart)
                    config.save_cart_tabs(cur_tabs)
                    is_new_cart = True

            page_checkbox_total = sum(int(page_results[p].get("checkbox_count") or 0) for p in range(1, total_pages + 1))
            ocr_engine.flag_suspicious_rows(all_rows)
            flagged_pages_map = {fp["page"]: fp for fp in flagged_pages}
            for r in all_rows:
                if r.get("is_partial"):
                    rp = int(r.get("page") or 1)
                    if rp not in flagged_pages_map:
                        flagged_pages_map[rp] = {
                            "page": rp,
                            "reason": r.get("review_reason") or "Needs manual review",
                        }
            flagged_pages = [flagged_pages_map[k] for k in sorted(flagged_pages_map)]

            partial_count = sum(1 for r in all_rows if r.get("is_partial"))

            first_page_name = Path(rendered_pages[0]).name
            ocr_result = {
                "status": "success",
                "worker_name": worker_name,
                "date": date_val,
                "cart_id": cart_id,
                "rows": all_rows,
                "blank_rows": all_blank_codes,
                "total_pages": len(rendered_pages),
                "page_urls": page_urls,
                "image_name": first_page_name,
                "image_url": f"/api/image/{first_page_name}",
                "raw_text": "\n\n".join(raw_text_parts),
                "checkbox_count": page_checkbox_total,
                "is_multi_page": True,
                "is_new_cart": is_new_cart,
                "partial_count": partial_count,
                "flagged_pages": flagged_pages,
                "engine": last_engine_name,
                "cloud_warning": cloud_warnings[0] if cloud_warnings else "",
                "fields": {
                    "worker_name": worker_name,
                    "date": date_val,
                    "cart_id": cart_id,
                    "raw_text": "\n\n".join(raw_text_parts)
                }
            }

            _current_scan_progress["percent"] = 100
            _current_scan_progress["message"] = "Verification complete!"
            _current_scan_progress["active"] = False

            print(f"\n[MULTI-PAGE OCR SCAN COMPLETED] Pages: {len(rendered_pages)}")
            print(f"  Worker: {worker_name} | Cart: {cart_id} | Total Rows: {len(all_rows)} | Flagged Pages: {len(flagged_pages)}")
            return jsonify(ocr_result)
        except Exception as e:
            import logging
            logging.getLogger("afcr.app").exception("Could not process multi-page PDF")
            _current_scan_progress["active"] = False
            return jsonify({"status": "error", "message": f"Could not process multi-page PDF: {str(e)}"}), 500
            
    _current_scan_progress["total_pages"] = 1
    _current_scan_progress["current_page"] = 1
    _current_scan_progress["percent"] = 25
    _current_scan_progress["message"] = "Analyzing timesheet (Perspective warp & handwriting OCR)..."

    ocr_result = _finalize_single_page_scan_result(_safe_ocr_page(1, processing_image_path, {}), safe_name)

    _current_scan_progress["percent"] = 100
    _current_scan_progress["message"] = "Verification complete!"
    _current_scan_progress["active"] = False

    print(f"\n[OCR SCAN COMPLETED] File: {safe_name}")
    print(f"  Worker: {ocr_result.get('worker_name')} | Date: {ocr_result.get('date')}")
    print(f"  Rows Extracted: {len(ocr_result.get('rows', []))}")

    return jsonify(ocr_result)

@app.route('/api/test-scan', methods=['POST'])
def api_test_scan():
    """Generates and processes sample timesheet from actual 10/07/26 data."""
    import test_pipeline
    sample_file = config.IMAGES_DIR / "sample_test_timesheet.png"
    test_pipeline.create_sample_timesheet_image(sample_file)
    ocr_result = _finalize_single_page_scan_result(
        _safe_ocr_page(1, str(sample_file), {}),
        "sample_test_timesheet.png",
    )
    return jsonify(ocr_result)

@app.route('/api/test-scan-mt', methods=['POST'])
def api_test_scan_mt():
    """Generates and processes sample MT form timesheet (Frame Page 1)."""
    sample_file = config.IMAGES_DIR / "sample_mt_page1.png"
    from PIL import Image
    test_img_path = config.BASE_DIR / "test_mt_p1.png"
    if not test_img_path.exists():
        return jsonify({"status": "error", "message": "Sample MT form image (test_mt_p1.png) not found."}), 404
    with Image.open(test_img_path) as img:
        img.save(sample_file)

    ocr_result = _finalize_single_page_scan_result(
        _safe_ocr_page(1, str(sample_file), {}),
        "sample_mt_page1.png",
    )
    return jsonify(ocr_result)

@app.route('/api/cart/<cart_id>/init-mt', methods=['POST'])
def api_init_cart_mt(cart_id):
    """Initializes the cart spreadsheet tab with all 96 MT build codes organized by category."""
    try:
        res = storage.initialize_cart_with_mt_codes(cart_id)
        return jsonify(res)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/submit', methods=['POST'])
def api_submit():
    """
    Saves verified multi-row timesheet entries into the multi-tab Excel
    workbook and synchronizes to Google Sheets.
    """
    data = _json_body()
    if not data:
        return jsonify({"status": "error", "message": "Missing submission data"}), 400
        
    try:
        res = storage.save_submission(data)
        return jsonify(res)
    except Exception as e:
        return jsonify({"status": "error", "message": f"Failed to save timesheet: {str(e)}"}), 500

@app.route('/api/cart/<cart_id>', methods=['GET'])
def api_get_cart(cart_id):
    """Returns row details and total logged time for a specific food cart tab."""
    try:
        data = storage.get_cart_data(cart_id)
        return jsonify({"status": "success", "cart": data})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/cart/<cart_id>/row/<int:row_idx>', methods=['PUT', 'POST'])
def api_update_cart_row(cart_id, row_idx):
    """Updates an existing entry by hand in Excel and syncs with Google Sheets."""
    data = _json_body()
    try:
        res = storage.update_cart_row(cart_id, row_idx, data)
        return jsonify(res)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/cart/<cart_id>/row/<int:row_idx>', methods=['DELETE', 'POST'])
def api_delete_cart_row(cart_id, row_idx):
    """Deletes an incorrect or duplicate entry by hand from Excel, CSV, and Google Sheets."""
    row_data = request.get_json(silent=True) or {}
    try:
        res = storage.delete_cart_row(cart_id, row_idx, row_data=row_data)
        return jsonify(res)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/cart/<cart_id>/clear', methods=['POST', 'DELETE'])
def api_clear_cart_tab(cart_id):
    """Clears all logged task entries from a specific cart selection."""
    try:
        res = storage.clear_cart_tab(cart_id)
        return jsonify(res)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/cart/<cart_id>/row', methods=['POST'])
def api_add_cart_row(cart_id):
    """Adds a single entry by hand directly to a cart tab."""
    data = _json_body()
    try:
        res = storage.add_cart_row(cart_id, data)
        return jsonify(res)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/carts/summary', methods=['GET'])
def api_get_carts_summary():
    """Returns overview of all food cart tabs (counts, total time)."""
    try:
        summaries = storage.get_all_cart_summaries()
        return jsonify({"status": "success", "carts": summaries})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/history', methods=['GET'])
def api_history():
    """Returns recent submission history."""
    history = storage.get_recent_history(50)
    return jsonify({"status": "success", "history": history})

@app.route('/api/submission/<submission_id>', methods=['DELETE', 'POST'])
def api_delete_submission(submission_id):
    """Deletes a submission from log."""
    try:
        success = storage.delete_submission(submission_id)
        if success:
            return jsonify({"status": "success", "message": f"Submission {submission_id} deleted."})
        return jsonify({"status": "error", "message": "Submission not found."}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/google-sheets/status', methods=['GET'])
def api_google_sheets_status():
    """Checks Google Sheets connectivity and reports which auth method is active."""
    settings = config.get_settings()
    has_oauth = config.OAUTH_TOKEN_PATH.exists()
    has_service = config.GOOGLE_CREDENTIALS_PATH.exists()
    has_client_secrets = config.OAUTH_CLIENT_SECRETS_PATH.exists()
    status = storage.test_google_sheets_connection()
    status["settings"] = settings
    status["auth_method"] = "oauth" if has_oauth else ("service_account" if has_service else "none")
    status["has_oauth_token"] = has_oauth
    status["has_service_account"] = has_service
    status["has_client_secrets"] = has_client_secrets
    return jsonify(status)

@app.route('/api/google-sheets/sync-all', methods=['POST'])
def api_sync_all_google_sheets():
    """Syncs all cart tabs from Excel to Google Sheets."""
    res = storage.sync_all_tabs_to_google_sheets()
    return jsonify(res)

@app.route('/api/google-sheets/settings', methods=['GET', 'POST'])
def api_google_sheets_settings():
    """Get or update Google Sheets settings."""
    if request.method == 'POST':
        payload = _json_body()
        updated = config.save_settings(payload)
        storage.invalidate_sheets_cache(clear_client=True)
        return jsonify({"status": "success", "settings": updated})
    return jsonify({"status": "success", "settings": config.get_settings()})

@app.route('/api/ai/settings', methods=['GET', 'POST'])
def api_ai_settings():
    """Get or update AI Vision OCR settings."""
    settings = config.get_settings()
    if request.method == 'POST':
        payload = _json_body()
        update_data = {}
        if 'ocr_engine_type' in payload:
            update_data['ocr_engine_type'] = payload['ocr_engine_type']
        api_key_in = str(payload.get('gemini_api_key') or '').strip()
        if api_key_in:
            update_data['gemini_api_key'] = api_key_in
        if 'gemini_model' in payload:
            update_data['gemini_model'] = payload['gemini_model']
        
        updated = config.save_settings(update_data)
        settings = updated

    raw_key = settings.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")
    masked_key = ""
    if raw_key:
        masked_key = raw_key[:6] + "..." + raw_key[-4:] if len(raw_key) > 10 else "***"

    return jsonify({
        "status": "success",
        "ocr_engine_type": settings.get("ocr_engine_type", "cloud"),
        "gemini_api_key_set": bool(raw_key),
        "gemini_api_key_masked": masked_key,
        "gemini_model": settings.get("gemini_model", config.DEFAULT_GEMINI_MODEL)
    })

@app.route('/api/ai/test-key', methods=['POST'])
def api_ai_test_key():
    """Validates Gemini API Key by making a lightweight test call."""
    import requests
    payload = _json_body()
    key = str(payload.get("gemini_api_key") or "").strip() or str(config.get_settings().get("gemini_api_key") or "").strip() or os.environ.get("GEMINI_API_KEY", "")
    model = str(payload.get("gemini_model") or "").strip() or config.get_settings().get("gemini_model") or config.DEFAULT_GEMINI_MODEL

    if not key:
        return jsonify({"status": "error", "message": "No API Key provided to test."}), 400

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    req_body = {
        "contents": [{"parts": [{"text": "Say 'OK'"}]}]
    }
    if "gemini-3" in model:
        req_body["generationConfig"] = {"thinkingConfig": {"thinkingLevel": "LOW"}}
    try:
        resp = requests.post(url, json=req_body, timeout=25)
        if resp.status_code == 200:
            return jsonify({
                "status": "success",
                "message": f"Connection verified successfully! ({model} is active and ready)."
            })
        else:
            try:
                err_data = resp.json()
                err_obj = err_data.get("error") if isinstance(err_data, dict) else None
                msg = (err_obj.get("message") if isinstance(err_obj, dict) else None) or resp.text
            except Exception:
                msg = resp.text
            return jsonify({"status": "error", "message": f"API Error (HTTP {resp.status_code}): {msg}"}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": f"Connection error: {str(e)}"}), 500

@app.route('/api/google-sheets/upload-credentials', methods=['POST'])
def api_upload_credentials():
    """Uploads service account google_credentials.json."""
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file uploaded"}), 400
    file = request.files['file']
    if not file.filename.endswith('.json'):
        return jsonify({"status": "error", "message": "Must be a JSON file"}), 400
    try:
        file.save(config.GOOGLE_CREDENTIALS_PATH)
        storage.invalidate_sheets_cache(clear_client=True)
        return jsonify({"status": "success", "message": "google_credentials.json saved successfully."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/google-sheets/upload-client-secrets', methods=['POST'])
def api_upload_client_secrets():
    """Uploads OAuth client_secrets.json for the Sign in with Google flow."""
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file uploaded"}), 400
    file = request.files['file']
    if not file.filename.endswith('.json'):
        return jsonify({"status": "error", "message": "Must be a JSON file"}), 400
    try:
        content = file.read()
        data = json.loads(content)
        if 'installed' not in data and 'web' not in data:
            return jsonify({"status": "error", "message": "This doesn't look like an OAuth client secrets file. Make sure you downloaded the 'Desktop App' credentials."}), 400
        config.OAUTH_CLIENT_SECRETS_PATH.write_bytes(content)
        return jsonify({"status": "success", "message": "Client secrets uploaded! You can now click Sign in with Google."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/google-sheets/oauth-start', methods=['POST'])
def api_oauth_start():
    """Launches the local OAuth flow. Opens the browser for the user to sign in."""
    if not config.OAUTH_CLIENT_SECRETS_PATH.exists():
        return jsonify({"status": "error", "message": "No OAuth client secrets file found. Upload your client_secrets.json first."}), 400
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        flow = InstalledAppFlow.from_client_secrets_file(
            str(config.OAUTH_CLIENT_SECRETS_PATH), OAUTH_SCOPES
        )
        # Run local server flow in background thread so Flask doesn't block
        def run_flow():
            try:
                creds = flow.run_local_server(port=0, open_browser=True)
                token_data = {
                    "token": creds.token,
                    "refresh_token": creds.refresh_token,
                    "token_uri": creds.token_uri,
                    "client_id": creds.client_id,
                    "client_secret": creds.client_secret,
                    "scopes": list(creds.scopes) if creds.scopes else OAUTH_SCOPES
                }
                config.OAUTH_TOKEN_PATH.write_text(json.dumps(token_data, indent=2), encoding='utf-8')
                storage.invalidate_sheets_cache(clear_client=True)
                print("[OAuth] Token saved successfully.")
            except Exception as ex:
                print(f"[OAuth Error] {ex}")
        t = threading.Thread(target=run_flow, daemon=True)
        t.start()
        return jsonify({"status": "pending", "message": "Browser should open for Google sign-in. Return here once you've signed in."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/google-sheets/oauth-status', methods=['GET'])
def api_oauth_status():
    """Polls whether an OAuth token has been successfully saved."""
    if config.OAUTH_TOKEN_PATH.exists():
        return jsonify({"status": "connected", "message": "Google account connected!"})
    return jsonify({"status": "pending", "message": "Waiting for sign-in..."})

@app.route('/api/google-sheets/oauth-disconnect', methods=['POST'])
def api_oauth_disconnect():
    """Removes saved OAuth token, disconnecting from Google."""
    if config.OAUTH_TOKEN_PATH.exists():
        config.OAUTH_TOKEN_PATH.unlink()
    storage.invalidate_sheets_cache(clear_client=True)
    return jsonify({"status": "success", "message": "Disconnected from Google."})

@app.route('/api/image/<filename>')
def get_image(filename):
    """Serves scanned document images from Desktop/AFCR_Scans/Images/."""
    file_path = config.IMAGES_DIR / secure_filename(filename)
    if not file_path.exists():
        return jsonify({"error": "File not found"}), 404
    return send_file(file_path)

@app.route('/api/export/excel')
def export_excel():
    """Generate and download an up-to-date FC TIMES Excel workbook."""
    export_path = storage.export_live_excel_workbook()
    return send_file(
        export_path,
        as_attachment=True,
        download_name="FC TIMES_ FC121-130.xlsx"
    )

@app.route('/api/export/csv')
def export_csv():
    """Download the current CSV log."""
    storage.ensure_csv_file()
    return send_file(
        config.CSV_LOG_PATH,
        as_attachment=True,
        download_name="afcr_timesheet_log.csv"
    )

@app.route('/api/open-folder', methods=['POST'])
def open_folder():
    """Opens the AFCR_Scans folder on Windows Desktop."""
    try:
        config.SCANS_DIR.mkdir(parents=True, exist_ok=True)
        folder_path = os.path.normpath(str(config.SCANS_DIR))
        system = platform.system()
        if system == "Windows":
            try:
                os.startfile(folder_path)
            except Exception:
                subprocess.Popen(['explorer', folder_path])
        elif system == "Darwin":
            subprocess.run(["open", folder_path])
        else:
            subprocess.run(["xdg-open", folder_path])
        return jsonify({"status": "success", "message": "Folder opened", "folder": folder_path})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/codes')
def get_codes():
    """Returns MT and RT codes database."""
    return jsonify(config.get_codes_db())

@app.route('/api/workers', methods=['GET', 'POST', 'DELETE'])
def api_workers():
    """Manages the AFCR worker roster dynamically without code changes."""
    if request.method == 'POST':
        data = _json_body()
        new_name = str(data.get("name") or "").strip()
        workers = config.get_worker_roster()
        if new_name:
            if new_name not in workers:
                workers.append(new_name)
                config.save_worker_roster(workers)
                return jsonify({"status": "success", "message": f"Added {new_name} to worker roster", "workers": workers})
            return jsonify({"status": "success", "message": f"{new_name} is already in the worker roster", "workers": workers})
        elif "roster" in data and isinstance(data["roster"], list):
            saved = config.save_worker_roster(data["roster"])
            return jsonify({"status": "success", "message": "Updated worker roster", "workers": saved})
        return jsonify({"status": "error", "message": "Invalid worker name"}), 400

    elif request.method == 'DELETE':
        data = _json_body()
        name_to_del = str(data.get("name") or "").strip()
        workers = config.get_worker_roster()
        if name_to_del in workers:
            workers = [w for w in workers if w.lower() != name_to_del.lower()]
            config.save_worker_roster(workers)
            return jsonify({"status": "success", "message": f"Removed {name_to_del} from roster", "workers": workers})
        return jsonify({"status": "error", "message": "Worker not found in roster"}), 404

    return jsonify({"status": "success", "workers": config.get_worker_roster()})

@app.route('/api/carts/tabs', methods=['GET', 'POST', 'DELETE'])
def api_cart_tabs():
    """Manages food cart / trailer tabs dynamically across Excel, Google Sheets, and UI."""
    if request.method == 'POST':
        data = _json_body()
        raw_tab = str(data.get("cart_id") or data.get("tab_name") or "").strip()
        if not raw_tab:
            return jsonify({"status": "error", "message": "Cart ID / trailer name required"}), 400
        
        norm_tab = storage.normalize_cart_tab(raw_tab)
        cur_tabs = config.get_cart_tabs()
        if norm_tab not in cur_tabs:
            cur_tabs.append(norm_tab)
            config.save_cart_tabs(cur_tabs)

        # Initialize tab in Excel workbook
        storage.ensure_workbook()
        import openpyxl
        wb = openpyxl.load_workbook(config.EXCEL_FC_WORKBOOK_PATH)
        if norm_tab not in wb.sheetnames:
            storage.init_cart_worksheet(wb, norm_tab)
            wb.save(config.EXCEL_FC_WORKBOOK_PATH)

        # Sync tab to Google Sheets if enabled
        if config.get_settings().get("google_sheets_enabled", True):
            try:
                storage.sync_tab_to_google_sheets(norm_tab)
            except Exception:
                pass

        return jsonify({
            "status": "success",
            "message": f"Trailer tab {norm_tab} created and synced",
            "cart_id": norm_tab,
            "cart_tabs": config.get_cart_tabs()
        })

    elif request.method == 'DELETE':
        data = _json_body()
        raw_tab = str(data.get("cart_id") or "").strip()
        norm_tab = storage.normalize_cart_tab(raw_tab)
        cur_tabs = config.get_cart_tabs()
        if norm_tab in cur_tabs:
            cur_tabs = [t for t in cur_tabs if t != norm_tab]
            config.save_cart_tabs(cur_tabs)
            return jsonify({"status": "success", "message": f"Removed {norm_tab}", "cart_tabs": cur_tabs})
        return jsonify({"status": "error", "message": "Cart tab not found"}), 404

    return jsonify({"status": "success", "cart_tabs": config.get_cart_tabs()})

@app.route('/api/admin/clear-entries', methods=['POST'])
def api_clear_entries():
    """Clears all timesheet entries across all cart tabs to start fresh."""
    try:
        res = storage.clear_all_timesheet_entries()
        return jsonify(res)
    except Exception as e:
        return jsonify({"status": "error", "message": f"Failed to clear entries: {str(e)}"}), 500

@app.route('/api/feedback', methods=['POST'])
def api_feedback():
    """Saves feedback or work notes from Elijah/workers to a persistent file."""
    data = _json_body()
    author = str(data.get("author") or "Elijah").strip() or "Elijah"
    message = str(data.get("message") or "").strip()
    if not message:
        return jsonify({"status": "error", "message": "Feedback message cannot be empty"}), 400

    feedback_file = config.SCANS_DIR / "feedback_notes.txt"
    timestamp = datetime.now().strftime("%Y-%m-%d %I:%M %p")
    entry = f"[{timestamp}] From: {author}\n{message}\n{'-' * 40}\n"

    try:
        config.SCANS_DIR.mkdir(parents=True, exist_ok=True)
        with open(feedback_file, "a", encoding="utf-8") as f:
            f.write(entry)
        return jsonify({"status": "success", "message": "Feedback note saved for Dale!"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


if __name__ == '__main__':
    app_logger.setup_logging(component="app")
    local_ip = utils.get_local_ip()
    port = config.DEFAULT_PORT
    print("=" * 60)
    print("  AFFORDABLE FOOD CART RENTALS (AFCR)")
    print("  Timesheet Automation & Google Sheets Sync Server")
    print("=" * 60)
    print(f"  * Manager Hub:        http://localhost:{port}/manager")
    print(f"  * Scans Directory:    {config.SCANS_DIR}")
    print(f"  * Log File:           {app_logger.LOG_FILE}")
    print("=" * 60)

    app.run(host=config.DEFAULT_HOST, port=port, debug=False, use_reloader=False)
