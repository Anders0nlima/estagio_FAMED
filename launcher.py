"""Inicializador desktop do Sistema de Gestão de Estágios - FAMED/UFPA."""

from __future__ import annotations

import json
import multiprocessing
import os
import socket
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path


def _get_bundle_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    return Path(__file__).resolve().parent


def _get_data_dir() -> Path:
    custom = os.environ.get("ESTAGIO_FAMED_DATA_DIR")
    if custom:
        path = Path(custom)
    elif getattr(sys, "frozen", False):
        path = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "EstagioFAMED"
    else:
        path = Path(__file__).resolve().parent
    path.mkdir(parents=True, exist_ok=True)
    return path


def _configure_stdio(data_dir: Path) -> None:
    """Garante stdout/stderr graváveis quando executado sem janela de console."""
    log_path = data_dir / "app.log"
    if sys.stdout is None or sys.stderr is None:
        log_file = open(log_path, "a", encoding="utf-8", buffering=1)
        if sys.stdout is None:
            sys.stdout = log_file
        if sys.stderr is None:
            sys.stderr = log_file


def _is_server_alive(port: int) -> bool:
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{port}/", method="GET")
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            return resp.status < 500
    except Exception:
        return False


def _find_free_port(preferred_start: int = 8765, attempts: int = 15) -> int:
    for port in range(preferred_start, preferred_start + attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _read_running_port(state_file: Path) -> int | None:
    if not state_file.exists():
        return None
    try:
        data = json.loads(state_file.read_text(encoding="utf-8"))
        port = int(data.get("port", 0))
        if port > 0 and _is_server_alive(port):
            return port
    except Exception:
        pass
    return None


def _write_server_state(state_file: Path, port: int) -> None:
    state_file.write_text(
        json.dumps({"port": port, "pid": os.getpid()}, ensure_ascii=False),
        encoding="utf-8",
    )


def _remove_server_state(state_file: Path) -> None:
    try:
        if state_file.exists():
            data = json.loads(state_file.read_text(encoding="utf-8"))
            if int(data.get("pid", 0)) == os.getpid():
                state_file.unlink()
    except Exception:
        pass


def _load_tray_image(bundle_dir: Path):
    from PIL import Image, ImageDraw

    candidates = [
        bundle_dir / "Logo Estagio de Ferias FAMED.png",
        bundle_dir / "estagios" / "static" / "img" / "logo_famed.png",
    ]
    for path in candidates:
        if path.exists():
            return Image.open(path).convert("RGBA").resize((64, 64))

    img = Image.new("RGBA", (64, 64), (8, 100, 25, 255))
    draw = ImageDraw.Draw(img)
    draw.ellipse((8, 8, 56, 56), outline=(255, 255, 255, 255), width=4)
    return img


def _show_error_dialog(message: str) -> None:
    try:
        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Sistema de Estágios FAMED/UFPA", message)
        root.destroy()
    except Exception:
        print(f"[ERRO CRÍTICO] {message}")


def _run_tray(url: str, bundle_dir: Path, data_dir: Path, state_file: Path) -> None:
    import pystray

    def abrir_navegador(icon=None, item=None):
        webbrowser.open(url)

    def abrir_pasta_dados(icon=None, item=None):
        if sys.platform == "win32":
            os.startfile(str(data_dir))

    def encerrar(icon, item=None):
        _remove_server_state(state_file)
        icon.stop()

    menu = pystray.Menu(
        pystray.MenuItem("Abrir Sistema no Navegador", abrir_navegador, default=True),
        pystray.MenuItem("Abrir Pasta de Dados", abrir_pasta_dados),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Encerrar Sistema", encerrar),
    )
    icon = pystray.Icon(
        "EstagioFAMED",
        _load_tray_image(bundle_dir),
        "Sistema de Estágios FAMED/UFPA",
        menu,
    )
    icon.run()


def main() -> int:
    multiprocessing.freeze_support()
    bundle_dir = _get_bundle_dir()
    data_dir = _get_data_dir()
    _configure_stdio(data_dir)

    if str(bundle_dir) not in sys.path:
        sys.path.insert(0, str(bundle_dir))

    state_file = data_dir / "server.json"
    no_browser = "--no-browser" in sys.argv
    no_tray = "--no-tray" in sys.argv
    smoke_test = "--smoke-test" in sys.argv

    existing_port = _read_running_port(state_file)
    if existing_port and not smoke_test:
        if not no_browser:
            webbrowser.open(f"http://127.0.0.1:{existing_port}/")
        return 0

    try:
        import django
        from django.core.management import call_command
        from django.core.wsgi import get_wsgi_application
        from waitress import serve

        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
        django.setup()

        call_command("migrate", interactive=False, verbosity=0)
        call_command("setup_admin", verbosity=0)

        application = get_wsgi_application()
        port = _find_free_port()
        url = f"http://127.0.0.1:{port}/"

        server_thread = threading.Thread(
            target=serve,
            args=(application,),
            kwargs={"host": "127.0.0.1", "port": port, "threads": 8},
            daemon=True,
        )
        server_thread.start()

        deadline = time.monotonic() + 20.0
        ready = False
        while time.monotonic() < deadline:
            if _is_server_alive(port):
                ready = True
                break
            time.sleep(0.15)

        if not ready:
            raise RuntimeError("O servidor local não respondeu dentro do tempo esperado.")

        _write_server_state(state_file, port)
        print(f"[INFO] Sistema de Estágios FAMED iniciado em {url}")

        if smoke_test:
            _remove_server_state(state_file)
            return 0

        if not no_browser:
            webbrowser.open(url)

        if no_tray:
            while True:
                time.sleep(1.0)
        else:
            _run_tray(url, bundle_dir, data_dir, state_file)
    except Exception as exc:
        import traceback

        traceback.print_exc()
        _show_error_dialog(
            f"Não foi possível iniciar o Sistema de Estágios FAMED.\n\n"
            f"Detalhes: {exc}\n\nConsulte o registro em:\n{data_dir / 'app.log'}"
        )
        return 1
    finally:
        _remove_server_state(state_file)

    return 0


if __name__ == "__main__":
    sys.exit(main())
