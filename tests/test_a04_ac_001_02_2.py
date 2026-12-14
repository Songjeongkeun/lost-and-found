import os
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

ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT / "frontend"
DIST_DIR = FRONTEND_DIR / "dist"


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _ensure_frontend_built() -> bool:
    if (DIST_DIR / "index.html").is_file():
        return True
    npm_cmd = shutil.which("npm")
    if npm_cmd and (FRONTEND_DIR / "node_modules").is_dir():
        subprocess.run([npm_cmd, "run", "build"], cwd=FRONTEND_DIR, check=True)
        return (DIST_DIR / "index.html").is_file()
    return False


def _run_with_playwright(base_url: str) -> None:
    from playwright.sync_api import expect, sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page()
            page.goto(base_url, wait_until="networkidle")

            cards = page.locator(".card-name")
            expect(cards).to_have_count(3)
            expect(page.get_by_text("무선 이어폰 USB")).to_be_visible()
            expect(page.get_by_text("검정 카드지갑")).to_be_visible()
            expect(page.get_by_text("노트북 충전기")).to_be_visible()

            search_input = page.get_by_label("검색어 (물건 이름)")

            search_input.fill("지갑")
            expect(cards).to_have_count(1)
            expect(page.get_by_text("검정 카드지갑")).to_be_visible()
            expect(page.get_by_text("무선 이어폰 USB")).to_have_count(0)
            expect(page.get_by_text("노트북 충전기")).to_have_count(0)

            search_input.fill("usb")
            expect(cards).to_have_count(1)
            expect(page.get_by_text("무선 이어폰 USB")).to_be_visible()
            expect(page.get_by_text("검정 카드지갑")).to_have_count(0)
            expect(page.get_by_text("노트북 충전기")).to_have_count(0)

            search_input.fill("")
            expect(cards).to_have_count(3)
        finally:
            browser.close()


def _run_with_vitest() -> None:
    npx_cmd = shutil.which("npx")
    if not npx_cmd or not (FRONTEND_DIR / "node_modules").is_dir():
        pytest.fail("화면 테스트를 실행할 Playwright 또는 프론트엔드 테스트 환경이 없습니다.")

    temp_test = FRONTEND_DIR / "src" / "__ac_001_02_search_screen.test.jsx"
    temp_test.write_text(
        """
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom/vitest';
import { afterEach, describe, expect, it, vi } from 'vitest';
import LostItemListScreen from './LostItemListScreen.jsx';

const SEED = [
  {
    id: 1,
    name: '노트북 충전기',
    category: '전자기기',
    found_place: '2층 라운지',
    description: null,
    registered_on: '2026-12-09',
    retention_due_on: '2027-01-08',
    status: '보관 중',
    claimed_by: null,
    claimed_on: null,
  },
  {
    id: 2,
    name: '검정 카드지갑',
    category: '지갑·카드',
    found_place: '1층 로비',
    description: null,
    registered_on: '2026-12-12',
    retention_due_on: '2027-01-11',
    status: '보관 중',
    claimed_by: null,
    claimed_on: null,
  },
  {
    id: 3,
    name: '무선 이어폰 USB',
    category: '전자기기',
    found_place: '3층 회의실 A',
    description: null,
    registered_on: '2026-12-13',
    retention_due_on: '2027-01-12',
    status: '보관 중',
    claimed_by: null,
    claimed_on: null,
  },
];

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('AC-001-02 검색어 필터링', () => {
  it('검색어를 입력하면 물건 이름에 그 글자가 들어 있는 물건만 나타난다', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (url) => {
        const u = new URL(url, 'http://localhost');
        const q = (u.searchParams.get('q') || '').trim().toLowerCase();
        const items = SEED.filter((item) => item.name.toLowerCase().includes(q)).sort(
          (a, b) => b.id - a.id
        );
        return {
          ok: true,
          status: 200,
          json: async () => ({ stored_count: SEED.length, items }),
        };
      })
    );

    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={() => {}} />);

    await screen.findByText('무선 이어폰 USB');
    const names = () =>
      screen.getAllByTestId(/^item-/).map((el) => el.querySelector('.card-name').textContent);

    expect(names()).toEqual(['무선 이어폰 USB', '검정 카드지갑', '노트북 충전기']);

    const searchInput = screen.getByLabelText('검색어 (물건 이름)');
    await user.type(searchInput, '지갑');
    await waitFor(() => expect(names()).toEqual(['검정 카드지갑']));

    await user.clear(searchInput);
    await user.type(searchInput, 'usb');
    await waitFor(() => expect(names()).toEqual(['무선 이어폰 USB']));

    await user.clear(searchInput);
    await waitFor(() => expect(names()).toHaveLength(3));
  });
});
""".lstrip(),
        encoding="utf-8",
    )
    try:
        result = subprocess.run(
            [npx_cmd, "vitest", "run", f"src/{temp_test.name}"],
            cwd=FRONTEND_DIR,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, f"Vitest 실패:\n{result.stdout}\n{result.stderr}"
    finally:
        temp_test.unlink(missing_ok=True)


def test_AC_001_02_filter_items_by_search_input(db_path):
    try:
        import playwright  # noqa: F401

        has_playwright = True
    except ImportError:
        has_playwright = False

    if not has_playwright or not _ensure_frontend_built():
        _run_with_vitest()
        return

    app = create_app(dist_dir=DIST_DIR)
    port = _find_free_port()
    base_url = f"http://127.0.0.1:{port}"
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    try:
        deadline = time.monotonic() + 10.0
        while time.monotonic() < deadline:
            try:
                if httpx.get(f"{base_url}/health", timeout=0.5).status_code == 200:
                    break
            except httpx.HTTPError:
                time.sleep(0.1)
        else:
            pytest.fail("테스트용 웹 서버가 제시간에 시작되지 않았습니다.")

        for payload in (
            {"name": "노트북 충전기", "category": "전자기기", "found_place": "2층 라운지"},
            {"name": "검정 카드지갑", "category": "지갑·카드", "found_place": "1층 로비"},
            {"name": "무선 이어폰 USB", "category": "전자기기", "found_place": "3층 회의실 A"},
        ):
            resp = httpx.post(f"{base_url}/api/items", json=payload, timeout=2.0)
            assert resp.status_code == 201

        _run_with_playwright(base_url)
    finally:
        server.should_exit = True
        thread.join(timeout=5)
        os.environ.pop("LOST_ITEMS_DB", None)
        assert db_path is not None
