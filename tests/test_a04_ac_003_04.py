import os
import socket
import subprocess
import threading
import time
from pathlib import Path

import httpx
import uvicorn
from playwright.sync_api import expect, sync_playwright

from app.main import create_app


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _ensure_frontend_dist() -> Path:
    env_dist = os.environ.get("FRONTEND_DIST")
    if env_dist:
        return Path(env_dist)

    root = Path(__file__).resolve().parent.parent
    frontend_dir = root / "frontend"
    dist_dir = frontend_dir / "dist"
    if not (dist_dir / "index.html").is_file():
        if not (frontend_dir / "node_modules").is_dir():
            subprocess.run(["npm", "install"], cwd=frontend_dir, check=True)
        subprocess.run(["npm", "run", "build"], cwd=frontend_dir, check=True)
    return dist_dir


def test_AC_003_04_claimed_item_persists_after_reload(tmp_path, monkeypatch):
    monkeypatch.setenv("LOST_ITEMS_DB", str(tmp_path / "lost_items.db"))
    dist_dir = _ensure_frontend_dist()

    port = _find_free_port()
    app = create_app(dist_dir=dist_dir)
    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    base_url = f"http://127.0.0.1:{port}"
    try:
        deadline = time.monotonic() + 10.0
        while time.monotonic() < deadline:
            try:
                if httpx.get(f"{base_url}/health", timeout=0.5).status_code == 200:
                    break
            except httpx.HTTPError:
                pass
            time.sleep(0.1)
        else:
            raise RuntimeError("서버가 시간 내에 시작되지 않았습니다")

        created = httpx.post(
            f"{base_url}/api/items",
            json={
                "name": "무선 이어폰",
                "category": "전자기기",
                "found_place": "3층 회의실 A",
            },
            timeout=5.0,
        )
        assert created.status_code == 201
        item_id = created.json()["id"]

        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.goto(base_url)

                card = page.get_by_test_id(f"item-{item_id}")
                expect(card).to_be_visible()
                expect(card.locator(".card-name")).to_have_text("무선 이어폰")
                expect(card.locator(".badge-stored")).to_have_text("보관 중")

                card.get_by_label("받아 가는 사람 이름 (20자 이하)").fill("홍길동")
                card.get_by_role("button", name="주인 찾음").click()

                expect(card.locator(".badge-found")).to_have_text("주인 찾음")
                expect(card.locator(".claim-info")).to_contain_text("홍길동")
                expect(card.get_by_role("button", name="되돌리기")).to_be_visible()

                page.reload()

                reloaded_card = page.get_by_test_id(f"item-{item_id}")
                expect(reloaded_card).to_be_visible()
                expect(reloaded_card.locator(".card-name")).to_have_text("무선 이어폰")
                expect(reloaded_card.locator(".badge-found")).to_have_text("주인 찾음")
                expect(reloaded_card.locator(".claim-info")).to_contain_text("홍길동")
                expect(reloaded_card.get_by_role("button", name="주인 찾음")).to_have_count(0)
                expect(reloaded_card.get_by_role("button", name="되돌리기")).to_be_visible()
            finally:
                browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=5)
