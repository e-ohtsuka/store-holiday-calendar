"""Build StoreCalendarDemo v1.13 (public demo) for Windows.

This script builds the EXE, verifies PDF export from THAT EXE, and only then
packages a shareable ZIP. Any private scheduling data and local configuration
are excluded from the shareable ZIP.
"""
from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APP_NAME = 'StoreCalendarDemo'  # Existing public demo identity is preserved.
VERSION = 'v1.13'
TARGET = ROOT / 'dist' / APP_NAME
REQUIRED_ASSETS = ('background_vector.json', 'store_logo.pdf',
                   'holidays_builtin_2026_2027.csv')


def run(*args: str, cwd: Path = ROOT, timeout: int | None = None) -> None:
    print('\n>', ' '.join(map(str, args)), flush=True)
    subprocess.run(list(map(str, args)), cwd=cwd, check=True, timeout=timeout)


def ensure_dependencies() -> None:
    modules = ('fitz', 'PIL', 'fontTools', 'fontTools.subset')
    def is_available(name: str) -> bool:
        try:
            return importlib.util.find_spec(name) is not None
        except ModuleNotFoundError:
            return False
    if not all(is_available(module) for module in modules):
        run(sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt')
    if importlib.util.find_spec('PyInstaller') is None:
        run(sys.executable, '-m', 'pip', 'install', 'pyinstaller>=6.22,<7')
    for module in modules:
        if not is_available(module):
            raise RuntimeError(f'Required module not available: {module}')


def verify_built_exe(exe: Path, folder: Path) -> None:
    """Smoke test the packaged EXE itself, not the development interpreter."""
    import fitz

    with tempfile.TemporaryDirectory(prefix='storecalendar_exe_test_') as temp:
        output_pdf = Path(temp) / 'smoke_calendar.pdf'
        run(str(exe), '--demo', '--year', '2026', '--month', '11',
            '--output', str(output_pdf), cwd=folder, timeout=120)
        if not output_pdf.is_file() or output_pdf.stat().st_size < 1000:
            raise RuntimeError('Built EXE failed to create a PDF.')
        with fitz.open(output_pdf) as doc:
            if len(doc) != 1 or doc[0].rect.width <= doc[0].rect.height:
                raise RuntimeError('PDF smoke test failed (page count/orientation).')
            if 'お休みのお知らせ' not in doc[0].get_text():
                raise RuntimeError('PDF smoke test failed (expected text missing).')
    print('EXE PDF export smoke test: OK', flush=True)


def copy_docs(folder: Path) -> None:
    for filename in ('README.md', '機能紹介.html', '操作ガイド.html'):
        path = ROOT / filename
        if not path.is_file():
            raise FileNotFoundError(f'Required document missing: {path}')
        shutil.copy2(path, folder / filename)
    docs = folder / 'docs'
    docs.mkdir(exist_ok=True)
    for filename in ('使い方_01_編集画面.png', '使い方_02_PDFプレビュー.png',
                     '使い方_03_位置調整.png', '使い方_04_設定画面.png',
                     'PDF出力見本.pdf'):
        original = ROOT / 'docs' / filename
        if not original.is_file():
            raise FileNotFoundError(f'Demo documentation image missing: {original}')
        shutil.copy2(original, docs / filename)


def build() -> int:
    if sys.platform != 'win32':
        print('Build the Windows EXE on a Windows PC.')
        return 1
    for filename in REQUIRED_ASSETS:
        if not (ROOT / 'assets' / filename).is_file():
            print('Missing public demo asset:', filename)
            return 1
    if not (ROOT / 'StoreCalendarDemo.manifest').is_file():
        print('Missing StoreCalendarDemo.manifest; extract the update ZIP completely.')
        return 1
    src = (ROOT / 'store_calendar.py').read_text(encoding='utf-8')
    if "APP_ID = 'StoreCalendarDemo'" not in src or 'v1.13 / Store Holiday Calendar' not in src:
        print('Source is not the updated public demo. Run apply_public_update.py first.')
        return 1

    ensure_dependencies()
    run(sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v', timeout=180)

    with tempfile.TemporaryDirectory(prefix='storecalendar_public_build_') as temp_name:
        temp = Path(temp_name)
        old_data = TARGET / 'data'
        source_data = ROOT / 'data'
        backup = temp / 'saved_data'
        src_data = (old_data if old_data.is_dir() and any(old_data.iterdir())
                    else source_data if source_data.is_dir() else old_data)
        if src_data.is_dir():
            shutil.copytree(src_data, backup)
            print('Existing user data backed up locally; it will NOT be packaged.')

        command = [sys.executable, '-m', 'PyInstaller', '--clean', '--noconfirm',
                   '--onedir', '--windowed', '--name', APP_NAME,
                   '--manifest', str(ROOT / 'StoreCalendarDemo.manifest'),
                   '--add-data', 'assets:assets', '--collect-all', 'pymupdf',
                   '--collect-submodules', 'fontTools',
                   '--hidden-import', 'fontTools.subset',
                   '--distpath', str(ROOT / 'dist'),
                   '--workpath', str(ROOT / 'build'),
                   '--specpath', str(ROOT), str(ROOT / 'store_calendar.py')]
        try:
            run(*command)
        finally:
            if backup.is_dir():
                old_data.mkdir(parents=True, exist_ok=True)
                shutil.copytree(backup, old_data, dirs_exist_ok=True)

        exe = TARGET / f'{APP_NAME}.exe'
        if not exe.is_file():
            raise FileNotFoundError(f'Missing built EXE: {exe}')
        # Test the actual frozen executable before creating any distribution ZIP.
        verify_built_exe(exe, TARGET)
        copy_docs(TARGET)

        # EXCLUDE the entire data folder and any local or user-specific files.
        staged = temp / 'public_stage' / APP_NAME
        shutil.copytree(TARGET, staged, ignore=shutil.ignore_patterns(
            'data', 'last_error.txt', '*.log', '__pycache__', '*.tmp', '*.bak'))
        dist_file = ROOT / 'dist' / f'{APP_NAME}_windows_{VERSION}.zip'
        output = shutil.make_archive(str(dist_file.with_suffix('')), 'zip',
                                     root_dir=staged.parent, base_dir=APP_NAME)
        import zipfile
        with zipfile.ZipFile(output) as archive:
            for filename in archive.namelist():
                parts = Path(filename).parts
                if 'data' in parts or '__pycache__' in parts:
                    raise RuntimeError('Private data was included in the ZIP.')
            if archive.testzip() is not None:
                raise RuntimeError('Corrupted build ZIP.')

    print('\nBuild OK; frozen PDF export test OK; no user data in release ZIP.')
    print('EXE:', exe)
    print('ZIP:', output)
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(build())
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired,
            RuntimeError, FileNotFoundError) as exc:
        print('Build FAILED:', exc)
        raise SystemExit(1)
