import socket
import subprocess
import threading
import time
import urllib.request
from pathlib import Path

import uvicorn
from playwright.sync_api import expect, sync_playwright

from app.main import create_app


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait_until_ready(base_url: str, timeout: float = 10.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(f"{base_url}/health", timeout=1.0) as res:
                if res.status == 200:
                    return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("서버가 제한 시간 내에 시작되지 않았습니다.")


def test_AC_002_04_registered_item_persists_after_reload(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parent.parent
    dist_dir = root / "frontend" / "dist"
    if not (dist_dir / "index.html").is_file():
        subprocess.run(["npm", "run", "build"], cwd=root / "frontend", check=True)

    monkeypatch.setenv("LOST_ITEMS_DB", str(tmp_path / "lost_items.db"))
    port = _find_free_port()
    base_url = f"http://127.0.0.1:{port}"

    config = uvicorn.Config(
        create_app(dist_dir=dist_dir),
        host="127.0.0.1",
        port=port,
        log_level="warning",
    )
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    try:
        _wait_until_ready(base_url)

        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.goto(base_url, wait_until="networkidle")

                expect(page.get_by_role("heading", name="분실물 목록")).to_be_visible()
                page.get_by_role("button", name="물건 등록").click()

                expect(page.get_by_role("heading", name="분실물 등록")).to_be_visible()
                page.get_by_label("물건 이름").fill("검정 가죽 지갑")
                page.get_by_label("분류").select_option("지갑·카드")
                page.get_by_label("발견 장소").fill("2층 휴게실")
                page.get_by_label("설명").fill("사원증이 들어 있음")
                page.get_by_role("button", name="등록").click()

                expect(page.get_by_role("heading", name="분실물 목록")).to_be_visible()
                item_card = page.locator("li.card", has_text="검정 가죽 지갑")
                expect(item_card).to_be_visible()
                expect(item_card).to_contain_text("지갑·카드")
                expect(item_card).to_contain_text("보관 중")
                expect(item_card).to_contain_text("2층 휴게실")
                expect(item_card).to_contain_text("사원증이 들어 있음")
                expect(page.locator(".stored-count")).to_contain_text("1개")

                page.reload(wait_until="networkidle")

                expect(page.get_by_role("heading", name="분실물 목록")).to_be_visible()
                reloaded_card = page.locator("li.card", has_text="검정 가죽 지갑")
                expect(reloaded_card).to_be_visible()
                expect(reloaded_card).to_contain_text("지갑·카드")
                expect(reloaded_card).to_contain_text("보관 중")
                expect(reloaded_card).to_contain_text("2층 휴게실")
                expect(reloaded_card).to_contain_text("사원증이 들어 있음")
                expect(page.locator(".stored-count")).to_contain_text("1개")
            finally:
                browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=5)
