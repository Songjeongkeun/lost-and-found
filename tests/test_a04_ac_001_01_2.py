from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"


def test_AC_001_01_list_screen_displays_item_fields(client):
    app_src = (FRONT / "App.jsx").read_text(encoding="utf-8")
    api_src = (FRONT / "api.js").read_text(encoding="utf-8")
    list_src = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")

    # 첫 화면이 분실물 목록 화면이고, 기본 전체 목록을 서버에서 조회해 그대로 렌더링한다
    assert "useState('list')" in app_src
    assert "<LostItemListScreen" in app_src
    assert "useState('')" in list_src
    assert "useState('전체')" in list_src
    assert "listItems({ q, category })" in list_src
    assert "`/api/items${qs ? `?${qs}` : ''}`" in api_src
    assert "분실물 목록 (최근 등록 순)" in list_src
    assert "data.items.map((item) =>" in list_src
    assert ".reverse(" not in list_src and ".sort(" not in list_src

    # 화면에 물건 이름, 분류, 발견 장소, 등록일, 보관 상태가 모두 표시된다
    for snippet in (
        "{item.name}",
        "<dt>분류</dt>",
        "{item.category}",
        "<dt>발견 장소</dt>",
        "{item.found_place}",
        "<dt>등록일</dt>",
        "{item.registered_on}",
        "{item.status}",
    ):
        assert snippet in list_src

    # 실제 목록 API가 모든 등록 물건을 필수 필드와 함께 최근 등록 순으로 내려준다
    first = client.post(
        "/api/items",
        json={"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
    )
    second = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
    )
    third = client.post(
        "/api/items",
        json={"name": "갈색 지갑", "category": "지갑·카드", "found_place": "구내식당"},
    )
    assert first.status_code == 201
    assert second.status_code == 201
    assert third.status_code == 201

    claim = client.post(
        f"/api/items/{first.json()['id']}/claim",
        json={"claimed_by": "김사과"},
    )
    assert claim.status_code == 200

    res = client.get("/api/items")
    assert res.status_code == 200
    items = res.json()["items"]

    assert [item["name"] for item in items] == ["갈색 지갑", "무선 이어폰", "검정 우산"]
    assert [item["category"] for item in items] == ["지갑·카드", "전자기기", "기타"]
    assert [item["found_place"] for item in items] == ["구내식당", "3층 회의실", "1층 로비"]
    assert [item["status"] for item in items] == ["보관 중", "보관 중", "주인 찾음"]
    for item in items:
        assert item["registered_on"]
