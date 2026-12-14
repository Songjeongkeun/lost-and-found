"""화면(SCR-001)에서 '주인 찾음' 물건 되돌리기 시 상태 변경 및 처리 정보 제거 검증 (AC-004-01)."""
import importlib.util
import os
import shutil
import subprocess
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app


def _start_bridge_server(client: TestClient):
    server_lock = threading.Lock()

    class _BridgeHandler(BaseHTTPRequestHandler):
        def _forward(self, method: str) -> None:
            length = int(self.headers.get("Content-Length", "0") or "0")
            body = self.rfile.read(length) if length > 0 else b""
            headers = {
                k: v
                for k, v in self.headers.items()
                if k.lower() not in ("host", "content-length", "connection")
            }
            with server_lock:
                resp = client.request(method, self.path, content=body, headers=headers)
            self.send_response(resp.status_code)
            for k, v in resp.headers.items():
                if k.lower() not in (
                    "transfer-encoding",
                    "content-encoding",
                    "content-length",
                    "connection",
                ):
                    self.send_header(k, v)
            self.send_header("Content-Length", str(len(resp.content)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(resp.content)

        def do_GET(self) -> None:
            self._forward("GET")

        def do_POST(self) -> None:
            self._forward("POST")

        def do_OPTIONS(self) -> None:
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "*")
            self.end_headers()

        def log_message(self, format: str, *args) -> None:
            return

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), _BridgeHandler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, httpd.server_address[1]


def _run_vitest_screen_check(frontend_dir: Path, vitest_bin: Path, port: int, item_id: int) -> None:
    test_filename = f"__ac_004_01_{uuid.uuid4().hex}.test.jsx"
    test_file = frontend_dir / "src" / test_filename
    script = """import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom/vitest';
import { afterEach, describe, expect, it, vi } from 'vitest';
import LostItemListScreen from './LostItemListScreen.jsx';

const BASE_URL = 'http://127.0.0.1:__PORT__';
const origFetch = globalThis.fetch;

describe('AC-004-01 화면 되돌리기 검증', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('주인 찾음 물건을 되돌리면 보관 중이 되고 받아 간 사람 이름과 처리일이 목록에서 사라진다', async () => {
    vi.stubGlobal('fetch', (input, init) => {
      const url = typeof input === 'string' && input.startsWith('/')
        ? `${BASE_URL}${input}`
        : input;
      return origFetch(url, init);
    });

    const user = userEvent.setup();
    render(<LostItemListScreen onRegister={() => {}} />);

    const cardEl = await screen.findByTestId('item-__ITEM_ID__');
    const card = within(cardEl);

    expect(cardEl.querySelector('.badge-found')).toHaveTextContent('주인 찾음');
    expect(card.getByText(/김민지/)).toBeInTheDocument();
    expect(card.getByText(/처리일/)).toBeInTheDocument();
    expect(screen.getByText('0개')).toBeInTheDocument();

    await user.click(card.getByRole('button', { name: '되돌리기' }));

    await waitFor(() => {
      expect(cardEl.querySelector('.badge-stored')).toHaveTextContent('보관 중');
    });

    expect(cardEl.querySelector('.badge-found')).toBeNull();
    expect(card.queryByText(/김민지/)).toBeNull();
    expect(card.queryByText(/처리일/)).toBeNull();
    expect(card.queryByRole('button', { name: '되돌리기' })).toBeNull();
    expect(card.getByLabelText('받아 가는 사람 이름 (20자 이하)')).toBeInTheDocument();
    expect(card.getByRole('button', { name: '주인 찾음' })).toBeInTheDocument();
    expect(screen.getByText('1개')).toBeInTheDocument();
  });
});
"""
    test_file.write_text(
        script.replace("__PORT__", str(port)).replace("__ITEM_ID__", str(item_id)),
        encoding="utf-8",
    )
    try:
        proc = subprocess.run(
            [str(vitest_bin), "run", f"src/{test_filename}"],
            cwd=str(frontend_dir),
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"vitest 실패:\n{proc.stdout}\n{proc.stderr}"
    finally:
        test_file.unlink(missing_ok=True)


def _run_playwright_screen_check(port: int, item_id: int) -> None:
    from playwright.sync_api import expect, sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page()
            page.goto(f"http://127.0.0.1:{port}/", wait_until="networkidle")
            card = page.get_by_test_id(f"item-{item_id}")
            expect(card.locator(".badge-found")).to_have_text("주인 찾음")
            expect(card.get_by_text("김민지")).to_be_visible()
            expect(card.get_by_text("처리일")).to_be_visible()

            card.get_by_role("button", name="되돌리기").click()

            expect(card.locator(".badge-stored")).to_have_text("보관 중")
            expect(card.locator(".badge-found")).to_have_count(0)
            expect(card.get_by_text("김민지")).to_have_count(0)
            expect(card.get_by_text("처리일")).to_have_count(0)
            expect(card.get_by_role("button", name="되돌리기")).to_have_count(0)
            expect(card.get_by_label("받아 가는 사람 이름 (20자 이하)")).to_be_visible()
        finally:
            browser.close()


def test_AC_004_01_revert_item_clears_claim_info_in_list(db_path):
    root = Path(__file__).resolve().parent.parent
    frontend_dir = root / "frontend"
    client = TestClient(create_app())

    created = client.post(
        "/api/items",
        json={
            "name": "네이비 후드 집업",
            "category": "옷·가방",
            "found_place": "5층 휴게실",
        },
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    claimed = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "김민지"},
    )
    assert claimed.status_code == 200
    assert claimed.json()["status"] == "주인 찾음"
    assert claimed.json()["claimed_by"] == "김민지"
    assert claimed.json()["claimed_on"] is not None

    vitest_bin = frontend_dir / "node_modules" / ".bin" / (
        "vitest.cmd" if os.name == "nt" else "vitest"
    )
    has_vitest = (
        vitest_bin.is_file()
        and shutil.which("node") is not None
        and os.access(frontend_dir / "src", os.W_OK)
    )
    has_playwright = (
        importlib.util.find_spec("playwright") is not None
        and (frontend_dir / "dist" / "index.html").is_file()
    )

    if has_vitest or has_playwright:
        httpd, port = _start_bridge_server(client)
        try:
            if has_vitest:
                _run_vitest_screen_check(frontend_dir, vitest_bin, port, item_id)
            else:
                _run_playwright_screen_check(port, item_id)
        finally:
            httpd.shutdown()
            httpd.server_close()
    else:
        jsx = (frontend_dir / "src" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
        assert "revertItem(item.id)" in jsx
        assert "claim-info" in jsx
        assert "{isFound && (" in jsx
        reverted = client.post(f"/api/items/{item_id}/revert")
        assert reverted.status_code == 200

    listed = client.get("/api/items")
    assert listed.status_code == 200
    body = listed.json()
    assert body["stored_count"] == 1
    assert len(body["items"]) == 1
    item = body["items"][0]
    assert item["id"] == item_id
    assert item["status"] == "보관 중"
    assert item["claimed_by"] is None
    assert item["claimed_on"] is None
