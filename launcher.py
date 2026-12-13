"""
AFCR Timesheet OCR Smart Launcher.
Handles dependency validation, git update checks, browser auto-launch,
and runs the Flask server cross-platform.
"""
import os
import sys
import ctypes
import hashlib
import importlib.util
import json
import platform
import socket
import struct
import subprocess
import tempfile
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

CORE_IMPORT_MODULES = (
    "flask",
    "werkzeug",
    "PIL",
    "cv2",
    "rapidocr_onnxruntime",
    "onnxruntime",
    "openpyxl",
    "qrcode",
    "pypdfium2",
    "yaml",
    "shapely",
    "pyclipper",
    "gspread",
    "google.auth",
    "google_auth_oauthlib",
    "google_auth_httplib2",
)


def _get_vc_redist_target() -> tuple[str, str, tuple[str, ...], str]:
    """Returns (reg_arch, installer_name, required_dlls, download_url) for the active Python arch."""
    is_64bit = (struct.calcsize("P") * 8) == 64
    machine = platform.machine().lower()

    if not is_64bit:
        return (
            "X86",
            "vc_redist.x86.exe",
            ("vcruntime140.dll", "msvcp140.dll"),
            "https://aka.ms/vs/17/release/vc_redist.x86.exe",
        )
    if "arm" in machine or "aarch64" in machine:
        return (
            "ARM64",
            "vc_redist.arm64.exe",
            ("vcruntime140.dll", "vcruntime140_1.dll", "msvcp140.dll", "msvcp140_1.dll"),
            "https://aka.ms/vs/17/release/vc_redist.arm64.exe",
        )
    return (
        "X64",
        "vc_redist.x64.exe",
        ("vcruntime140.dll", "vcruntime140_1.dll", "msvcp140.dll", "msvcp140_1.dll"),
        "https://aka.ms/vs/17/release/vc_redist.x64.exe",
    )


def _get_installed_vc_version(reg_arch: str) -> str | None:
    """Queries Windows Registry for an installed VC++ 2015-2022+ Redistributable version."""
    try:
        import winreg
    except ImportError:
        return None

    subkey = rf"SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\{reg_arch}"
    min_minor = 0 if reg_arch == "X86" else 20
    for access in (
        winreg.KEY_READ | winreg.KEY_WOW64_64KEY,
        winreg.KEY_READ | winreg.KEY_WOW64_32KEY,
    ):
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, subkey, 0, access) as key:
                installed, _ = winreg.QueryValueEx(key, "Installed")
                if installed != 1:
                    continue
                major, _ = winreg.QueryValueEx(key, "Major")
                minor, _ = winreg.QueryValueEx(key, "Minor")
                if major > 14 or (major == 14 and minor >= min_minor):
                    try:
                        version, _ = winreg.QueryValueEx(key, "Version")
                        return str(version)
                    except OSError:
                        return f"v{major}.{minor}"
        except OSError:
            continue
    return None


def detect_vc_redist() -> str | None:
    """
    Checks whether a compatible Microsoft Visual C++ Runtime is already present.
    Returns a description string if found, or None if installation is needed.
    """
    if sys.platform != "win32":
        return "non-Windows"

    reg_arch, _, required_dlls, _ = _get_vc_redist_target()
    sys_root = Path(os.environ.get("SystemRoot") or os.environ.get("WINDIR") or r"C:\Windows")

    # Check native and WOW64-unredirected system directories first.
    if reg_arch == "X86":
        candidate_dirs = [sys_root / "SysWOW64", sys_root / "System32"]
    else:
        candidate_dirs = [sys_root / "System32", sys_root / "Sysnative"]

    reg_version = _get_installed_vc_version(reg_arch)

    for sys_dir in candidate_dirs:
        if sys_dir.exists() and all((sys_dir / dll).exists() for dll in required_dlls):
            return f"{reg_arch} {reg_version}" if reg_version else f"{reg_arch} ({sys_dir})"

    # Fallback: verify the Windows loader can resolve all required runtime DLLs directly.
    try:
        for dll in required_dlls:
            ctypes.WinDLL(dll)
        return f"{reg_arch} {reg_version}" if reg_version else f"{reg_arch} (system PATH)"
    except OSError:
        return None


