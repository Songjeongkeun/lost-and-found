"""화면 검증: 분류 선택 및 '전체' 복원 (AC-001-03)."""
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


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _start_server(app) -> tuple[uvicorn.Server, threading.Thread, str]:
    port = _free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    server.install_signal_handlers = lambda: None
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    base_url = f"http://127.0.0.1:{port}"
    deadline = time.monotonic() + 10.0
    while time.monotonic() < deadline:
        if not thread.is_alive():
            raise RuntimeError("서버 스레드가 예기치 않게 종료되었습니다.")
        try:
            res = httpx.get(f"{base_url}/health", timeout=0.5)
            if res.status_code == 200:
                return server, thread, base_url
        except httpx.HTTPError:
            pass
        time.sleep(0.05)
    server.should_exit = True
    thread.join(timeout=2)
    raise RuntimeError("테스트 서버가 제한 시간 내에 시작되지 않았습니다.")


def _seed_items(base_url: str) -> list[str]:
    seed = [
        {"name": "노트북 충전기", "category": "전자기기", "found_place": "2층 라운지"},
        {"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실 A"},
        {"name": "검정 카드지갑", "category": "지갑·카드", "found_place": "1층 로비"},
        {"name": "네이비 후드 집업", "category": "옷·가방", "found_place": "5층 휴게실"},
        {"name": "투명 우산", "category": "기타", "found_place": "정문 우산꽂이"},
    ]
    for item in seed:
        res = httpx.post(f"{base_url}/api/items", json=item, timeout=2.0)
        assert res.status_code == 201
    return [item["name"] for item in reversed(seed)]


def _ensure_dist(tmp_path: Path) -> Path:
    default_dist = ROOT / "frontend" / "dist"
    if (default_dist / "index.html").is_file():
        return default_dist
    out_dir = tmp_path / "dist"
    subprocess.run(
        ["npx", "--no-install", "vite", "build", "--outDir", str(out_dir)],
        cwd=ROOT / "frontend",
        check=True,
        capture_output=True,
        text=True,
    )
    return out_dir


def _run_with_playwright(base_url: str, expected_all: list[str]) -> bool:
    try:
        from playwright.sync_api import expect, sync_playwright
    except ImportError:
        return False

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            try:
                page = browser.new_page()
                page.goto(base_url, wait_until="networkidle")

                category_group = page.get_by_role("group", name="분류")
                all_btn = category_group.get_by_role("button", name="전체")
                electronics_btn = category_group.get_by_role("button", name="전자기기")
                wallet_btn = category_group.get_by_role("button", name="지갑·카드")
                card_names = page.locator(".card-name")

                expect(all_btn).to_have_attribute("aria-pressed", "true")
                expect(card_names).to_have_text(expected_all)

                electronics_btn.click()
                expect(electronics_btn).to_have_attribute("aria-pressed", "true")
                expect(all_btn).to_have_attribute("aria-pressed", "false")
                expect(card_names).to_have_text(["무선 이어폰", "노트북 충전기"])

                wallet_btn.click()
                expect(wallet_btn).to_have_attribute("aria-pressed", "true")
                expect(card_names).to_have_text(["검정 카드지갑"])

                all_btn.click()
                expect(all_btn).to_have_attribute("aria-pressed", "true")
                expect(card_names).to_have_text(expected_all)
            finally:
                browser.close()
        return True
    except Exception as exc:
        if "Executable doesn't exist" in str(exc) or "browserType.launch" in str(exc):
            return False
        raise


def _run_with_vitest(base_url: str, expected_all: list[str]) -> None:
    frontend_dir = ROOT / "frontend"
    temp_test = frontend_dir / "src" / f"_tmp_ac_001_03_{uuid.uuid4().hex[:8]}.test.jsx"
    expected_js = "[" + ", ".join(f"'{n}'" for n in expected_all) + "]"
    test_source = f"""
import {{ render, screen, waitFor, within }} from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom/vitest';
import {{ afterEach, beforeEach, expect, it, vi }} from 'vitest';
import LostItemListScreen from './LostItemListScreen.jsx';

const realFetch = globalThis.fetch;

beforeEach(() => {{
  vi.stubGlobal('fetch', (url, options) => {{
    const target = typeof url === 'string' && url.startsWith('/') ? `{base_url}${{url}}` : url;
    return realFetch(target, options);
  }});
}});

afterEach(() => {{
  vi.unstubAllGlobals();
}});

const itemNames = () =>
  screen.getAllByTestId(/^item-/).map((el) => el.querySelector('.card-name').textContent);

it('AC-001-03 분류를 고르면 그 분류의 물건만 나타나고, 전체를 고르면 모든 물건이 다시 나타난다', async () => {{
  const user = userEvent.setup();
  render(<LostItemListScreen onRegister={{() => {{}}}} />);

  await screen.findByText('투명 우산');
  const group = screen.getByRole('group', {{ name: '분류' }});
  const allBtn = within(group).getByRole('button', {{ name: '전체' }});
  const electronicsBtn = within(group).getByRole('button', {{ name: '전자기기' }});
  const walletBtn = within(group).getByRole('button', {{ name: '지갑·카드' }});

  expect(allBtn).toHaveAttribute('aria-pressed', 'true');
  expect(itemNames()).toEqual({expected_js});

  await user.click(electronicsBtn);
  await waitFor(() => expect(itemNames()).toEqual(['무선 이어폰', '노트북 충전기']));
  expect(electronicsBtn).toHaveAttribute('aria-pressed', 'true');
  expect(allBtn).toHaveAttribute('aria-pressed', 'false');

  await user.click(walletBtn);
  await waitFor(() => expect(itemNames()).toEqual(['검정 카드지갑']));
  expect(walletBtn).toHaveAttribute('aria-pressed', 'true');

  await user.click(allBtn);
  await waitFor(() => expect(itemNames()).toEqual({expected_js}));
  expect(allBtn).toHaveAttribute('aria-pressed', 'true');
}});
"""
    temp_test.write_text(test_source, encoding="utf-8")
    try:
        vitest_bin = frontend_dir / "node_modules" / ".bin" / "vitest"
        cmd = [str(vitest_bin), "run", str(temp_test)] if vitest_bin.is_file() else [
            "npx", "--no-install", "vitest", "run", str(temp_test)
        ]
        result = subprocess.run(cmd, cwd=frontend_dir, capture_output=True, text=True)
        assert result.returncode == 0, f"{result.stdout}\n{result.stderr}"
    finally:
        temp_test.unlink(missing_ok=True)


def test_AC_001_03_select_category_and_reset_to_all(tmp_path, monkeypatch):
    db_file = tmp_path / "lost_items.db"
    monkeypatch.setenv("LOST_ITEMS_DB", str(db_file))

    default_dist = ROOT / "frontend" / "dist"
    dist_dir = default_dist if (default_dist / "index.html").is_file() else tmp_path / "missing_dist"
    app = create_app(dist_dir=dist_dir)
    server, thread, base_url = _start_server(app)
    try:
        expected_all = _seed_items(base_url)

        ran_browser = False
        try:
            import playwright  # noqa: F401
            built_dist = _ensure_dist(tmp_path)
            if built_dist != dist_dir:
                server.should_exit = True
                thread.join(timeout=5)
                app = create_app(dist_dir=built_dist)
                server, thread, base_url = _start_server(app)
            ran_browser = _run_with_playwright(base_url, expected_all)
        except ImportError:
            ran_browser = False

        if not ran_browser:
            _run_with_vitest(base_url, expected_all)
    finally:
        server.should_exit = True
        thread.join(timeout=5)
