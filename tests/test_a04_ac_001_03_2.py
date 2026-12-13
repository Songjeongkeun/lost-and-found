from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"


def test_AC_001_03_list_screen_category_select_and_all(client):
    list_src = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_src = (FRONT / "api.js").read_text(encoding="utf-8")

    # 화면: '전체'를 기본값으로 하는 분류 select가 있고 선택 변경 시 category 상태로 재조회한다
    assert "['전체', '전자기기', '지갑·카드', '옷·가방', '기타']" in list_src
    assert "useState('전체')" in list_src
    assert "<select value={category} onChange={(e) => setCategory(e.target.value)}>" in list_src
    assert "CATEGORIES.map((c) => (" in list_src
    assert "<option key={c} value={c}>" in list_src
    assert "listItems({ q, category })" in list_src
    assert "setData(result)" in list_src
    assert "[q, category, reloadKey]" in list_src
    assert "data.items.map((item) => (" in list_src

    # API 클라이언트: 특정 분류 선택 시 category 쿼리를 보내고 '전체' 선택 시 필터 없이 요청한다
    assert "if (category && category !== '전체') params.set('category', category);" in api_src
    assert "return request(`/api/items${qs ? `?${qs}` : ''}`);" in api_src

    # 화면이 호출하는 API 동작 검증: 분류 선택 시 해당 분류만, '전체' 선택 시 모든 물건 반환
    client.post("/api/items", json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층"})
    client.post("/api/items", json={"name": "가죽 지갑", "category": "지갑·카드", "found_place": "로비"})

    selected = client.get("/api/items", params={"category": "전자기기"})
    assert selected.status_code == 200
    assert [item["name"] for item in selected.json()["items"]] == ["무선 이어폰"]

    all_items = client.get("/api/items")
    assert all_items.status_code == 200
    assert [item["name"] for item in all_items.json()["items"]] == ["가죽 지갑", "무선 이어폰"]
