from pathlib import Path


def test_AC_001_02_list_screen_search_filters_items(client):
    front = Path(__file__).resolve().parent.parent / "frontend" / "src"
    list_screen = (front / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_js = (front / "api.js").read_text(encoding="utf-8")

    # 화면(SCR-001)에서 검색어 입력칸이 q 상태를 갱신하고, q 변경 시 목록 API를 다시 호출해 결과를 렌더링한다.
    assert "검색어 (물건 이름)" in list_screen
    assert "const [q, setQ] = useState('');" in list_screen
    assert "value={q}" in list_screen
    assert "onChange={(e) => setQ(e.target.value)}" in list_screen
    assert "listItems({ q, category })" in list_screen
    assert "[q, category, reloadKey]" in list_screen
    assert "setData(result);" in list_screen
    assert "data.items.map((item) =>" in list_screen
    assert "{item.name}" in list_screen

    # 프론트엔드 API 클라이언트가 검색어를 쿼리 파라미터 q로 전달한다.
    assert "if (q.trim()) params.set('q', q.trim());" in api_js
    assert "`/api/items${qs ? `?${qs}` : ''}`" in api_js

    # 화면이 호출하는 /api/items?q=... 응답이 물건 이름에 검색어가 포함된 항목만 반환한다.
    assert client.post("/api/items", json={"name": "파란 우산", "category": "기타", "found_place": "로비"}).status_code == 201
    assert client.post("/api/items", json={"name": "가죽 지갑", "category": "지갑·카드", "found_place": "회의실"}).status_code == 201
    assert client.post("/api/items", json={"name": "접이식 우산", "category": "기타", "found_place": "현관"}).status_code == 201
    assert client.post("/api/items", json={"name": "Black Umbrella", "category": "기타", "found_place": "라운지"}).status_code == 201

    resp = client.get("/api/items", params={"q": "우산"})
    assert resp.status_code == 200
    names = [item["name"] for item in resp.json()["items"]]
    assert names == ["접이식 우산", "파란 우산"]
    assert all("우산" in name for name in names)

    resp_en = client.get("/api/items", params={"q": "  umbrella  "})
    assert resp_en.status_code == 200
    assert [item["name"] for item in resp_en.json()["items"]] == ["Black Umbrella"]
