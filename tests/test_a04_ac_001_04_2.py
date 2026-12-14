import os
import shutil
import socket
import subprocess
import threading
import time
import uuid
from pathlib import Path

import httpx
import uvicorn

from app.main import create_app

ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT / "frontend"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _try_launch_browser():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None, None

    pw = sync_playwright().start()
    try:
        browser = pw.chromium.launch()
        return pw, browser
    except Exception:
        pw.stop()
        return None, None


def _run_playwright_screen_test(dist_dir: Path, pw, browser) -> None:
    port = _free_port()
    base_url = f"http://127.0.0.1:{port}"
    app = create_app(dist_dir=dist_dir)
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    try:
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            try:
                if httpx.get(f"{base_url}/health", timeout=1.0).status_code == 200:
                    break
            except httpx.HTTPError:
                time.sleep(0.05)
        else:
            raise AssertionError("서버가 제시간에 시작되지 않았습니다")

        res = httpx.post(
            f"{base_url}/api/items",
            json={
                "name": "무선 이어폰",
                "category": "전자기기",
                "found_place": "3층 회의실 A",
            },
            timeout=2.0,
        )
        assert res.status_code == 201

        page = browser.new_page()
        page.goto(base_url, wait_until="networkidle")
        page.get_by_text("무선 이어폰").wait_for(state="visible", timeout=5000)

        empty_message = page.get_by_text("조건에 맞는 물건이 없습니다")
        assert not empty_message.is_visible()

        search_input = page.get_by_label("검색어 (물건 이름)")
        search_input.fill("없는물건")
        empty_message.wait_for(state="visible", timeout=5000)
        assert empty_message.is_visible()

        search_input.fill("")
        page.get_by_text("무선 이어폰").wait_for(state="visible", timeout=5000)

        page.get_by_role("button", name="지갑·카드").click()
        empty_message.wait_for(state="visible", timeout=5000)
        assert empty_message.is_visible()
    finally:
        browser.close()
        pw.stop()
        server.should_exit = True
        thread.join(timeout=5)


def _run_vitest_screen_test() -> None:
    tmp_name = f"_tmp_ac_001_04_{uuid.uuid4().hex[:8]}.test.jsx"
    tmp_file = FRONTEND_DIR / "src" / tmp_name
    test_source = """
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom/vitest';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import LostItemListScreen from './LostItemListScreen.jsx';

const SEED_ITEMS = [
  {
    id: 1,
    name: '무선 이어폰',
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

beforeEach(() => {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url) => {
      const u = new URL(url, 'http://localhost');
      const q = (u.searchParams.get('q') || '').toLowerCase();
      const cat = u.searchParams.get('category');
      const items = SEED_ITEMS.filter(
        (item) => item.name.toLowerCase().includes(q) && (!cat || item.category === cat)
      );
      return {
        ok: true,
        status: 200,
        json: async () => ({
          stored_count: SEED_ITEMS.length,
          items,
        }),
      };
    })
  );
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('AC-001-04 빈 결과 메시지 화면 검증', () => {
  it('검색이나 분류 선택 결과가 없으면 안내 문구를 보여 준다', async () => {
    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={() => {}} />);

    await screen.findByText('무선 이어폰');
    expect(screen.queryByText('조건에 맞는 물건이 없습니다')).toBeNull();

    const searchInput = screen.getByLabelText('검색어 (물건 이름)');
    await user.type(searchInput, '없는물건');
    expect(await screen.findByText('조건에 맞는 물건이 없습니다')).toBeInTheDocument();

    await user.clear(searchInput);
    await screen.findByText('무선 이어폰');

    await user.click(screen.getByRole('button', { name: '지갑·카드' }));
    expect(await screen.findByText('조건에 맞는 물건이 없습니다')).toBeInTheDocument();
  });
});
""".lstrip()

    vitest_bin = FRONTEND_DIR / "node_modules" / ".bin" / (
        "vitest.cmd" if os.name == "nt" else "vitest"
    )
    if vitest_bin.exists():
        cmd = [str(vitest_bin), "run", f"src/{tmp_name}"]
    else:
        npx = shutil.which("npx")
        assert npx is not None, "화면 테스트를 실행할 Playwright 또는 Vitest 환경이 필요합니다"
        cmd = [npx, "--no-install", "vitest", "run", f"src/{tmp_name}"]

    tmp_file.write_text(test_source, encoding="utf-8")
    try:
        result = subprocess.run(
            cmd,
            cwd=FRONTEND_DIR,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, f"화면 테스트 실패:\n{result.stdout}\n{result.stderr}"
    finally:
        tmp_file.unlink(missing_ok=True)


def test_AC_001_04_show_empty_result_message(db_path):
    dist_dir = Path(os.environ.get("FRONTEND_DIST") or (FRONTEND_DIR / "dist"))
    if (dist_dir / "index.html").is_file():
        pw, browser = _try_launch_browser()
        if browser is not None:
            _run_playwright_screen_test(dist_dir, pw, browser)
            return

    _run_vitest_screen_test()
