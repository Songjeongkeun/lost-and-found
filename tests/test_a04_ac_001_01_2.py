import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx
from fastapi.testclient import TestClient

from app.main import create_app

ROOT = Path(__file__).resolve().parent.parent


def _get_sync_playwright():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None
    return sync_playwright


def _run_playwright_check(browser, db_path, dist_dir: Path) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    env = os.environ.copy()
    if db_path:
        env["LOST_ITEMS_DB"] = str(db_path)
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
            "--log-level",
            "warning",
        ],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    try:
        base_url = f"http://127.0.0.1:{port}"
        deadline = time.monotonic() + 10.0
        ready = False
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                break
            try:
                if httpx.get(f"{base_url}/health", timeout=0.5).status_code == 200:
                    ready = True
                    break
            except httpx.HTTPError:
                time.sleep(0.1)

        assert ready, (
            "Server failed to start: "
            + (proc.stderr.read().decode(errors="replace") if proc.poll() is not None else "timeout")
        )

        first_res = httpx.post(
            f"{base_url}/api/items",
            json={"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
            timeout=5.0,
        )
        assert first_res.status_code == 201
        first_claimed = httpx.post(
            f"{base_url}/api/items/{first_res.json()['id']}/claim",
            json={"claimed_by": "김철수"},
            timeout=5.0,
        )
        assert first_claimed.status_code == 200

        second_res = httpx.post(
            f"{base_url}/api/items",
            json={"name": "가죽 지갑", "category": "지갑·카드", "found_place": "2층 카페"},
            timeout=5.0,
        )
        assert second_res.status_code == 201

        third_res = httpx.post(
            f"{base_url}/api/items",
            json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실 A"},
            timeout=5.0,
        )
        assert third_res.status_code == 201

        expected_items = [third_res.json(), second_res.json(), first_claimed.json()]

        page = browser.new_page()
        try:
            page.goto(base_url, wait_until="networkidle")
            cards = page.locator("li[data-testid^='item-']")
            cards.nth(2).wait_for(state="visible", timeout=5000)
            assert cards.count() == 3

            displayed_names = page.locator("li[data-testid^='item-'] .card-name").all_inner_texts()
            assert [name.strip() for name in displayed_names] == [
                "무선 이어폰",
                "가죽 지갑",
                "검정 우산",
            ]

            for item in expected_items:
                card = page.get_by_test_id(f"item-{item['id']}")
                assert card.locator(".card-name").inner_text().strip() == item["name"]
                assert card.locator(".badge-category").inner_text().strip() == item["category"]
                status_badge = card.locator(".badge-stored, .badge-found")
                assert status_badge.inner_text().strip() == item["status"]
                card_text = card.inner_text()
                assert re.search(rf"발견 장소\s+{re.escape(item['found_place'])}", card_text)
                expected_date = item["registered_on"].replace("-", ".")
                assert re.search(rf"등록일\s+{re.escape(expected_date)}", card_text)
        finally:
            page.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)


def _run_vitest_check() -> None:
    client = TestClient(create_app())
    first_res = client.post(
        "/api/items",
        json={"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
    )
    assert first_res.status_code == 201
    first_claimed = client.post(
        f"/api/items/{first_res.json()['id']}/claim",
        json={"claimed_by": "김철수"},
    )
    assert first_claimed.status_code == 200

    second_res = client.post(
        "/api/items",
        json={"name": "가죽 지갑", "category": "지갑·카드", "found_place": "2층 카페"},
    )
    assert second_res.status_code == 201

    third_res = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실 A"},
    )
    assert third_res.status_code == 201

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    payload = list_res.json()
    assert len(payload["items"]) == 3

    frontend_dir = ROOT / "frontend"
    src_dir = frontend_dir / "src"
    test_body = """import { render, screen, within } from '@testing-library/react';
import '@testing-library/jest-dom/vitest';
import { afterEach, describe, expect, it, vi } from 'vitest';
import LostItemListScreen from './LostItemListScreen.jsx';

const PAYLOAD = __PAYLOAD_JSON__;

function escapeRegExp(text) {
  return String(text).replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&');
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('AC-001-01 화면 검증', () => {
  it('등록된 모든 물건이 필드와 함께 최근 등록 순으로 표시된다', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => ({
        ok: true,
        status: 200,
        json: async () => PAYLOAD,
      }))
    );

    render(<LostItemListScreen onRegister={() => {}} />);
    await screen.findByText('무선 이어폰');

    const cards = screen.getAllByTestId(/^item-/);
    expect(cards).toHaveLength(3);
    expect(cards.map((el) => el.querySelector('.card-name').textContent)).toEqual([
      '무선 이어폰',
      '가죽 지갑',
      '검정 우산',
    ]);

    for (const item of PAYLOAD.items) {
      const card = within(screen.getByTestId(`item-${item.id}`));
      expect(card.getByText(item.name)).toBeInTheDocument();
      expect(card.getByText(item.category)).toBeInTheDocument();
      expect(card.getByText(item.status)).toBeInTheDocument();
      expect(
        card.getByText(new RegExp(`발견 장소\\\\s+${escapeRegExp(item.found_place)}`))
      ).toBeInTheDocument();
      const formattedDate = item.registered_on.replaceAll('-', '.');
      expect(
        card.getByText(new RegExp(`등록일\\\\s+${escapeRegExp(formattedDate)}`))
      ).toBeInTheDocument();
    }
  });
});
""".replace("__PAYLOAD_JSON__", json.dumps(payload, ensure_ascii=False))

    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".test.jsx",
        prefix="_tmp_a04_ac_001_01_",
        dir=src_dir,
        encoding="utf-8",
        delete=False,
    ) as tmp:
        tmp.write(test_body)
        temp_path = Path(tmp.name)

    try:
        vitest_bin = frontend_dir / "node_modules" / ".bin" / "vitest"
        rel_test_path = f"src/{temp_path.name}"
        cmd = (
            [str(vitest_bin), "run", rel_test_path]
            if vitest_bin.exists()
            else ["npm", "test", "--", rel_test_path]
        )
        result = subprocess.run(cmd, cwd=str(frontend_dir), capture_output=True, text=True)
        assert result.returncode == 0, f"Vitest failed:\n{result.stdout}\n{result.stderr}"
    finally:
        temp_path.unlink(missing_ok=True)


def test_AC_001_01_display_items_with_fields_newest_first(db_path):
    dist_dir = Path(os.environ.get("FRONTEND_DIST") or (ROOT / "frontend" / "dist"))
    if (dist_dir / "index.html").is_file():
        sync_playwright = _get_sync_playwright()
        if sync_playwright is not None:
            with sync_playwright() as p:
                browser = None
                try:
                    browser = p.chromium.launch(headless=True)
                except Exception:
                    browser = None

                if browser is not None:
                    try:
                        _run_playwright_check(browser, db_path, dist_dir)
                    finally:
                        browser.close()
                    return

    _run_vitest_check()
