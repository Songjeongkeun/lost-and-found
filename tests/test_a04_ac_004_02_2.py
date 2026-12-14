import os
import shutil
import socket
import subprocess
import threading
import time
import uuid
from pathlib import Path

import httpx
import pytest
import uvicorn

from app.main import create_app

ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT / "frontend"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _start_server(app, port: int):
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    server.install_signal_handlers = lambda: None
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    base_url = f"http://127.0.0.1:{port}"
    deadline = time.monotonic() + 10.0
    while time.monotonic() < deadline:
        if not thread.is_alive():
            raise RuntimeError("테스트 서버가 시작 중 종료되었습니다.")
        try:
            r = httpx.get(f"{base_url}/health", timeout=0.5)
            if r.status_code == 200:
                return server, thread, base_url
        except httpx.HTTPError:
            pass
        time.sleep(0.05)

    server.should_exit = True
    thread.join(timeout=5)
    raise RuntimeError("테스트 서버 준비 시간이 초과되었습니다.")


def _run_with_playwright(base_url: str, item_id: int) -> bool:
    try:
        from playwright.sync_api import expect, sync_playwright
    except ImportError:
        return False

    dist_index = FRONTEND_DIR / "dist" / "index.html"
    if not dist_index.is_file():
        npm_cmd = shutil.which("npm.cmd" if os.name == "nt" else "npm") or shutil.which("npm")
        if npm_cmd and (FRONTEND_DIR / "node_modules").is_dir():
            build = subprocess.run([npm_cmd, "run", "build"], cwd=FRONTEND_DIR, check=False)
            if build.returncode != 0 or not dist_index.is_file():
                return False
        else:
            return False

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception:
            return False
        try:
            page = browser.new_page()
            page.goto(base_url, wait_until="networkidle")

            card = page.get_by_test_id(f"item-{item_id}")
            expect(card).to_contain_text("네이비 후드 집업")
            expect(card.locator(".badge-found")).to_have_text("주인 찾음")
            expect(card.locator(".claim-info")).to_contain_text("김민지")

            card.get_by_role("button", name="되돌리기").click()

            expect(card.locator(".badge-stored")).to_have_text("보관 중")
            expect(card.locator(".badge-found")).to_have_count(0)
            expect(card).not_to_contain_text("김민지")
            expect(card).not_to_contain_text("처리일")

            claimer_input = card.get_by_label("받아 가는 사람 이름 (20자 이하)")
            claimer_input.fill("이서연")
            card.get_by_role("button", name="주인 찾음").click()

            expect(card.locator(".badge-found")).to_have_text("주인 찾음")
            expect(card.locator(".claim-info")).to_contain_text("이서연")
            expect(card.locator(".claim-info")).to_contain_text("처리일")
            expect(card.get_by_role("button", name="되돌리기")).to_be_visible()
            expect(card.get_by_role("button", name="주인 찾음")).to_have_count(0)
        finally:
            browser.close()
    return True


def _run_with_vitest(base_url: str, item_id: int) -> None:
    npx_cmd = shutil.which("npx.cmd" if os.name == "nt" else "npx") or shutil.which("npx")
    if not npx_cmd or not (FRONTEND_DIR / "node_modules").is_dir():
        pytest.fail("화면 테스트를 실행할 Playwright 또는 frontend/node_modules 환경이 없습니다.")

    temp_name = f"__tmp_ac_004_02_{uuid.uuid4().hex}.test.jsx"
    temp_file = FRONTEND_DIR / "src" / temp_name
    test_source = f"""
import {{ render, screen, waitFor, within }} from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom/vitest';
import {{ afterEach, describe, expect, it, vi }} from 'vitest';
import LostItemListScreen from './LostItemListScreen.jsx';

describe('AC-004-02 UI reclaim reverted item', () => {{
  afterEach(() => {{
    vi.unstubAllGlobals();
  }});

  it('되돌린 물건을 화면에서 다시 주인 찾음 처리할 수 있다', async () => {{
    const baseUrl = process.env.TEST_API_BASE_URL;
    const realFetch = globalThis.fetch.bind(globalThis);
    vi.stubGlobal('fetch', (url, options) => {{
      const target = typeof url === 'string' && url.startsWith('/') ? `${{baseUrl}}${{url}}` : url;
      return realFetch(target, options);
    }});

    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={{() => {{}}}} />);

    await screen.findByText('네이비 후드 집업');
    const card = screen.getByTestId('item-{item_id}');
    expect(card.querySelector('.badge-found')).toHaveTextContent('주인 찾음');
    expect(within(card).getByText(/김민지/)).toBeInTheDocument();

    await user.click(within(card).getByRole('button', {{ name: '되돌리기' }}));

    await waitFor(() => expect(card.querySelector('.badge-stored')).toHaveTextContent('보관 중'));
    expect(within(card).queryByText(/김민지/)).toBeNull();
    expect(within(card).queryByText(/처리일/)).toBeNull();

    const input = await within(card).findByLabelText('받아 가는 사람 이름 (20자 이하)');
    await user.type(input, '이서연');
    await user.click(within(card).getByRole('button', {{ name: '주인 찾음' }}));

    await waitFor(() => expect(within(card).getByText(/이서연/)).toBeInTheDocument());
    expect(card.querySelector('.badge-found')).toHaveTextContent('주인 찾음');
    expect(within(card).getByText(/처리일/)).toBeInTheDocument();
    expect(within(card).getByRole('button', {{ name: '되돌리기' }})).toBeInTheDocument();
    expect(within(card).queryByRole('button', {{ name: '주인 찾음' }})).toBeNull();
  }});
}});
""".lstrip()

    temp_file.write_text(test_source, encoding="utf-8")
    try:
        env = {**os.environ, "TEST_API_BASE_URL": base_url}
        proc = subprocess.run(
            [npx_cmd, "vitest", "run", f"src/{temp_name}"],
            cwd=FRONTEND_DIR,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"Vitest 실행 실패:\n{proc.stdout}\n{proc.stderr}"
    finally:
        temp_file.unlink(missing_ok=True)


def test_AC_004_02_reclaim_reverted_item_in_ui(tmp_path, monkeypatch):
    monkeypatch.setenv("LOST_ITEMS_DB", str(tmp_path / "lost_items.db"))
    port = _free_port()
    server, thread, base_url = _start_server(create_app(), port)

    try:
        created = httpx.post(
            f"{base_url}/api/items",
            json={
                "name": "네이비 후드 집업",
                "category": "옷·가방",
                "found_place": "5층 휴게실",
            },
            timeout=5.0,
        )
        assert created.status_code == 201
        item_id = created.json()["id"]

        claimed = httpx.post(
            f"{base_url}/api/items/{item_id}/claim",
            json={"claimed_by": "김민지"},
            timeout=5.0,
        )
        assert claimed.status_code == 200

        if not _run_with_playwright(base_url, item_id):
            _run_with_vitest(base_url, item_id)

        listed = httpx.get(f"{base_url}/api/items", timeout=5.0)
        assert listed.status_code == 200
        items = [i for i in listed.json()["items"] if i["id"] == item_id]
        assert len(items) == 1
        assert items[0]["status"] == "주인 찾음"
        assert items[0]["claimed_by"] == "이서연"
        assert items[0]["claimed_on"] is not None
    finally:
        server.should_exit = True
        thread.join(timeout=5)
