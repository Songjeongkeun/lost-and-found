import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT / "frontend"
DIST_DIR = FRONTEND_DIR / "dist"


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait_for_server(base_url: str, timeout: float = 10.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            r = httpx.get(f"{base_url}/health", timeout=1.0)
            if r.status_code == 200:
                return
        except httpx.HTTPError:
            pass
        time.sleep(0.1)
    raise RuntimeError("테스트 서버가 제한 시간 내에 시작되지 않았습니다.")


def _run_playwright_screen_test(tmp_path: Path) -> None:
    from playwright.sync_api import sync_playwright

    port = _find_free_port()
    base_url = f"http://127.0.0.1:{port}"
    db_path = tmp_path / "test_a04_ac_004_03.db"
    env = os.environ.copy()
    env["LOST_ITEMS_DB"] = str(db_path)
    env["FRONTEND_DIST"] = str(DIST_DIR)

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
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        _wait_for_server(base_url)

        stored_res = httpx.post(
            f"{base_url}/api/items",
            json={
                "name": "검정 우산",
                "category": "기타",
                "found_place": "1층 로비",
            },
            timeout=5.0,
        )
        assert stored_res.status_code == 201
        stored_id = stored_res.json()["id"]

        found_res = httpx.post(
            f"{base_url}/api/items",
            json={
                "name": "네이비 후드 집업",
                "category": "옷·가방",
                "found_place": "5층 휴게실",
            },
            timeout=5.0,
        )
        assert found_res.status_code == 201
        found_id = found_res.json()["id"]

        claim_res = httpx.post(
            f"{base_url}/api/items/{found_id}/claim",
            json={"claimed_by": "김민지"},
            timeout=5.0,
        )
        assert claim_res.status_code == 200

        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.goto(base_url, wait_until="networkidle")

                stored_card = page.get_by_test_id(f"item-{stored_id}")
                stored_card.wait_for(state="visible")
                assert "보관 중" in stored_card.inner_text()
                assert stored_card.get_by_role("button", name="되돌리기").count() == 0
                assert stored_card.get_by_role("button", name="주인 찾음").is_visible()

                found_card = page.get_by_test_id(f"item-{found_id}")
                found_card.wait_for(state="visible")
                assert "주인 찾음" in found_card.inner_text()
                assert found_card.get_by_role("button", name="되돌리기").is_visible()
            finally:
                browser.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def _run_vitest_screen_test() -> None:
    npx = shutil.which("npx")
    vitest_bin = FRONTEND_DIR / "node_modules" / ".bin" / "vitest"
    assert vitest_bin.exists() or npx, "화면 테스트 실행 도구(vitest 또는 playwright)가 필요합니다."

    test_jsx = """
import { render, screen, within } from '@testing-library/react';
import '@testing-library/jest-dom/vitest';
import { afterEach, expect, test, vi } from 'vitest';
import LostItemListScreen from './LostItemListScreen.jsx';

afterEach(() => {
  vi.unstubAllGlobals();
});

test('AC-004-03 보관 중인 물건에는 되돌리기 버튼이 나타나지 않는다', async () => {
  const items = [
    {
      id: 101,
      name: '검정 우산',
      category: '기타',
      found_place: '1층 로비',
      description: null,
      registered_on: '2026-12-12',
      retention_due_on: '2027-01-11',
      status: '보관 중',
      claimed_by: null,
      claimed_on: null,
    },
    {
      id: 102,
      name: '네이비 후드 집업',
      category: '옷·가방',
      found_place: '5층 휴게실',
      description: null,
      registered_on: '2026-12-11',
      retention_due_on: '2027-01-10',
      status: '주인 찾음',
      claimed_by: '김민지',
      claimed_on: '2026-12-12',
    },
  ];

  vi.stubGlobal(
    'fetch',
    vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => ({ stored_count: 1, items }),
    }))
  );

  render(<LostItemListScreen onRegister={() => {}} />);
  await screen.findByText('검정 우산');

  const storedCard = within(screen.getByTestId('item-101'));
  expect(storedCard.getByText('보관 중')).toBeInTheDocument();
  expect(storedCard.queryByRole('button', { name: '되돌리기' })).toBeNull();
  expect(storedCard.getByRole('button', { name: '주인 찾음' })).toBeInTheDocument();

  const foundCard = within(screen.getByTestId('item-102'));
  expect(foundCard.getByText('주인 찾음')).toBeInTheDocument();
  expect(foundCard.getByRole('button', { name: '되돌리기' })).toBeInTheDocument();
});
"""
    src_dir = FRONTEND_DIR / "src"
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=src_dir,
        prefix="__ac_004_03_",
        suffix=".test.jsx",
        delete=False,
    ) as tmp_file:
        tmp_file.write(test_jsx)
        temp_test_path = Path(tmp_file.name)

    try:
        cmd = (
            [str(vitest_bin), "run", f"src/{temp_test_path.name}"]
            if vitest_bin.exists()
            else [npx, "vitest", "run", f"src/{temp_test_path.name}"]
        )
        result = subprocess.run(
            cmd,
            cwd=str(FRONTEND_DIR),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, f"화면 테스트 실패:\n{result.stdout}\n{result.stderr}"
    finally:
        temp_test_path.unlink(missing_ok=True)


def test_AC_004_03_hide_revert_button_for_stored_item(tmp_path):
    has_playwright = False
    try:
        import playwright.sync_api  # noqa: F401

        has_playwright = True
    except ImportError:
        has_playwright = False

    if has_playwright and (DIST_DIR / "index.html").is_file():
        _run_playwright_screen_test(tmp_path)
    else:
        _run_vitest_screen_test()
