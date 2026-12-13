import socket
import threading
import time
from pathlib import Path

import httpx
import uvicorn

from app.main import create_app

ROOT = Path(__file__).resolve().parent.parent
FRONT = ROOT / "frontend" / "src"
DIST = ROOT / "frontend" / "dist"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait_health(base_url: str) -> None:
    deadline = time.monotonic() + 5.0
    while time.monotonic() < deadline:
        try:
            r = httpx.get(f"{base_url}/health", timeout=0.5)
            if r.status_code == 200:
                return
        except httpx.HTTPError:
            pass
        time.sleep(0.05)
    raise RuntimeError("서버가 시작되지 않았습니다")


def test_AC_001_02_list_screen_search_filters_items(db_path, client):
    browser = None
    playwright_cm = None
    expect = None
    if (DIST / "index.html").is_file():
        try:
            from playwright.sync_api import expect as pw_expect, sync_playwright

            playwright_cm = sync_playwright().start()
            browser = playwright_cm.chromium.launch()
            expect = pw_expect
        except Exception:
            if playwright_cm is not None:
                playwright_cm.stop()
                playwright_cm = None
            browser = None

    if browser is not None:
        port = _free_port()
        base_url = f"http://127.0.0.1:{port}"
        server = uvicorn.Server(
            uvicorn.Config(
                create_app(dist_dir=DIST),
                host="127.0.0.1",
                port=port,
                log_level="warning",
            )
        )
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()
        try:
            _wait_health(base_url)
            for name in ("검정 우산", "파란 가방", "Black Umbrella"):
                res = httpx.post(
                    f"{base_url}/api/items",
                    json={"name": name, "category": "기타", "found_place": "로비"},
                )
                assert res.status_code == 201

            page = browser.new_page()
            page.goto(base_url)

            names_locator = page.locator(".item-name")
            expect(names_locator).to_have_text(
                ["Black Umbrella", "파란 가방", "검정 우산"]
            )

            search_input = page.get_by_label("검색어 (물건 이름)")
            search_input.fill("우산")
            expect(names_locator).to_have_text(["검정 우산"])

            search_input.fill("umbrella")
            expect(names_locator).to_have_text(["Black Umbrella"])

            search_input.fill("")
            expect(names_locator).to_have_text(
                ["Black Umbrella", "파란 가방", "검정 우산"]
            )
        finally:
            browser.close()
            playwright_cm.stop()
            server.should_exit = True
            thread.join(timeout=5)
        return

    list_screen = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_js = (FRONT / "api.js").read_text(encoding="utf-8")

    assert "검색어 (물건 이름)" in list_screen
    assert "value={q}" in list_screen
    assert "setQ(e.target.value)" in list_screen
    assert "listItems({ q, category })" in list_screen
    assert "[q, category, reloadKey]" in list_screen
    assert "setData(result)" in list_screen
    assert "data.items.map((item) =>" in list_screen
    assert "{item.name}" in list_screen
    assert "params.set('q', q.trim())" in api_js
    assert "/api/items" in api_js

    for name in ("검정 우산", "파란 가방", "Black Umbrella"):
        res = client.post(
            "/api/items",
            json={"name": name, "category": "기타", "found_place": "로비"},
        )
        assert res.status_code == 201

    ko_filtered = client.get("/api/items", params={"q": "우산"}).json()["items"]
    assert [item["name"] for item in ko_filtered] == ["검정 우산"]

    en_filtered = client.get("/api/items", params={"q": "umbrella"}).json()["items"]
    assert [item["name"] for item in en_filtered] == ["Black Umbrella"]

    unfiltered = client.get("/api/items").json()["items"]
    assert [item["name"] for item in unfiltered] == [
        "Black Umbrella",
        "파란 가방",
        "검정 우산",
    ]
