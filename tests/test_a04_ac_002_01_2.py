import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent.parent


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _ensure_frontend_dist(root: Path) -> Path:
    frontend_dir = root / "frontend"
    dist_dir = frontend_dir / "dist"
    if not (dist_dir / "index.html").is_file():
        if not (frontend_dir / "node_modules").is_dir():
            subprocess.run(["npm", "install"], cwd=str(frontend_dir), check=True)
        subprocess.run(["npm", "run", "build"], cwd=str(frontend_dir), check=True)
    return dist_dir


def _wait_for_server(base_url: str, proc: subprocess.Popen, timeout: float = 10.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
            raise RuntimeError(f"서버가 조기 종료되었습니다: {stderr}")
        try:
            r = httpx.get(f"{base_url}/health", timeout=1.0)
            if r.status_code == 200:
                return
        except httpx.HTTPError:
            pass
        time.sleep(0.1)
    raise TimeoutError("서버가 제한 시간 내에 시작되지 않았습니다")


def test_AC_002_01_register_item_appears_at_top_as_stored(tmp_path):
    dist_dir = _ensure_frontend_dist(ROOT)
    port = _free_port()
    base_url = f"http://127.0.0.1:{port}"

    env = os.environ.copy()
    env["LOST_ITEMS_DB"] = str(tmp_path / "lost_items.db")
    env["FRONTEND_DIST"] = str(dist_dir)

    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        _wait_for_server(base_url, proc)

        seed_res = httpx.post(
            f"{base_url}/api/items",
            json={"name": "기존 우산", "category": "기타", "found_place": "1층 로비"},
            timeout=5.0,
        )
        assert seed_res.status_code == 201

        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page()
                page.goto(base_url, wait_until="networkidle")

                page.get_by_role("heading", name="분실물 목록").wait_for()
                page.get_by_text("기존 우산").wait_for()

                page.get_by_role("button", name="물건 등록").click()
                page.get_by_role("heading", name="분실물 등록").wait_for()

                page.get_by_label("물건 이름").fill("검정 지갑")
                page.get_by_label("분류").select_option("지갑·카드")
                page.get_by_label("발견 장소").fill("2층 휴게실")
                page.get_by_role("button", name="등록").click()

                page.get_by_role("heading", name="분실물 목록").wait_for()
                items = page.locator("ul.item-list > li")
                expect(items).to_have_count(2)

                top_item = items.first
                expect(top_item.locator(".card-name")).to_have_text("검정 지갑")
                expect(top_item.locator(".badge-category")).to_have_text("지갑·카드")
                expect(top_item).to_contain_text("발견 장소")
                expect(top_item).to_contain_text("2층 휴게실")
                expect(top_item.locator(".badge-stored")).to_have_text("보관 중")
                expect(items.nth(1).locator(".card-name")).to_have_text("기존 우산")
            finally:
                browser.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
