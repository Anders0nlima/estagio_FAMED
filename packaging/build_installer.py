"""Script de geração do executável (PyInstaller) e do Instalador Windows (Inno Setup)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image


ROOT_DIR = Path(__file__).resolve().parent.parent
PACKAGING_DIR = Path(__file__).resolve().parent
DIST_APP_DIR = ROOT_DIR / "dist" / "EstagioFAMED"
DIST_INSTALLER_DIR = ROOT_DIR / "dist_installer"
ICO_PATH = PACKAGING_DIR / "famed.ico"


def create_icon() -> None:
    src = ROOT_DIR / "Logo Estagio de Ferias FAMED.png"
    if not src.exists():
        src = ROOT_DIR / "estagios" / "static" / "img" / "logo_famed.png"
    img = Image.open(src).convert("RGBA")
    img.save(
        ICO_PATH,
        format="ICO",
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    print(f"[OK] Ícone gerado: {ICO_PATH}")


def find_iscc() -> Path:
    candidates = [
        Path(r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"),
        Path(r"C:\Program Files\Inno Setup 6\ISCC.exe"),
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Inno Setup 6" / "ISCC.exe",
    ]
    for cand in candidates:
        if cand.exists():
            return cand
    found = shutil.which("ISCC")
    if found:
        return Path(found)
    raise FileNotFoundError("ISCC.exe (Inno Setup 6) não encontrado.")


def run_cmd(args: list[str]) -> None:
    print(f"[CMD] {' '.join(args)}")
    subprocess.run(args, cwd=str(ROOT_DIR), check=True)


def main() -> int:
    create_icon()

    # 1. Coleta arquivos estáticos para produção
    run_cmd([sys.executable, "manage.py", "collectstatic", "--noinput", "--clear"])

    # 2. Limpa artefatos de build anteriores
    shutil.rmtree(ROOT_DIR / "build", ignore_errors=True)
    shutil.rmtree(DIST_APP_DIR, ignore_errors=True)
    DIST_INSTALLER_DIR.mkdir(parents=True, exist_ok=True)

    # 3. Gera bundle PyInstaller (--onedir para inicialização instantânea)
    sep = ";" if sys.platform == "win32" else ":"
    pyinstaller_args = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onedir",
        "--windowed",
        "--name",
        "EstagioFAMED",
        "--icon",
        str(ICO_PATH),
        "--add-data",
        f"{ROOT_DIR / 'estagios' / 'templates'}{sep}estagios/templates",
        "--add-data",
        f"{ROOT_DIR / 'estagios' / 'static'}{sep}estagios/static",
        "--add-data",
        f"{ROOT_DIR / 'staticfiles'}{sep}staticfiles",
        "--add-data",
        f"{ROOT_DIR / 'Brasao-UFPA-colorido.png'}{sep}.",
        "--add-data",
        f"{ROOT_DIR / 'Logo Estagio de Ferias FAMED.png'}{sep}.",
        "--add-data",
        f"{ROOT_DIR / 'ufpa_brasao.png'}{sep}.",
        "--collect-submodules",
        "django",
        "--collect-submodules",
        "estagios",
        "--collect-data",
        "estagios",
        "--collect-data",
        "gender_guesser_br",
        "--collect-data",
        "docx",
        "--collect-data",
        "reportlab",
        "--hidden-import",
        "core.wsgi",
        "--hidden-import",
        "core.urls",
        "--hidden-import",
        "core.settings",
        "--hidden-import",
        "classificador",
        "--hidden-import",
        "waitress",
        "--hidden-import",
        "whitenoise",
        "--hidden-import",
        "whitenoise.middleware",
        "--hidden-import",
        "pystray._win32",
        "--hidden-import",
        "openpyxl",
        "--hidden-import",
        "pandas",
        "--hidden-import",
        "fitz",
        "--hidden-import",
        "pypdf",
        "--exclude-module",
        "pytest",
        "--exclude-module",
        "_pytest",
        str(ROOT_DIR / "launcher.py"),
    ]
    run_cmd(pyinstaller_args)

    # 4. Compila o instalador único Windows (.exe) com Inno Setup
    iscc = find_iscc()
    run_cmd([str(iscc), str(PACKAGING_DIR / "installer.iss")])

    installer_exe = DIST_INSTALLER_DIR / "Instalador_Estagio_FAMED.exe"
    if not installer_exe.exists():
        raise FileNotFoundError(f"Instalador não encontrado após compilação: {installer_exe}")
    size_mb = installer_exe.stat().st_size / (1024 * 1024)
    print(f"\n[SUCESSO] Instalador Windows gerado: {installer_exe} ({size_mb:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
