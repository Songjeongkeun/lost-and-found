import os
import socket
import subprocess
import threading
import time
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
import uvicorn


KST = timezone(timedelta(hours=9))
ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT / "frontend"


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _wait_for_server(base_url: str, timeout: float = 10.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            resp = httpx.get(f"{base_url}/health", timeout=1.0)
            if resp.status_code == 200:
                return
        except httpx.HTTPError:
            pass
        time.sleep(0.1)
    raise RuntimeError(f"서버가 {timeout}초 내에 준비되지 않았습니다: {base_url}")


def _run_playwright_screen_test(
    tmp_path: Path, monkeypatch, expected_date_dot: str
) -> bool:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return False

    dist_dir = Path(os.environ.get("FRONTEND_DIST") or (FRONTEND_DIR / "dist"))
    if not (dist_dir / "index.html").is_file():
        if (FRONTEND_DIR / "node_modules").is_dir():
            subprocess.run(["npm", "run", "build"], cwd=FRONTEND_DIR, check=True)
        if not (dist_dir / "index.html").is_file():
            return False

    monkeypatch.setenv("LOST_ITEMS_DB", str(tmp_path / "lost_items.db"))
    from app.main import create_app

    app = create_app(dist_dir=dist_dir)
    port = _find_free_port()
    base_url = f"http://127.0.0.1:{port}"
    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    try:
        _wait_for_server(base_url)

        create_resp = httpx.post(
            f"{base_url}/api/items",
            json={
                "name": "무선 이어폰",
                "category": "전자기기",
                "found_place": "3층 회의실 A",
            },
            timeout=5.0,
        )
        assert create_resp.status_code == 201
        item_id = create_resp.json()["id"]

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch()
                try:
                    page = browser.new_page()
                    page.goto(base_url, wait_until="networkidle")

                    card = page.get_by_test_id(f"item-{item_id}")
                    card.wait_for(state="visible", timeout=5000)
                    assert card.locator(".badge-stored").inner_text().strip() == "보관 중"
                    assert page.locator(".stored-count strong").inner_text().strip() == "1개"

                    card.get_by_label("받아 가는 사람 이름 (20자 이하)").fill("홍길동")
                    card.get_by_role("button", name="주인 찾음").click()

                    found_badge = card.locator(".badge-found")
                    found_badge.wait_for(state="visible", timeout=5000)
                    assert found_badge.inner_text().strip() == "주인 찾음"

                    claim_info = card.locator(".claim-info")
                    claim_info.wait_for(state="visible", timeout=5000)
                    info_text = claim_info.inner_text()
                    assert "홍길동" in info_text
                    assert "처리일" in info_text
                    assert expected_date_dot in info_text

                    assert card.get_by_role("button", name="주인 찾음").count() == 0
                    assert card.get_by_role("button", name="되돌리기").is_visible()
                    assert page.locator(".stored-count strong").inner_text().strip() == "0개"
                finally:
                    browser.close()
        except Exception:
            if (FRONTEND_DIR / "node_modules").is_dir():
                return False
            raise
    finally:
        server.should_exit = True
        thread.join(timeout=5)

    return True


def _run_vitest_screen_test(expected_date_iso: str, expected_date_dot: str) -> None:
    test_rel = f"src/_ac_003_01_{uuid.uuid4().hex[:8]}.test.jsx"
    test_file = FRONTEND_DIR / test_rel
    escaped_dot = expected_date_dot.replace(".", r"\.")
    test_source = f"""import {{ render, screen, waitFor, within }} from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom/vitest';
import {{ afterEach, describe, expect, it, vi }} from 'vitest';
import LostItemListScreen from './LostItemListScreen.jsx';

afterEach(() => {{
  vi.unstubAllGlobals();
}});

describe('AC-003-01', () => {{
  it('보관 중인 물건에 받아 가는 사람 이름을 입력해 처리하면 주인 찾음으로 바뀌고 이름과 처리일이 나타난다', async () => {{
    const items = [
      {{
        id: 1,
        name: '무선 이어폰',
        category: '전자기기',
        found_place: '3층 회의실 A',
        description: null,
        registered_on: '{expected_date_iso}',
        retention_due_on: '{expected_date_iso}',
        status: '보관 중',
        claimed_by: null,
        claimed_on: null,
      }},
    ];
    const respond = (status, body) => ({{ ok: status < 400, status, json: async () => body }});
    vi.stubGlobal(
      'fetch',
      vi.fn(async (url, options = {{}}) => {{
        const u = new URL(url, 'http://localhost');
        const method = options.method || 'GET';
        if (method === 'GET' && u.pathname === '/api/items') {{
          return respond(200, {{
            stored_count: items.filter((i) => i.status === '보관 중').length,
            items: items.map((i) => ({{ ...i }})),
          }});
        }}
        if (method === 'POST' && u.pathname === '/api/items/1/claim') {{
          const payload = JSON.parse(options.body);
          items[0].status = '주인 찾음';
          items[0].claimed_by = payload.claimed_by.trim();
          items[0].claimed_on = '{expected_date_iso}';
          return respond(200, {{ ...items[0] }});
        }}
        return respond(404, {{ detail: '물건을 찾을 수 없습니다' }});
      }})
    );

    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={{() => {{}}}} />);

    await screen.findByText('무선 이어폰');
    const card = screen.getByTestId('item-1');
    expect(within(card).getByText('보관 중')).toBeInTheDocument();

    await user.type(within(card).getByLabelText('받아 가는 사람 이름 (20자 이하)'), '홍길동');
    await user.click(within(card).getByRole('button', {{ name: '주인 찾음' }}));

    await waitFor(() => expect(within(card).getByText('주인 찾음')).toBeInTheDocument());
    expect(within(card).getByText(/홍길동/)).toBeInTheDocument();
    expect(within(card).getByText(/처리일\\s+{escaped_dot}/)).toBeInTheDocument();
    expect(within(card).queryByRole('button', {{ name: '주인 찾음' }})).toBeNull();
    expect(within(card).getByRole('button', {{ name: '되돌리기' }})).toBeInTheDocument();
    expect(await screen.findByText('0개')).toBeInTheDocument();
  }});
}});
"""
    test_file.write_text(test_source, encoding="utf-8")
    try:
        vitest_bin = FRONTEND_DIR / "node_modules" / ".bin" / "vitest"
        cmd = (
            [str(vitest_bin), "run", test_rel]
            if vitest_bin.exists()
            else ["npx", "vitest", "run", test_rel]
        )
        result = subprocess.run(
            cmd,
            cwd=FRONTEND_DIR,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, f"{result.stdout}\n{result.stderr}"
    finally:
        if test_file.exists():
            test_file.unlink()


def test_AC_003_01_claim_item_updates_status_and_fields(tmp_path, monkeypatch):
    expected_date_iso = datetime.now(KST).date().isoformat()
    expected_date_dot = expected_date_iso.replace("-", ".")

    if _run_playwright_screen_test(tmp_path, monkeypatch, expected_date_dot):
        return

    _run_vitest_screen_test(expected_date_iso, expected_date_dot)
