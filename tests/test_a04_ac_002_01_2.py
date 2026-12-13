from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"


def test_AC_002_01_register_screen_submits_item_and_navigates(client):
    register_src = (FRONT / "screens" / "LostItemRegisterScreen.jsx").read_text(encoding="utf-8")
    list_src = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    app_src = (FRONT / "App.jsx").read_text(encoding="utf-8")
    api_src = (FRONT / "api.js").read_text(encoding="utf-8")

    assert "물건 이름 (필수, 50자 이하)" in register_src
    assert "분류 (필수: 전자기기, 지갑·카드, 옷·가방, 기타)" in register_src
    assert "발견 장소 (필수, 50자 이하)" in register_src
    assert "await createItem({" in register_src
    assert "name: name.trim()" in register_src
    assert "category," in register_src
    assert "found_place: foundPlace.trim()" in register_src
    assert "postJson('/api/items', values)" in api_src

    submit_block = register_src.split("await createItem({")[1].split("} catch")[0]
    assert "onDone();" in submit_block
    assert "onDone={() => setScreen('list')}" in app_src
    assert "listItems({ q, category })" in list_src
    assert "data.items.map((item) =>" in list_src
    assert "const STORED = '보관 중';" in list_src
    assert "{item.status}" in list_src

    first = client.post(
        "/api/items",
        json={"name": "기존 우산", "category": "기타", "found_place": "1층 로비"},
    )
    assert first.status_code == 201

    created = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert created.status_code == 201
    created_body = created.json()
    assert created_body["status"] == "보관 중"

    listed = client.get("/api/items")
    assert listed.status_code == 200
    items = listed.json()["items"]
    assert items[0]["id"] == created_body["id"]
    assert items[0]["name"] == "무선 이어폰"
    assert items[0]["category"] == "전자기기"
    assert items[0]["found_place"] == "3층 회의실"
    assert items[0]["status"] == "보관 중"
