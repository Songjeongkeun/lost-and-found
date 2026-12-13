from pathlib import Path
import re
import socket
import threading
import time

import httpx
import uvicorn

from app.main import create_app

ROOT = Path(__file__).resolve().parent.parent
FRONT_SRC = ROOT / "frontend" / "src"
DIST_INDEX = ROOT / "frontend" / "dist" / "index.html"


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _seed_items(client) -> None:
    items = [
        {"name": "무선 이어폰", "category": "전자기기", "found_place": "회의실"},
        {"name": "가죽 지갑", "category": "지갑·카드", "found_place": "로비"},
        {"name": "검정 우산", "category": "기타", "found_place": "현관"},
    ]
    for payload in items:
        res = client.post("/api/items", json=payload)
        assert res.status_code == 201


def test_AC_001_03_list_screen_category_filter_and_all(client):
    _seed_items(client)

    try:
        from playwright.sync_api import expect, sync_playwright
        has_playwright = True
    except ImportError:
        has_playwright = False

    if has_playwright and DIST_INDEX.is_file():
        port = _find_free_port()
        app = create_app(dist_dir=ROOT / "frontend" / "dist")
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
                time.sleep(0.05)
            else:
                raise RuntimeError("테스트 서버가 시간 내에 시작되지 않았습니다")

            with sync_playwright() as p:
                browser = p.chromium.launch()
                try:
                    page = browser.new_page()
                    page.goto(base_url)

                    item_names = page.locator(".item-name")
                    expect(item_names).to_have_text(["검정 우산", "가죽 지갑", "무선 이어폰"])

                    category_select = page.locator(".filters select")
                    expect(category_select).to_have_value("전체")

                    category_select.select_option("전자기기")
                    expect(item_names).to_have_text(["무선 이어폰"])
                    expect(page.locator(".item")).to_have_count(1)

                    category_select.select_option("지갑·카드")
                    expect(item_names).to_have_text(["가죽 지갑"])
                    expect(page.locator(".item")).to_have_count(1)

                    category_select.select_option("전체")
                    expect(item_names).to_have_text(["검정 우산", "가죽 지갑", "무선 이어폰"])
                    expect(page.locator(".item")).to_have_count(3)
                finally:
                    browser.close()
        finally:
            server.should_exit = True
            thread.join(timeout=5)
        return

    list_src = (FRONT_SRC / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_src = (FRONT_SRC / "api.js").read_text(encoding="utf-8")

    assert "const CATEGORIES = ['전체', '전자기기', '지갑·카드', '옷·가방', '기타'];" in list_src
    assert "const [category, setCategory] = useState('전체');" in list_src
    assert re.search(
        r"<select\s+value=\{category\}\s+onChange=\{\(e\)\s*=>\s*setCategory\(e\.target\.value\)\}>",
        list_src,
    )
    assert "CATEGORIES.map((c) => (" in list_src
    assert "<option key={c} value={c}>" in list_src
    assert "listItems({ q, category })" in list_src
    assert "setData(result);" in list_src
    assert "[q, category, reloadKey]" in list_src
    assert "if (category && category !== '전체') params.set('category', category);" in api_src

    all_initial = client.get("/api/items").json()
    assert [i["name"] for i in all_initial["items"]] == ["검정 우산", "가죽 지갑", "무선 이어폰"]

    electronics = client.get("/api/items", params={"category": "전자기기"}).json()
    assert [i["name"] for i in electronics["items"]] == ["무선 이어폰"]

    wallets = client.get("/api/items", params={"category": "지갑·카드"}).json()
    assert [i["name"] for i in wallets["items"]] == ["가죽 지갑"]

    all_again = client.get("/api/items", params={"category": "전체"}).json()
    assert [i["name"] for i in all_again["items"]] == ["검정 우산", "가죽 지갑", "무선 이어폰"]