def ensure_vc_redist():
    """Uses the existing Microsoft Visual C++ Runtime if present, or installs it if missing."""
    if sys.platform != "win32":
        return

    found = detect_vc_redist()
    if found:
        print(f"[CHECK] Using existing Microsoft Visual C++ Runtime ({found}).")
        return

    reg_arch, installer_name, _, download_url = _get_vc_redist_target()
    print(f"[SETUP] Microsoft Visual C++ Runtime ({reg_arch}) not found. Installing...")
    temp_dir = Path(os.environ.get("TEMP") or os.environ.get("TMP") or r"C:\Temp")
    temp_dir.mkdir(parents=True, exist_ok=True)
    installer = temp_dir / installer_name

    try:
        subprocess.run(
            ["curl.exe", "-f", "-s", "-L", "-o", str(installer), download_url],
            check=False,
        )
        if not installer.exists():
            urllib.request.urlretrieve(download_url, str(installer))

        if installer.exists():
            try:
                subprocess.run(
                    [
                        "powershell",
                        "-NoProfile",
                        "-Command",
                        f"Start-Process -FilePath '{installer}' -ArgumentList '/install /passive /norestart' -Verb RunAs -Wait",
                    ],
                    check=False,
                )
            except FileNotFoundError:
                subprocess.run([str(installer), "/install", "/passive", "/norestart"], check=False)
            try:
                installer.unlink()
            except Exception:
                pass
    except Exception as e:
        print(f"[WARN] Visual C++ setup notice: {e}")


def check_git_updates():
    """Checks for remote git updates if running inside a repository and applies them safely."""
    try:
        import updater
        return updater.auto_update_on_startup(verbose=True)
    except Exception as e:
        print(f"[SYNC] Notice: {e}")
        return False


def _get_deps_stamp_path() -> Path:
    """Returns a per-repo, per-interpreter temp stamp path for requirements caching."""
    key = hashlib.sha256(f"{BASE_DIR}|{sys.executable}".encode("utf-8")).hexdigest()[:12]
    return Path(tempfile.gettempdir()) / f"afcr_deps_{key}.json"


def _dependencies_need_install(req_file: Path) -> tuple[bool, str]:
    """
    Returns (needs_install, req_hash). Skips slow `pip install` when the
    requirements.txt hash matches the last verified run and core modules exist.
    """
    req_hash = hashlib.sha256(req_file.read_bytes()).hexdigest()
    stamp_path = _get_deps_stamp_path()
    try:
        if stamp_path.exists():
            stamp = json.loads(stamp_path.read_text(encoding="utf-8"))
            if stamp.get("hash") == req_hash and stamp.get("python") == sys.executable:
                if all(importlib.util.find_spec(mod) is not None for mod in CORE_IMPORT_MODULES):
                    return False, req_hash
    except Exception:
        pass
    return True, req_hash


def verify_dependencies():
    """Checks requirements.txt and installs missing packages only when needed."""
    ensure_vc_redist()

    req_file = BASE_DIR / "requirements.txt"
    if not req_file.exists():
        return

    needs_install, req_hash = _dependencies_need_install(req_file)
    if not needs_install:
        print("[CHECK] Python dependencies up to date.")
        return

    print("[CHECK] Verifying application dependencies...")
    try:
        res = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(req_file), "--quiet"],
            check=False,
            **_no_window_kwargs(),
        )
        if res.returncode == 0:
            try:
                _get_deps_stamp_path().write_text(
                    json.dumps({"hash": req_hash, "python": sys.executable}),
                    encoding="utf-8",
                )
            except Exception:
                pass
    except Exception as e:
        print(f"[WARN] Dependency check notice: {e}")


