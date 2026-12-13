"""
Centralized rotating file logger for AFCR Timesheet Automation.
Writes logs to Desktop/AFCR_Scans/logs/afcr_app.log (capped at ~4 MB total)
and safely tees stdout/stderr so console-less pythonw.exe launches never fail.
"""
import io
import logging
import re
import sys
import threading
from logging.handlers import RotatingFileHandler
from pathlib import Path

import config

LOG_DIR = config.SCANS_DIR / "logs"
LOG_FILE = LOG_DIR / "afcr_app.log"
MAX_BYTES = 1 * 1024 * 1024  # 1 MB per log file
BACKUP_COUNT = 3             # Keeps active + 3 backups (~4 MB max)

_setup_lock = threading.Lock()
_configured_components = set()
_HTTP_ACCESS_RE = re.compile(r'"(?:GET|POST|PUT|DELETE|HEAD|OPTIONS)\s+[^"]+"\s+(\d{3})\b')


def _classify_log_level(line: str, default_level: int) -> int | None:
    """
    Normalizes Werkzeug/stdout/stderr lines so 2xx/3xx access logs aren't marked
    as ERROR and noisy 200 OK heartbeat polls don't bloat the log file.
    Returns None to suppress a line.
    """
    if "/api/app/heartbeat" in line and '" 200 ' in line:
        return None

    m = _HTTP_ACCESS_RE.search(line)
    if m:
        status_code = int(m.group(1))
        if status_code >= 500:
            return logging.ERROR
        if status_code >= 400:
            return logging.WARNING
        return logging.INFO

    if default_level == logging.ERROR:
        if line.startswith((" * Serving Flask", " * Debug mode:", " * Running on ", "Press CTRL+C")):
            return logging.INFO
        if line.startswith("WARNING: This is a development server"):
            return logging.INFO

    if "[WARN" in line or "Notice]" in line:
        return logging.WARNING
    if "[ERROR" in line or "Error]" in line:
        return logging.ERROR
    return default_level


class _StreamToLogger(io.TextIOBase):
    """Redirects print()/stdout/stderr into the rotating logger (and original stream if present)."""

    def __init__(self, logger: logging.Logger, level: int, fallback_stream=None):
        super().__init__()
        self.logger = logger
        self.level = level
        self.fallback_stream = fallback_stream
        self._buffer = ""
        self._local = threading.local()

    def writable(self):
        return True

    def write(self, message):
        if not message:
            return 0
        if getattr(self._local, "writing", False):
            return len(message)

        self._local.writing = True
        try:
            if self.fallback_stream is not None:
                try:
                    self.fallback_stream.write(message)
                except Exception:
                    pass

            self._buffer += str(message)
            while "\n" in self._buffer:
                line, self._buffer = self._buffer.split("\n", 1)
                line_stripped = line.rstrip("\r")
                if line_stripped.strip():
                    target_level = _classify_log_level(line_stripped, self.level)
                    if target_level is not None:
                        self.logger.log(target_level, line_stripped)
        finally:
            self._local.writing = False
        return len(message)

    def flush(self):
        if self._buffer.strip():
            target_level = _classify_log_level(self._buffer.strip(), self.level)
            if target_level is not None:
                self.logger.log(target_level, self._buffer.strip())
            self._buffer = ""
        if self.fallback_stream is not None:
            try:
                self.fallback_stream.flush()
            except Exception:
                pass


def setup_logging(component: str = "app", capture_stdio: bool = True) -> logging.Logger:
    """
    Configures rotating file logging for the given component ('launcher' or 'app').
    Safe to call multiple times; caps disk usage via RotatingFileHandler.
    """
    with _setup_lock:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        root_logger = logging.getLogger("afcr")
        root_logger.setLevel(logging.INFO)

        if not root_logger.handlers:
            handler = RotatingFileHandler(
                LOG_FILE,
                maxBytes=MAX_BYTES,
                backupCount=BACKUP_COUNT,
                encoding="utf-8",
            )
            formatter = logging.Formatter(
                fmt="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
            handler.setFormatter(formatter)
            root_logger.addHandler(handler)
            root_logger.propagate = False

        comp_logger = logging.getLogger(f"afcr.{component}")
        if capture_stdio and component not in _configured_components:
            _configured_components.add(component)
            orig_out = sys.stdout
            orig_err = sys.stderr
            sys.stdout = _StreamToLogger(comp_logger, logging.INFO, orig_out)
            sys.stderr = _StreamToLogger(comp_logger, logging.ERROR, orig_err)

            def _log_unhandled(exc_type, exc_value, exc_tb):
                if issubclass(exc_type, KeyboardInterrupt):
                    return
                comp_logger.critical("Unhandled exception", exc_info=(exc_type, exc_value, exc_tb))

            sys.excepthook = _log_unhandled

        return comp_logger


def get_recent_logs(max_lines: int = 250, level_filter: str = "") -> dict:
    """Returns recent log lines and metadata from afcr_app.log for the in-app viewer."""
    if not LOG_FILE.exists():
        return {
            "log_file": str(LOG_FILE),
            "size_kb": 0.0,
            "lines": [],
            "total_lines": 0,
        }

    try:
        raw_lines = LOG_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception as e:
        return {
            "log_file": str(LOG_FILE),
            "size_kb": 0.0,
            "lines": [f"Could not read log file: {e}"],
            "total_lines": 1,
        }

    if level_filter:
        flt = level_filter.strip().upper()
        if flt == "ERRORS":
            filtered = [
                ln for ln in raw_lines
                if "[ERROR]" in ln or "[CRITICAL]" in ln or "[WARN" in ln or "Traceback" in ln or "Error" in ln
            ]
        else:
            filtered = [ln for ln in raw_lines if flt in ln.upper()]
    else:
        filtered = raw_lines

    tail = filtered[-max_lines:] if max_lines > 0 else filtered
    size_kb = round(LOG_FILE.stat().st_size / 1024.0, 1)
    return {
        "log_file": str(LOG_FILE),
        "size_kb": size_kb,
        "lines": tail,
        "total_lines": len(filtered),
    }


def clear_logs() -> bool:
    """Truncates the active log file cleanly."""
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with _setup_lock:
            for h in logging.getLogger("afcr").handlers:
                h.flush()
            LOG_FILE.write_text("", encoding="utf-8")
        return True
    except Exception:
        return False
