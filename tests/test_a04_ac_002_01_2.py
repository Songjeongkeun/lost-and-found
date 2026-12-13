from pathlib import Path


FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"


def test_AC_002_01_register_screen_submits_item(client):
    register_src = (FRONT / "screens" / "LostItemRegisterScreen.jsx").read_text(encoding="utf-8")
    list_src = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    app_src = (FRONT / "App.jsx").read_text(encoding="utf-8")
    api_src = (FRONT / "api.js").read_text(encoding="utf-8")

    # 1. 등록 화면에 물건 이름, 분류, 발견 장소 입력칸과 등록 제출 로직이 있다.
    assert "물건 이름 (필수, 50자 이하)" in register_src
    assert "분류 (필수: 전자기기, 지갑·카드, 옷·가방, 기타)" in register_src
    assert "발견 장소 (필수, 50자 이하)" in register_src
    assert "createItem({" in register_src
    assert "name: name.trim()" in register_src
    assert "category," in register_src
    assert "found_place: foundPlace.trim()" in register_src
    assert "onDone();" in register_src

    # 2. 등록 성공 시 목록 화면으로 전환되어 목록 API를 다시 조회하고 최근 등록 순으로 상태 배지를 표시한다.
    assert "onDone={() => setScreen('list')}" in app_src
    assert "listItems({ q, category })" in list_src
    assert "data.items.map((item) =>" in list_src
    assert "const STORED = '보관 중';" in list_src
    assert "{item.status}" in list_src
    assert "postJson('/api/items', values)" in api_src
    assert "request(`/api/items" in api_src

    # 3. 기존 물건이 있을 때 등록 화면과 동일한 payload로 등록하면 목록 맨 위에 '보관 중' 상태로 나타난다.
    first = client.post(
        "/api/items",
        json={"name": "기존 우산", "category": "기타", "found_place": "1층 로비", "description": ""},
    )
    assert first.status_code == 201

    created = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실", "description": ""},
    )
    assert created.status_code == 201
    created_item = created.json()
    assert created_item["status"] == "보관 중"

    listed = client.get("/api/items")
    assert listed.status_code == 200
    items = listed.json()["items"]
    assert len(items) == 2
    assert items[0]["id"] == created_item["id"]
    assert items[0]["name"] == "무선 이어폰"
    assert items[0]["category"] == "전자기기"
    assert items[0]["found_place"] == "3층 회의실"
    assert items[0]["status"] == "보관 중"