def _no_window_kwargs() -> dict:
    """Returns subprocess kwargs to suppress console windows on Windows."""
    if sys.platform == "win32" and hasattr(subprocess, "CREATE_NO_WINDOW"):
        return {"creationflags": subprocess.CREATE_NO_WINDOW}
    return {}


def _ensure_clean_browser_profile(profile_dir: Path):
    """
    Pre-seeds Edge/Chrome profile markers and preferences so fresh isolated
    profiles skip the First-Run / Import Browser Data / Sign-in wizard.
    """
    try:
        profile_dir.mkdir(parents=True, exist_ok=True)
        first_run_marker = profile_dir / "First Run"
        if not first_run_marker.exists():
            first_run_marker.write_text("", encoding="utf-8")

        default_dir = profile_dir / "Default"
        default_dir.mkdir(parents=True, exist_ok=True)
        prefs_file = default_dir / "Preferences"
        prefs = {}
        if prefs_file.exists():
            try:
                prefs = json.loads(prefs_file.read_text(encoding="utf-8"))
            except Exception:
                prefs = {}

        dist = prefs.setdefault("distribution", {})
        dist.setdefault("skip_first_run_ui", True)
        dist.setdefault("import_bookmarks", False)
        dist.setdefault("import_history", False)
        dist.setdefault("import_search_engine", False)
        dist.setdefault("import_saved_passwords", False)
        dist.setdefault("suppress_first_run_default_browser_prompt", True)
        prefs.setdefault("sync_promo", {"user_skipped": True})
        prefs.setdefault("browser", {})["has_seen_welcome_page"] = True
        prefs_file.write_text(json.dumps(prefs), encoding="utf-8")
    except Exception:
        pass


def _get_browser_profile_dir() -> Path:
    """Dedicated Edge/Chrome app profile dir so `--app` stays a trackable child process."""
    base = Path(os.environ.get("LOCALAPPDATA") or tempfile.gettempdir())
    profile_dir = base / "AFCR_Timesheet" / "BrowserProfile"
    _ensure_clean_browser_profile(profile_dir)
    return profile_dir


def is_server_running(port: int, host: str = "127.0.0.1") -> bool:
    """Checks whether the AFCR Flask server is already accepting connections on port."""
    try:
        with socket.create_connection((host, port), timeout=0.6):
            return True
    except OSError:
        return False


def open_app_window(url: str):
    """Opens the dashboard in standalone Edge/Chrome --app mode and returns its Popen if available."""
    if sys.platform == "win32":
        profile_arg = f"--user-data-dir={_get_browser_profile_dir()}"
        common_flags = [
            f"--app={url}",
            "--window-size=1440,920",
            profile_arg,
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-sync",
        ]
        edge_flags = [
            *common_flags,
            "--disable-features=msEdgeFirstRunExperience,msEdgeSignInOnStartup,msEdgeSync",
        ]
        edge_candidates = [
            Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
            Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
            Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Edge" / "Application" / "msedge.exe",
        ]
        for p in edge_candidates:
            if p.exists():
                try:
                    print("[WINDOW] Launching native Edge standalone app shell...")
                    return subprocess.Popen([str(p), *edge_flags])
                except Exception:
                    pass

        chrome_candidates = [
            Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
            Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
            Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "Application" / "chrome.exe",
        ]
        for p in chrome_candidates:
            if p.exists():
                try:
                    print("[WINDOW] Launching native Chrome standalone app shell...")
                    return subprocess.Popen([str(p), *common_flags])
                except Exception:
                    pass

    print("[WINDOW] Launching default web browser...")
    webbrowser.open(url)
    return None


def launch_app_window(url: str, delay: float = 1.8):
    """
    Launches application in native standalone window mode via Edge or Chrome --app shell.
    Provides a distraction-free window frame without browser tabs or URL bars.
    Falls back gracefully to the default system web browser.
    """
    def _launch():
        time.sleep(delay)
        open_app_window(url)

    threading.Thread(target=_launch, daemon=True).start()


