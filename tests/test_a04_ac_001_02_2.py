import os
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app


def test_AC_001_02_list_screen_search_input_filters_items():
    root = Path(__file__).resolve().parent.parent
    front_src = root / "frontend" / "src"
    list_screen = (front_src / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_js = (front_src / "api.js").read_text(encoding="utf-8")

    assert "검색어 (물건 이름)" in list_screen
    assert "const [q, setQ] = useState('');" in list_screen
    assert "value={q}" in list_screen
    assert "onChange={(e) => setQ(e.target.value)}" in list_screen

    assert "listItems({ q, category })" in list_screen
    assert "setData(result);" in list_screen
    assert "[q, category, reloadKey]" in list_screen
    assert "data.items.map((item) =>" in list_screen
    assert "{item.name}" in list_screen

    assert "if (q.trim()) params.set('q', q.trim());" in api_js
    assert "/api/items" in api_js

    prev_db = os.environ.get("LOST_ITEMS_DB")
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["LOST_ITEMS_DB"] = str(Path(tmp) / "test.db")
        try:
            client = TestClient(create_app(dist_dir=Path(tmp) / "no-dist"))
            client.post("/api/items", json={"name": "검정 우산", "category": "기타", "found_place": "로비"})
            client.post("/api/items", json={"name": "파란 우산", "category": "기타", "found_place": "회의실"})
            client.post("/api/items", json={"name": "가죽 지갑", "category": "지갑·카드", "found_place": "식당"})

            resp = client.get("/api/items", params={"q": "우산"})
            assert resp.status_code == 200
            names = [item["name"] for item in resp.json()["items"]]
            assert names == ["파란 우산", "검정 우산"]
            assert "가죽 지갑" not in names
        finally:
            if prev_db is None:
                os.environ.pop("LOST_ITEMS_DB", None)
            else:
                os.environ["LOST_ITEMS_DB"] = prev_db
