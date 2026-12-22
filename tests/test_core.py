"""
Isolated unit tests for AFCR Timesheet Automation.
Mocks Google Sheets and uses temporary directories so live Desktop/AFCR_Scans
and live spreadsheets are never modified.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import app as flask_app
import app_logger
import config
import launcher
import ocr_engine
import storage
import utils


class TestTimeHelpers(unittest.TestCase):
    def test_duration_basic_and_rollover(self):
        self.assertEqual(utils.calculate_time_duration("08:00 AM", "10:45 AM"), "2:45:00")
        self.assertEqual(utils.calculate_time_duration("11:30", "2:30"), "3:00:00")
        self.assertEqual(utils.calculate_time_duration("08:00 AM", "08:00 AM"), "0:00:00")
        self.assertIsNone(utils.parse_time_minutes("25:00"))
        self.assertIsNone(utils.parse_time_minutes("12:75"))
        self.assertIsNone(utils.parse_time_minutes("AM"))

    def test_ocr_engine_delegates_to_utils(self):
        self.assertEqual(
            ocr_engine.calculate_time_duration("07:30 AM", "12:00 PM"),
            utils.calculate_time_duration("07:30 AM", "12:00 PM"),
        )
        self.assertEqual(ocr_engine.parse_time_minutes("1:30 PM"), 13 * 60 + 30)

    def test_gemini_ocr_handles_null_json_fields(self):
        from PIL import Image
        fake_payload = {
            "candidates": [{
                "content": {
                    "parts": [{
                        "text": json.dumps({
                            "worker_name": None,
                            "date": None,
                            "cart_id": None,
                            "page_info": None,
                            "rows": [{
                                "code": "S15",
                                "line": None,
                                "task": "Install roof caps",
                                "category": "Shell",
                                "type": None,
                                "date": "10/30",
                                "time_in": "12:30",
                                "time_out": None,
                                "duration": None,
                                "cart_id": None,
                                "is_partial": True,
                                "review_reason": None,
                            }],
                        })
                    }]
                }
            }]
        }
        fake_resp = mock.MagicMock(status_code=200)
        fake_resp.json.return_value = fake_payload

        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = Path(tmpdir) / "page4.png"
            Image.new("RGB", (100, 100), "white").save(img_path)
            with mock.patch("ocr_engine.requests.post", return_value=fake_resp):
                res = ocr_engine.process_gemini_vision_ocr(
                    str(img_path),
                    api_key="test-key",
                    context={"worker_name": "Francisco", "cart_id": "FC129", "date": "10/27"},
                )
        self.assertEqual(res["status"], "success")
        self.assertEqual(len(res["rows"]), 1)
        self.assertEqual(res["rows"][0]["code"], "S15")
        self.assertTrue(res["rows"][0]["is_partial"])
        self.assertEqual(res["rows"][0]["time_in"], "12:30 PM")
        self.assertEqual(res["rows"][0]["time_out"], "")
        self.assertEqual(res["rows"][0]["review_reason"], "Missing Time Out")

    def test_flag_suspicious_rows_catches_overlaps_and_inversions(self):
        rows = [
            {"code": "S6", "date": "10/29", "cart_id": "FC129", "time_in": "07:30 AM", "time_out": "09:30 AM", "is_partial": False},
            {"code": "S8", "date": "10/29", "cart_id": "FC129", "time_in": "08:30 AM", "time_out": "01:00 PM", "is_partial": False},
            {"code": "S11", "date": "10/29", "cart_id": "FC129", "time_in": "01:00 PM", "time_out": "02:00 PM", "is_partial": False},
            {"code": "F9", "date": "10/30", "cart_id": "FC129", "time_in": "02:00 PM", "time_out": "01:00 PM", "is_partial": False},
        ]
        ocr_engine.flag_suspicious_rows(rows)
        self.assertTrue(rows[0]["is_partial"])
        self.assertIn("Overlaps S8", rows[0]["review_reason"])
        self.assertTrue(rows[1]["is_partial"])
        self.assertIn("Overlaps S6", rows[1]["review_reason"])
        self.assertNotIn("Overlaps S11", rows[1]["review_reason"])
        self.assertFalse(rows[2]["is_partial"])
        self.assertTrue(rows[3]["is_partial"])
        self.assertIn("earlier", rows[3]["review_reason"])

    def test_gemini_retry_and_fallback_visibility(self):
        from PIL import Image
        ok_resp = mock.MagicMock(status_code=200)
        ok_resp.json.return_value = {
            "candidates": [{"content": {"parts": [{"text": json.dumps({"rows": []})}]}}]
        }
        err_503 = mock.MagicMock(status_code=503, text="high demand")

        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = Path(tmpdir) / "scan.png"
            Image.new("RGB", (60, 60), "white").save(img_path)

            # Recover on primary model after two transient 503s
            with mock.patch("ocr_engine.time.sleep"), \
                 mock.patch("ocr_engine.requests.post", side_effect=[err_503, err_503, ok_resp]):
                res = ocr_engine.process_gemini_vision_ocr(str(img_path), api_key="test-key", model="gemini-4-hydrogen")
            self.assertFalse(res["used_fallback"])
            self.assertEqual(res["used_model"], "gemini-4-hydrogen")
            self.assertNotIn("cloud_warning", res)

            # Fall back to next model after exhausting 3 primary attempts -> flag cloud_warning
            with mock.patch("ocr_engine.time.sleep"), \
                 mock.patch("ocr_engine.requests.post", side_effect=[err_503, err_503, err_503, ok_resp]):
                res2 = ocr_engine.process_gemini_vision_ocr(str(img_path), api_key="test-key", model="gemini-4-hydrogen")
            self.assertTrue(res2["used_fallback"])
            self.assertIn("Fallback", res2["engine"])
            self.assertIn("cloud_warning", res2)
        self.assertFalse(res.get("used_fallback"))

    def test_gemini_ocr_flags_model_fallback_warning(self):
        from PIL import Image
        err_resp = mock.MagicMock(status_code=503, text="overloaded")
        ok_resp = mock.MagicMock(status_code=200)
        ok_resp.json.return_value = {
            "candidates": [{
                "content": {
                    "parts": [{
                        "text": json.dumps({
                            "worker_name": "Francisco",
                            "date": "10/29",
                            "cart_id": "FC129",
                            "rows": [{
                                "code": "S6",
                                "line": 1,
                                "task": "Grind welds",
                                "category": "Shell",
                                "type": "Build",
                                "date": "10/29",
                                "time_in": "07:30",
                                "time_out": "08:30",
                            }],
                        })
                    }]
                }
            }]
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = Path(tmpdir) / "page3.png"
            Image.new("RGB", (100, 100), "white").save(img_path)
            with mock.patch("ocr_engine.requests.post", side_effect=[err_resp, err_resp, err_resp, ok_resp]), \
                 mock.patch("ocr_engine.time.sleep"):
                res = ocr_engine.process_gemini_vision_ocr(
                    str(img_path),
                    api_key="test-key",
                    model="gemini-3-flash-preview",
                )
        self.assertTrue(res["used_fallback"])
        self.assertEqual(res["requested_model"], "gemini-3-flash-preview")
        self.assertEqual(res["used_model"], config.SUPPORTED_GEMINI_MODELS[0])
        self.assertIn("Fallback", res["engine"])
        self.assertIn(config.SUPPORTED_GEMINI_MODELS[0], res.get("cloud_warning", ""))

    def test_null_json_fields_guarded_across_ocr_and_storage(self):
        from PIL import Image
        null_text_resp = mock.MagicMock(status_code=200)
        null_text_resp.json.return_value = {"candidates": [{"content": {"parts": [{"text": None}]}}]}
        ok_resp = mock.MagicMock(status_code=200)
        ok_resp.json.return_value = {"candidates": [{"content": {"parts": [{"text": json.dumps({"worker_name": None, "date": None, "cart_id": None, "rows": None})}]}}]}

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            img_path = tmp_path / "page.png"
            Image.new("RGB", (60, 60), "white").save(img_path)
            with mock.patch("ocr_engine.requests.post", side_effect=[null_text_resp, ok_resp]):
                res = ocr_engine.process_gemini_vision_ocr(
                    str(img_path),
                    api_key="test-key",
                    context={"worker_name": None, "cart_id": None, "date": None},
                )
            self.assertEqual(res["rows"], [])
            self.assertTrue(res["used_fallback"])

            csv_path = tmp_path / "afcr_timesheet_log.csv"
            with mock.patch.object(config, "SCANS_DIR", tmp_path), \
                 mock.patch.object(config, "CSV_LOG_PATH", csv_path), \
                 mock.patch("storage.sync_submission_to_google_sheets", return_value={"status": "skipped"}):
                saved = storage.save_submission({
                    "worker_name": None,
                    "date": None,
                    "cart_id": None,
                    "rows": [{"task": None, "category": None, "type": None, "code": None, "time_in": None, "time_out": None, "duration": None, "cart_id": None, "date": None}],
                })
            self.assertEqual(saved["status"], "success")
            csv_text = csv_path.read_text(encoding="utf-8")
            self.assertNotIn(",None,", csv_text)

        client = flask_app.app.test_client()
        resp_fb = client.post("/api/feedback", json={"author": None, "message": None})
        self.assertEqual(resp_fb.status_code, 400)
        with mock.patch("config.save_settings", return_value={"ocr_engine_type": "cloud", "gemini_api_key": "", "gemini_model": config.DEFAULT_GEMINI_MODEL}):
            resp_ai = client.post("/api/ai/settings", json={"gemini_api_key": None, "ocr_engine_type": "cloud"})
            self.assertEqual(resp_ai.status_code, 200)

        # Malformed non-JSON POST should return JSON 400 rather than crashing with HTML BadRequest
        resp_bad = client.post("/api/submit", data="not-json", content_type="application/json")
        self.assertEqual(resp_bad.status_code, 400)
        self.assertEqual(resp_bad.get_json()["status"], "error")

    def test_repo_gemini_model_enforced_over_local_overrides(self):
        import updater
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            repo_settings = tmp_path / "settings.json"
            local_settings = tmp_path / "settings.local.json"
            repo_settings.write_text(json.dumps({
                "gemini_api_key": "",
                "gemini_model": "gemini-4-hydrogen",
            }), encoding="utf-8")
            local_settings.write_text(json.dumps({
                "gemini_api_key": "secret-key",
                "gemini_model": "gemini-flash-lite-latest",
                "google_sheet_title": "Custom Sheet",
            }), encoding="utf-8")

            with mock.patch.object(config, "SETTINGS_FILE", repo_settings), \
                 mock.patch.object(config, "LOCAL_SETTINGS_FILE", local_settings):
                loaded = config.get_settings()
                self.assertEqual(loaded["gemini_model"], "gemini-4-hydrogen")
                self.assertEqual(loaded["gemini_api_key"], "secret-key")

                saved = config.save_settings({"gemini_model": "gemini-flash-lite-latest", "ocr_engine_type": "cloud"})
                self.assertEqual(saved["gemini_model"], "gemini-4-hydrogen")
                local_disk = json.loads(local_settings.read_text(encoding="utf-8"))
                self.assertNotIn("gemini_model", local_disk)
                self.assertEqual(local_disk["gemini_api_key"], "secret-key")

            # Verify updater.restore_user_settings purges stale gemini_model while keeping user secrets
            with mock.patch.object(updater, "BASE_DIR", tmp_path):
                local_settings.write_text(json.dumps({
                    "gemini_api_key": "secret-key",
                    "gemini_model": "gemini-flash-lite-latest",
                }), encoding="utf-8")
                updater.restore_user_settings()
                restored = json.loads(local_settings.read_text(encoding="utf-8"))
                self.assertNotIn("gemini_model", restored)
                self.assertEqual(restored["gemini_api_key"], "secret-key")

    def test_cloud_ocr_normalizes_times_types_and_code_metadata(self):
        from PIL import Image
        ok_resp = mock.MagicMock(status_code=200)
        ok_resp.json.return_value = {
            "candidates": [{
                "content": {
                    "parts": [{
                        "text": json.dumps({
                            "worker_name": "Francisco",
                            "date": "10/29",
                            "cart_id": "FC129",
                            "rows": [{
                                "code": "S6",
                                "task": "",
                                "category": "",
                                "type": "Prep",
                                "date": "10/29",
                                "time_in": "8:30 a.m.",
                                "time_out": "N/A",
                            }],
                        })
                    }]
                }
            }]
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = Path(tmpdir) / "p3.png"
            Image.new("RGB", (60, 60), "white").save(img_path)
            with mock.patch("ocr_engine.requests.post", return_value=ok_resp):
                res = ocr_engine.process_gemini_vision_ocr(str(img_path), api_key="test-key")
        row = res["rows"][0]
        self.assertEqual(row["time_in"], "08:30 AM")
        self.assertEqual(row["time_out"], "")
        self.assertTrue(row["is_partial"])
        self.assertEqual(row["type"], "Outfitting")
        self.assertTrue(bool(row["task"]))


class TestStorageAndSheetsBatching(unittest.TestCase):
    def setUp(self):
        storage.invalidate_sheets_cache(clear_client=True)

    def tearDown(self):
        storage.invalidate_sheets_cache(clear_client=True)

    def test_normalize_cart_tab(self):
        self.assertEqual(storage.normalize_cart_tab("127"), "FC127")
        self.assertEqual(storage.normalize_cart_tab("FC 129"), "FC129")
        self.assertEqual(storage.normalize_cart_tab("Shop / Yard"), "Shop")
        self.assertEqual(storage.normalize_cart_tab(""), "Shop")

    def test_batch_summaries_and_warm_cache(self):
        class FakeWs:
            def __init__(self, title):
                self.title = title

            def get_all_values(self):
                raise AssertionError("Per-tab get_all_values should not be called when values_batch_get succeeds")

        class FakeSpreadsheet:
            def __init__(self):
                self.batch_calls = 0

            def worksheets(self):
                return [FakeWs("FC127"), FakeWs("Shop")]

            def values_batch_get(self, ranges):
                self.batch_calls += 1
                return {
                    "valueRanges": [
                        {
                            "range": r,
                            "values": [
                                ["Trailer Number", "", "", "", "", "", "", "Total Time:", "1:30:00"],
                                storage.STANDARD_HEADERS,
                                ["Israel", "Install Gas", "Gas", "Build", "G1", "10/07/26", "08:00 AM", "09:30 AM", "1:30:00"],
                            ],
                        }
                        for r in ranges
                    ]
                }

        fake_sh = FakeSpreadsheet()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            fake_token = tmp_path / "oauth_token.json"
            fake_token.write_text("{}", encoding="utf-8")

            with mock.patch.object(config, "OAUTH_TOKEN_PATH", fake_token), \
                 mock.patch.object(config, "GOOGLE_CREDENTIALS_PATH", tmp_path / "missing.json"), \
                 mock.patch.object(config, "get_cart_tabs", return_value=["FC127", "Shop"]), \
                 mock.patch.object(config, "get_settings", return_value={"google_sheets_enabled": True, "google_sheet_id_or_url": "sheet123", "google_sheet_title": "Test"}), \
                 mock.patch("storage._get_gspread_client", return_value=object()), \
                 mock.patch("storage._open_google_spreadsheet", return_value=fake_sh):

                summaries = storage.get_all_cart_summaries()
                self.assertEqual(fake_sh.batch_calls, 1)
                self.assertEqual(len(summaries), 2)
                self.assertEqual(summaries[0]["cart_id"], "FC127")
                self.assertEqual(summaries[0]["entry_count"], 1)
                self.assertEqual(summaries[0]["total_time"], "1:30:00")

                # Subsequent get_cart_data hits the warm tab cache without any extra API call
                cart = storage.get_cart_data("FC127")
                self.assertEqual(cart["source"], "google_sheets")
                self.assertEqual(len(cart["rows"]), 1)
                self.assertEqual(cart["rows"][0]["name"], "Israel")

    def test_save_submission_isolated_csv(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            csv_path = tmp_path / "afcr_timesheet_log.csv"
            with mock.patch.object(config, "SCANS_DIR", tmp_path), \
                 mock.patch.object(config, "CSV_LOG_PATH", csv_path), \
                 mock.patch("storage.sync_submission_to_google_sheets", return_value={"status": "skipped"}):
                res = storage.save_submission({
                    "worker_name": "Israel",
                    "date": "10/07/26",
                    "rows": [{
                        "task": "Install Gas line",
                        "category": "Gas",
                        "type": "Build",
                        "code": "G1",
                        "time_in": "08:00 AM",
                        "time_out": "09:30 AM",
                        "cart_id": "127",
                    }],
                })
                self.assertEqual(res["status"], "success")
                self.assertTrue(csv_path.exists())
                content = csv_path.read_text(encoding="utf-8")
                self.assertIn("FC127", content)
                self.assertIn("1:30:00", content)

    def test_export_live_excel_workbook_populates_rows(self):
        import openpyxl
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            xlsx_path = tmp_path / "FC TIMES_ FC121-130.xlsx"
            csv_path = tmp_path / "afcr_timesheet_log.csv"
            with mock.patch.object(config, "SCANS_DIR", tmp_path), \
                 mock.patch.object(config, "EXPORTS_DIR", tmp_path / "Exports"), \
                 mock.patch.object(config, "CSV_LOG_PATH", csv_path), \
                 mock.patch.object(config, "EXCEL_FC_WORKBOOK_PATH", xlsx_path), \
                 mock.patch.object(config, "TEMPLATE_WORKBOOK_PATH", tmp_path / "missing_template.xlsx"), \
                 mock.patch.object(config, "get_cart_tabs", return_value=["FC127"]), \
                 mock.patch("storage.sync_submission_to_google_sheets", return_value={"status": "skipped"}), \
                 mock.patch.object(config, "get_settings", return_value={"google_sheets_enabled": False}):
                storage.save_submission({
                    "worker_name": "Dale",
                    "date": "10/08/26",
                    "rows": [{
                        "task": "Weld tongue",
                        "category": "Frame",
                        "type": "Build",
                        "code": "F2",
                        "time_in": "08:00 AM",
                        "time_out": "10:00 AM",
                        "cart_id": "127",
                    }],
                })
                out_path = storage.export_live_excel_workbook()
                self.assertEqual(out_path, xlsx_path)
                wb = openpyxl.load_workbook(out_path)
                self.assertIn("FC127", wb.sheetnames)
                ws = wb["FC127"]
                self.assertEqual(ws.cell(3, 1).value, "Dale")
                self.assertEqual(ws.cell(3, 2).value, "Weld tongue")
                self.assertEqual(ws.cell(3, 9).value, "2:00:00")

    def test_oauth_expired_flag_on_invalid_grant(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            tok = tmp_path / "oauth_token.json"
            tok.write_text(json.dumps({"token": "x", "refresh_token": "r"}), encoding="utf-8")
            with mock.patch.object(config, "OAUTH_TOKEN_PATH", tok), \
                 mock.patch.object(config, "GOOGLE_CREDENTIALS_PATH", tmp_path / "missing.json"), \
                 mock.patch("google.oauth2.credentials.Credentials.refresh", side_effect=Exception("invalid_grant: Bad Request")), \
                 mock.patch("google.oauth2.credentials.Credentials.expired", new_callable=mock.PropertyMock, return_value=True):
                res = storage.test_google_sheets_connection()
                self.assertFalse(res["connected"])
                self.assertTrue(res.get("oauth_expired"))
                self.assertIn("expired", res["error"].lower())


class TestLauncher(unittest.TestCase):
    def test_vc_redist_targets(self):
        with mock.patch("launcher.struct.calcsize", return_value=4):
            self.assertEqual(launcher._get_vc_redist_target()[0], "X86")
        with mock.patch("launcher.struct.calcsize", return_value=8), \
             mock.patch("launcher.platform.machine", return_value="ARM64"):
            self.assertEqual(launcher._get_vc_redist_target()[0], "ARM64")
        with mock.patch("launcher.struct.calcsize", return_value=8), \
             mock.patch("launcher.platform.machine", return_value="AMD64"):
            self.assertEqual(launcher._get_vc_redist_target()[0], "X64")

    def test_ensure_vc_redist_skips_when_detected(self):
        with mock.patch("launcher.detect_vc_redist", return_value="X64 v14.50"), \
             mock.patch("launcher.subprocess.run") as m_run:
            launcher.ensure_vc_redist()
            m_run.assert_not_called()

    def test_dependencies_stamp_skips_pip_when_unchanged(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            req = tmp_path / "requirements.txt"
            req.write_text("flask>=3.0.0\n", encoding="utf-8")
            stamp = tmp_path / "stamp.json"
            import hashlib
            req_hash = hashlib.sha256(req.read_bytes()).hexdigest()
            stamp.write_text(json.dumps({"hash": req_hash, "python": sys.executable}), encoding="utf-8")

            with mock.patch("launcher._get_deps_stamp_path", return_value=stamp), \
                 mock.patch("launcher.importlib.util.find_spec", return_value=object()):
                needs, _ = launcher._dependencies_need_install(req)
                self.assertFalse(needs)

    def test_clean_browser_profile_seeds_first_run_and_prefs(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            profile_dir = Path(tmpdir) / "BrowserProfile"
            launcher._ensure_clean_browser_profile(profile_dir)
            self.assertTrue((profile_dir / "First Run").exists())
            prefs = json.loads((profile_dir / "Default" / "Preferences").read_text(encoding="utf-8"))
            self.assertTrue(prefs["distribution"]["skip_first_run_ui"])
            self.assertFalse(prefs["distribution"]["import_bookmarks"])
            self.assertTrue(prefs["sync_promo"]["user_skipped"])


class TestFlaskRoutes(unittest.TestCase):
    def setUp(self):
        self.client = flask_app.app.test_client()

    def test_read_only_routes_and_key_masking(self):
        resp_ver = self.client.get("/api/app/version")
        self.assertEqual(resp_ver.status_code, 200)
        self.assertIn("version", resp_ver.get_json())

        resp_codes = self.client.get("/api/codes")
        self.assertEqual(resp_codes.status_code, 200)
        self.assertIn("mt_codes", resp_codes.get_json())

        with mock.patch.object(config, "get_settings", return_value={
            "ocr_engine_type": "cloud",
            "gemini_api_key": "AIzaSySecretKey12345",
            "gemini_model": "gemini-flash-lite-latest",
        }):
            resp_ai = self.client.get("/api/ai/settings")
            self.assertEqual(resp_ai.status_code, 200)
            body = resp_ai.get_json()
            self.assertTrue(body["gemini_api_key_set"])
            self.assertNotIn("AIzaSySecretKey12345", json.dumps(body))

    def test_logs_endpoint_and_error_filter(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "afcr_app.log"
            log_file.write_text(
                "2026-12-07 10:00:00 [INFO] [afcr.app] Started\n"
                "2026-12-07 10:00:01 [ERROR] [afcr.app] Boom\n",
                encoding="utf-8",
            )
            with mock.patch.object(app_logger, "LOG_FILE", log_file):
                resp_all = self.client.get("/api/logs?limit=50")
                self.assertEqual(resp_all.status_code, 200)
                self.assertEqual(len(resp_all.get_json()["lines"]), 2)

                resp_err = self.client.get("/api/logs?limit=50&filter=ERRORS")
                self.assertEqual(resp_err.status_code, 200)
                lines = resp_err.get_json()["lines"]
                self.assertEqual(len(lines), 1)
                self.assertIn("Boom", lines[0])

    def test_heartbeat_cancels_scheduled_shutdown(self):
        with mock.patch.dict("os.environ", {"AFCR_MANAGED_BY_LAUNCHER": "1"}):
            resp_close = self.client.post("/api/app/window-closed")
            self.assertEqual(resp_close.status_code, 200)
            self.assertIsNotNone(flask_app._shutdown_timer)
            resp_hb = self.client.post("/api/app/heartbeat")
            self.assertEqual(resp_hb.status_code, 200)
            self.assertIsNone(flask_app._shutdown_timer)

    def test_log_level_classification(self):
        import logging
        self.assertIsNone(app_logger._classify_log_level('127.0.0.1 - - [x] "POST /api/app/heartbeat HTTP/1.1" 200 -', logging.ERROR))
        self.assertEqual(app_logger._classify_log_level('127.0.0.1 - - [x] "GET /manager HTTP/1.1" 200 -', logging.ERROR), logging.INFO)
        self.assertEqual(app_logger._classify_log_level('127.0.0.1 - - [x] "POST /api/scan HTTP/1.1" 500 -', logging.ERROR), logging.ERROR)
        self.assertEqual(app_logger._classify_log_level('[Google Sheets Cart Read Notice] invalid_grant', logging.INFO), logging.WARNING)

    def test_safe_ocr_page_flags_errors_and_empty_fallbacks(self):
        with mock.patch("ocr_engine.process_document_ocr", side_effect=RuntimeError("Boom on page 4")):
            res = flask_app._safe_ocr_page(4, "dummy.png", {"worker_name": "Francisco", "cart_id": "FC129"})
        self.assertEqual(res["status"], "success")
        self.assertTrue(res["page_flagged"])
        self.assertEqual(len(res["rows"]), 1)
        self.assertEqual(res["rows"][0]["page"], 4)
        self.assertTrue(res["rows"][0]["is_partial"])
        self.assertIn("Boom on page 4", res["rows"][0]["review_reason"])

        with mock.patch("ocr_engine.process_document_ocr", return_value={
            "status": "success",
            "rows": [],
            "cloud_warning": "Cloud Vision error: 503. Fell back to local RapidOCR.",
            "engine": "Local RapidOCR",
        }):
            res2 = flask_app._safe_ocr_page(4, "dummy.png", {})
        self.assertTrue(res2["page_flagged"])
        self.assertEqual(res2["rows"][0]["page"], 4)
        self.assertIn("503", res2["rows"][0]["review_reason"])

    def test_pdf_scan_flags_failed_page_without_aborting(self):
        import io
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            p1 = tmp_path / "doc_page_1.png"
            p2 = tmp_path / "doc_page_2.png"
            p1.write_bytes(b"png1")
            p2.write_bytes(b"png2")

            def _fake_ocr(path_str, context=None):
                if path_str.endswith("page_2.png"):
                    raise RuntimeError("Page 2 unreadable")
                return {
                    "status": "success",
                    "worker_name": "Francisco",
                    "cart_id": "FC129",
                    "date": "10/27",
                    "rows": [{"task": "Paint frame", "code": "F8", "time_in": "02:00 PM", "time_out": "04:30 PM", "duration": "2:30:00", "cart_id": "FC129"}],
                    "raw_text": "p1",
                    "engine": "Gemini Cloud Vision",
                }

            with mock.patch.object(config, "IMAGES_DIR", tmp_path), \
                 mock.patch("utils.convert_pdf_to_images", return_value=[str(p1), str(p2)]), \
                 mock.patch("ocr_engine.process_document_ocr", side_effect=_fake_ocr):
                resp = self.client.post(
                    "/api/scan",
                    data={"file": (io.BytesIO(b"%PDF-1.4"), "scan.pdf")},
                    content_type="multipart/form-data",
                )
            self.assertEqual(resp.status_code, 200)
            body = resp.get_json()
            self.assertEqual(body["status"], "success")
            self.assertEqual(len(body["rows"]), 2)
            self.assertEqual(body["rows"][0]["page"], 1)
            self.assertEqual(body["rows"][1]["page"], 2)
            self.assertTrue(body["rows"][1]["is_partial"])
            self.assertEqual(len(body["flagged_pages"]), 1)
            self.assertEqual(body["flagged_pages"][0]["page"], 2)

    def test_dashboard_buttons_actually_work(self):
        import shutil
        import subprocess
        import threading
        from werkzeug.serving import make_server

        node_exe = shutil.which("node")
        if not node_exe:
            self.skipTest("Node.js runtime not available for DOM button behavior test")

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            scans_dir = tmp_path / "AFCR_Scans"
            images_dir = scans_dir / "Images"
            exports_dir = scans_dir / "Exports"
            images_dir.mkdir(parents=True, exist_ok=True)
            exports_dir.mkdir(parents=True, exist_ok=True)
            log_file = scans_dir / "logs" / "afcr_app.log"
            log_file.parent.mkdir(parents=True, exist_ok=True)
            log_file.write_text("2026-12-13 10:00:00 [INFO] [afcr.app] Server ready\n", encoding="utf-8")

            codes_copy = tmp_path / "codes.json"
            shutil.copy2(ROOT / "codes.json", codes_copy)
            repo_settings = tmp_path / "settings.json"
            repo_settings.write_text(json.dumps({
                "google_sheets_enabled": False,
                "ocr_engine_type": "cloud",
                "gemini_api_key": "",
                "gemini_model": config.DEFAULT_GEMINI_MODEL,
            }), encoding="utf-8")
            local_settings = tmp_path / "settings.local.json"
            local_settings.write_text(json.dumps({"gemini_api_key": "AIzaSyTestKey123"}), encoding="utf-8")
            csv_path = scans_dir / "afcr_timesheet_log.csv"
            xlsx_path = scans_dir / "FC TIMES_ FC121-130.xlsx"

            fake_ocr_result = {
                "status": "success",
                "worker_name": "Israel",
                "date": "10/07/26",
                "cart_id": "FC127",
                "rows": [{
                    "code": "S6",
                    "task": "Grind welds",
                    "category": "Shell",
                    "type": "Build",
                    "date": "10/07/26",
                    "time_in": "07:30 AM",
                    "time_out": "",
                    "duration": "0:00:00",
                    "cart_id": "FC127",
                    "is_partial": True,
                }],
                "raw_text": "sample",
                "engine": "Gemini Cloud Vision (gemini-4-hydrogen)",
            }
            fake_ai_ok = mock.MagicMock(status_code=200)

            with mock.patch.object(config, "SCANS_DIR", scans_dir), \
                 mock.patch.object(config, "IMAGES_DIR", images_dir), \
                 mock.patch.object(config, "EXPORTS_DIR", exports_dir), \
                 mock.patch.object(config, "CSV_LOG_PATH", csv_path), \
                 mock.patch.object(config, "EXCEL_FC_WORKBOOK_PATH", xlsx_path), \
                 mock.patch.object(config, "CODES_FILE", codes_copy), \
                 mock.patch.object(config, "SETTINGS_FILE", repo_settings), \
                 mock.patch.object(config, "LOCAL_SETTINGS_FILE", local_settings), \
                 mock.patch.object(app_logger, "LOG_FILE", log_file), \
                 mock.patch("ocr_engine.process_document_ocr", return_value=fake_ocr_result), \
                 mock.patch("storage.sync_submission_to_google_sheets", return_value={"status": "skipped"}), \
                 mock.patch("storage.test_google_sheets_connection", return_value={"connected": False}), \
                 mock.patch("requests.post", return_value=fake_ai_ok), \
                 mock.patch("os.startfile", create=True):
                server = make_server("127.0.0.1", 0, flask_app.app, threaded=True)
                port = server.server_port
                t = threading.Thread(target=server.serve_forever, daemon=True)
                t.start()
                try:
                    proc = subprocess.run(
                        [node_exe, str(ROOT / "tests" / "test_buttons.js"), f"http://127.0.0.1:{port}"],
                        cwd=str(ROOT),
                        capture_output=True,
                        text=True,
                        timeout=30,
                    )
                    if proc.returncode != 0:
                        self.fail(f"Button harness failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
                    self.assertIn("ALL_BUTTONS_VERIFIED", proc.stdout)
                finally:
                    server.shutdown()
                    server.server_close()

            self.assertTrue(csv_path.exists())
            self.assertIn("Grind welds", csv_path.read_text(encoding="utf-8"))
            self.assertIn("TestTechBtn", json.loads(codes_copy.read_text(encoding="utf-8"))["worker_roster"])
            self.assertTrue((scans_dir / "feedback_notes.txt").exists())


if __name__ == "__main__":
    unittest.main()
