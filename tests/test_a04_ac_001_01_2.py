from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"


def test_AC_001_01_list_screen_renders_item_fields(client):
    list_src = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_src = (FRONT / "api.js").read_text(encoding="utf-8")
    app_src = (FRONT / "App.jsx").read_text(encoding="utf-8")

    # 초기 화면으로 분실물 목록 화면을 렌더링하고 /api/items를 조회한다
    assert "useState('list')" in app_src
    assert "<LostItemListScreen" in app_src
    assert "export function listItems" in api_src
    assert "/api/items" in api_src
    assert "listItems({ q, category })" in list_src
    assert "setData(result);" in list_src

    # 서버가 반환한 최근 등록 순 목록 순서를 변경하지 않고 모든 물건을 렌더링한다
    assert 'aria-label="분실물 목록 (최근 등록 순)"' in list_src
    assert "data.items.map((item) =>" in list_src
    assert ".reverse(" not in list_src
    assert ".sort(" not in list_src

    # 물건별 필수 표시 필드(물건 이름, 분류, 발견 장소, 등록일, 보관 상태)를 렌더링한다
    assert "{item.name}" in list_src
    assert "<dt>분류</dt>" in list_src and "{item.category}" in list_src
    assert "<dt>발견 장소</dt>" in list_src and "{item.found_place}" in list_src
    assert "<dt>등록일</dt>" in list_src and "{item.registered_on}" in list_src
    assert "{item.status}" in list_src

    # 목록 화면이 호출하는 /api/items 응답에 모든 물건이 최신 순으로 모든 필드와 함께 포함된다
    r1 = client.post(
        "/api/items",
        json={"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
    )
    r2 = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
    )
    r3 = client.post(
        "/api/items",
        json={"name": "가죽 지갑", "category": "지갑·카드", "found_place": "2층 휴게실"},
    )
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r3.status_code == 201

    claim_res = client.post(
        f"/api/items/{r1.json()['id']}/claim",
        json={"claimed_by": "홍길동"},
    )
    assert claim_res.status_code == 200

    res = client.get("/api/items")
    assert res.status_code == 200
    items = res.json()["items"]
    assert [item["name"] for item in items] == ["가죽 지갑", "무선 이어폰", "검정 우산"]
    assert [item["status"] for item in items] == ["보관 중", "보관 중", "주인 찾음"]
    for item in items:
        for field in ("name", "category", "found_place", "registered_on", "status"):
            assert item[field]