def _shutdown_server_process(server_proc: subprocess.Popen, port: int):
    """Stops the Flask server process cleanly when the app window closes."""
    if server_proc.poll() is not None:
        return
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{port}/api/app/shutdown", method="POST")
        urllib.request.urlopen(req, timeout=1.5).read()
    except Exception:
        pass

    try:
        server_proc.wait(timeout=2.0)
        return
    except Exception:
        pass

    try:
        server_proc.terminate()
        server_proc.wait(timeout=3.0)
    except Exception:
        try:
            server_proc.kill()
        except Exception:
            pass


def main():
    try:
        import app_logger
        app_logger.setup_logging(component="launcher")
    except Exception as e:
        print(f"[WARN] Logging init notice: {e}")

    print("=" * 60)
    print("  AFFORDABLE FOOD CART RENTALS (AFCR)")
    print("  Timesheet Modernization & Google Sheets Desktop App")
    print("=" * 60)

    try:
        import config
        port = getattr(config, "DEFAULT_PORT", 5000)
    except Exception:
        port = 5000
    dashboard_url = f"http://localhost:{port}/manager"

    # If the server is already running, just open a new window cleanly
    if is_server_running(port):
        print(f"[RUNNING] AFCR server is already active on port {port}. Opening dashboard...")
        open_app_window(dashboard_url)
        return

    # 1. Automatic GitHub Update Check on Launch
    try:
        import updater
        print(f"[VERSION] Installed Build: v{updater.get_current_version()}")
        print("[UPDATE] Checking GitHub for updates (main branch)...")
        updated = updater.auto_update_on_startup(verbose=True)
        if not updated:
            print("[SYNC] Application is up to date!")
    except Exception as e:
        print(f"[SYNC] Update check notice: {e}")

    # 2. Verify dependencies
    verify_dependencies()

    # 3. Ensure Desktop Shortcut exists
    try:
        import create_shortcut
        create_shortcut.create_desktop_shortcut()
    except Exception as e:
        print(f"[SHORTCUT] Notice: {e}")

    # 4. Start Flask App in background (no console window) and wait until ready
    print("[START] Starting AFCR backend server...")
    app_script = BASE_DIR / "app.py"
    child_env = os.environ.copy()
    child_env["AFCR_MANAGED_BY_LAUNCHER"] = "1"
    server_proc = None

    try:
        server_proc = subprocess.Popen(
            [sys.executable, str(app_script)],
            env=child_env,
            **_no_window_kwargs(),
        )

        # Wait up to 12 seconds for Flask to bind port before opening the window
        deadline = time.monotonic() + 12.0
        while time.monotonic() < deadline:
            if server_proc.poll() is not None:
                print(f"[ERROR] Server exited unexpectedly with code {server_proc.returncode}")
                return
            if is_server_running(port):
                break
            time.sleep(0.15)

        # 5. Open native standalone window and tie server lifetime to its Red-X close
        browser_proc = open_app_window(dashboard_url)
        if browser_proc is not None:
            time.sleep(1.5)
            if browser_proc.poll() is None:
                print("[READY] App window active. Closing window will shut down server cleanly.")
                while server_proc.poll() is None and browser_proc.poll() is None:
                    time.sleep(0.35)
                if browser_proc.poll() is not None:
                    print("[STOP] App window closed. Shutting down server...")
                    _shutdown_server_process(server_proc, port)
                return

        # Fallback: browser detached or webbrowser.open used; app.py handles window-closed beacon
        server_proc.wait()
    except KeyboardInterrupt:
        print("\n[STOP] Server stopped by user.")
        if server_proc is not None:
            _shutdown_server_process(server_proc, port)
    except Exception as e:
        print(f"\n[ERROR] Server stopped with error: {e}")
        if server_proc is not None:
            _shutdown_server_process(server_proc, port)

if __name__ == "__main__":
    main()
