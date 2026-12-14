import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT / "frontend"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait_for_server(base_url: str, proc: subprocess.Popen, timeout: float = 15.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            out, err = proc.communicate()
            raise RuntimeError(f"서버가 조기에 종료되었습니다: {out}\n{err}")
        try:
            with urllib.request.urlopen(f"{base_url}/health", timeout=1.0) as resp:
                if resp.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError, OSError):
            time.sleep(0.1)
    raise TimeoutError("서버 시작 대기 시간이 초과되었습니다.")


def _npm_executable() -> str:
    return shutil.which("npm") or "npm"


def _npx_executable() -> str:
    return shutil.which("npx") or "npx"


def _ensure_frontend_dependencies() -> None:
    if not (FRONTEND_DIR / "node_modules").is_dir():
        subprocess.run(
            [_npm_executable(), "install"],
            cwd=str(FRONTEND_DIR),
            check=True,
            capture_output=True,
            text=True,
        )


def _ensure_frontend_dist() -> Path:
    dist_dir = FRONTEND_DIR / "dist"
    if not (dist_dir / "index.html").is_file():
        _ensure_frontend_dependencies()
        subprocess.run(
            [_npm_executable(), "run", "build"],
            cwd=str(FRONTEND_DIR),
            check=True,
            capture_output=True,
            text=True,
        )
    return dist_dir


def _start_server(db_path: Path, dist_dir: Path | None = None) -> tuple[subprocess.Popen, str]:
    port = _free_port()
    base_url = f"http://127.0.0.1:{port}"
    env = os.environ.copy()
    env["LOST_ITEMS_DB"] = str(db_path)
    env["PORT"] = str(port)
    if dist_dir is not None:
        env["FRONTEND_DIST"] = str(dist_dir)

    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
        ],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    _wait_for_server(base_url, proc)
    return proc, base_url


def _stop_server(proc: subprocess.Popen) -> None:
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)


def _verify_via_playwright(db_path: Path) -> bool:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return False

    dist_dir = _ensure_frontend_dist()
    proc, base_url = _start_server(db_path, dist_dir=dist_dir)
    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch()
            except Exception:
                return False
            try:
                page = browser.new_page()
                page.goto(base_url, wait_until="networkidle")
                page.get_by_role("button", name="물건 등록").click()
                page.get_by_label("물건 이름").fill("보관기한 확인용 우산")
                page.get_by_label("발견 장소").fill("2층 안내데스크")
                page.get_by_role("button", name="등록").click()

                card = page.locator("li.card", has_text="보관기한 확인용 우산")
                card.wait_for(state="visible", timeout=10000)
                card_text = card.inner_text()
            finally:
                browser.close()
    finally:
        _stop_server(proc)

    reg_match = re.search(r"등록일\s+(\d{4}\.\d{2}\.\d{2})", card_text)
    due_match = re.search(r"보관 기한\s+(\d{4}\.\d{2}\.\d{2})", card_text)
    assert reg_match is not None, f"등록일이 화면에 나타나지 않았습니다: {card_text}"
    assert due_match is not None, f"보관 기한이 화면에 나타나지 않았습니다: {card_text}"

    reg_date = datetime.strptime(reg_match.group(1), "%Y.%m.%d").date()
    due_date = datetime.strptime(due_match.group(1), "%Y.%m.%d").date()
    assert due_date == reg_date + timedelta(days=30)
    return True


def _verify_via_vitest(db_path: Path) -> None:
    _ensure_frontend_dependencies()
    proc, base_url = _start_server(db_path)
    test_file = FRONTEND_DIR / "src" / "__ac_002_02_retention_ui__.test.jsx"
    test_source = f"""import React, {{ useState }} from 'react';
import {{ render, screen }} from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom/vitest';
import {{ afterEach, beforeEach, describe, expect, it, vi }} from 'vitest';
import LostItemListScreen from './LostItemListScreen.jsx';
import LostItemRegisterScreen from './LostItemRegisterScreen.jsx';

const BASE_URL = {json.dumps(base_url)};
const nativeFetch = globalThis.fetch;

function App() {{
  const [mode, setMode] = useState('list');
  return mode === 'register' ? (
    <LostItemRegisterScreen onDone={{() => setMode('list')}} />
  ) : (
    <LostItemListScreen onRegister={{() => setMode('register')}} />
  );
}}

beforeEach(() => {{
  vi.stubGlobal('fetch', (url, options) => {{
    const target = new URL(String(url), BASE_URL).toString();
    return nativeFetch(target, options);
  }});
}});

afterEach(() => {{
  vi.unstubAllGlobals();
}});

describe('AC-002-02 화면 검증', () => {{
  it('등록한 물건의 보관 기한은 등록일에서 30일 뒤로 나타난다', async () => {{
    const user = userEvent.setup();
    render(<App />);

    await user.click(screen.getByRole('button', {{ name: '물건 등록' }}));
    await user.type(screen.getByLabelText('물건 이름'), '보관기한 확인용 우산');
    await user.type(screen.getByLabelText('발견 장소'), '2층 안내데스크');
    await user.click(screen.getByRole('button', {{ name: '등록' }}));

    const itemName = await screen.findByText('보관기한 확인용 우산');
    const card = itemName.closest('li');
    expect(card).not.toBeNull();

    const text = card.textContent || '';
    const regMatch = text.match(/등록일\\s+(\\d{{4}}\\.\\d{{2}}\\.\\d{{2}})/);
    const dueMatch = text.match(/보관 기한\\s+(\\d{{4}}\\.\\d{{2}}\\.\\d{{2}})/);
    expect(regMatch).not.toBeNull();
    expect(dueMatch).not.toBeNull();

    const [year, month, day] = regMatch[1].split('.').map(Number);
    const expected = new Date(Date.UTC(year, month - 1, day + 30));
    const expectedStr = [
      expected.getUTCFullYear(),
      String(expected.getUTCMonth() + 1).padStart(2, '0'),
      String(expected.getUTCDate()).padStart(2, '0'),
    ].join('.');
    expect(dueMatch[1]).toBe(expectedStr);
  }});
}});
"""
    try:
        test_file.write_text(test_source, encoding="utf-8")
        result = subprocess.run(
            [_npx_executable(), "vitest", "run", f"src/{test_file.name}"],
            cwd=str(FRONTEND_DIR),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, f"화면 테스트 실패:\n{result.stdout}\n{result.stderr}"
    finally:
        if test_file.exists():
            test_file.unlink()
        _stop_server(proc)


def test_AC_002_02_display_retention_due_date_30_days_later(tmp_path):
    db_path = tmp_path / "lost_items.db"
    if not _verify_via_playwright(db_path):
        _verify_via_vitest(db_path)
