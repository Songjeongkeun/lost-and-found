import importlib.util
import shutil
import socket
import subprocess
import threading
import time
from pathlib import Path

import httpx
import pytest
import uvicorn

from app.main import create_app

ROOT_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT_DIR / "frontend"

VITEST_SOURCE = """import { cleanup, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom/vitest';
import { afterEach, describe, expect, it, vi } from 'vitest';
import LostItemRegisterScreen from './LostItemRegisterScreen.jsx';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe('AC-002-03', () => {
  it('물건 이름이나 발견 장소가 비어 있으면 등록되지 않는다', async () => {
    const user = userEvent.setup();
    const fetchMock = vi.fn(async () => ({
      ok: true,
      status: 201,
      json: async () => ({ id: 1 }),
    }));
    vi.stubGlobal('fetch', fetchMock);
    const onDone = vi.fn();

    render(<LostItemRegisterScreen onDone={onDone} />);

    await user.click(screen.getByRole('button', { name: '등록' }));
    expect(screen.getByText('물건 이름을 입력해 주세요')).toBeInTheDocument();
    expect(screen.getByText('발견 장소를 입력해 주세요')).toBeInTheDocument();
    expect(fetchMock).not.toHaveBeenCalled();
    expect(onDone).not.toHaveBeenCalled();

    await user.type(screen.getByLabelText('물건 이름'), '   ');
    await user.type(screen.getByLabelText('발견 장소'), '1층 로비');
    await user.click(screen.getByRole('button', { name: '등록' }));
    expect(screen.getByText('물건 이름을 입력해 주세요')).toBeInTheDocument();
    expect(screen.queryByText('발견 장소를 입력해 주세요')).toBeNull();
    expect(fetchMock).not.toHaveBeenCalled();
    expect(onDone).not.toHaveBeenCalled();

    await user.clear(screen.getByLabelText('물건 이름'));
    await user.type(screen.getByLabelText('물건 이름'), '검정 우산');
    await user.clear(screen.getByLabelText('발견 장소'));
    await user.type(screen.getByLabelText('발견 장소'), '   ');
    await user.click(screen.getByRole('button', { name: '등록' }));
    expect(screen.queryByText('물건 이름을 입력해 주세요')).toBeNull();
    expect(screen.getByText('발견 장소를 입력해 주세요')).toBeInTheDocument();
    expect(fetchMock).not.toHaveBeenCalled();
    expect(onDone).not.toHaveBeenCalled();
  });
});
"""


def _run_playwright_ui_test(tmp_path: Path, monkeypatch) -> bool:
    dist_dir = FRONTEND_DIR / "dist"
    if not (dist_dir / "index.html").is_file():
        return False
    if importlib.util.find_spec("playwright") is None:
        return False

    from playwright.sync_api import sync_playwright

    monkeypatch.setenv("LOST_ITEMS_DB", str(tmp_path / "ui_test.db"))
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    app = create_app(dist_dir=dist_dir)
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    base_url = f"http://127.0.0.1:{port}"
    try:
        deadline = time.monotonic() + 10.0
        while time.monotonic() < deadline:
            try:
                resp = httpx.get(f"{base_url}/health", timeout=0.5)
                if resp.status_code == 200:
                    break
            except httpx.HTTPError:
                time.sleep(0.1)
        else:
            raise AssertionError("테스트 서버가 기동되지 않았습니다")

        try:
            pw_cm = sync_playwright()
            pw = pw_cm.__enter__()
            browser = pw.chromium.launch(headless=True)
        except Exception:
            return False

        try:
            page = browser.new_page()
            post_requests = []
            page.on(
                "request",
                lambda req: post_requests.append(req.url)
                if req.method == "POST" and "/api/items" in req.url
                else None,
            )

            page.goto(base_url)
            page.get_by_role("button", name="물건 등록").click()
            page.get_by_role("heading", name="분실물 등록").wait_for()

            page.get_by_role("button", name="등록").click()
            assert page.locator("p.error", has_text="물건 이름을 입력해 주세요").is_visible()
            assert page.locator("p.error", has_text="발견 장소를 입력해 주세요").is_visible()
            assert page.get_by_role("heading", name="분실물 등록").is_visible()
            assert post_requests == []

            page.get_by_label("물건 이름").fill("   ")
            page.get_by_label("발견 장소").fill("1층 로비")
            page.get_by_role("button", name="등록").click()
            assert page.locator("p.error", has_text="물건 이름을 입력해 주세요").is_visible()
            assert page.locator("p.error", has_text="발견 장소를 입력해 주세요").count() == 0
            assert page.get_by_role("heading", name="분실물 등록").is_visible()
            assert post_requests == []

            page.get_by_label("물건 이름").fill("검정 우산")
            page.get_by_label("발견 장소").fill("   ")
            page.get_by_role("button", name="등록").click()
            assert page.locator("p.error", has_text="물건 이름을 입력해 주세요").count() == 0
            assert page.locator("p.error", has_text="발견 장소를 입력해 주세요").is_visible()
            assert page.get_by_role("heading", name="분실물 등록").is_visible()
            assert post_requests == []

            items_resp = httpx.get(f"{base_url}/api/items", timeout=2.0)
            assert items_resp.status_code == 200
            assert items_resp.json()["items"] == []
        finally:
            browser.close()
            pw_cm.__exit__(None, None, None)
    finally:
        server.should_exit = True
        thread.join(timeout=5.0)

    return True


def _run_vitest_ui_test() -> bool:
    vitest_bin = FRONTEND_DIR / "node_modules" / ".bin" / "vitest"
    vitest_cmd = FRONTEND_DIR / "node_modules" / ".bin" / "vitest.cmd"
    npx_path = shutil.which("npx")
    if not ((vitest_bin.exists() or vitest_cmd.exists()) and npx_path):
        return False

    temp_test_file = FRONTEND_DIR / "src" / "_a04_ac_002_03_2.test.jsx"
    temp_test_file.write_text(VITEST_SOURCE, encoding="utf-8")
    try:
        result = subprocess.run(
            [npx_path, "vitest", "run", "src/_a04_ac_002_03_2.test.jsx"],
            cwd=FRONTEND_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        assert result.returncode == 0, f"화면 테스트 실패:\n{result.stdout}\n{result.stderr}"
    finally:
        temp_test_file.unlink(missing_ok=True)

    return True


def test_AC_002_03_prevent_register_when_required_fields_empty(tmp_path, monkeypatch):
    if _run_playwright_ui_test(tmp_path, monkeypatch):
        return
    if _run_vitest_ui_test():
        return
    pytest.fail("화면 테스트를 실행할 수 있는 환경(Playwright+dist 또는 frontend Vitest)이 준비되지 않았습니다.")
