import re
from datetime import date, timedelta
from pathlib import Path


def test_AC_002_02_list_screen_displays_retention_due_date(client):
    front_src = Path(__file__).resolve().parent.parent / "frontend" / "src"
    app_src = (front_src / "App.jsx").read_text(encoding="utf-8")
    api_src = (front_src / "api.js").read_text(encoding="utf-8")
    register_src = (front_src / "screens" / "LostItemRegisterScreen.jsx").read_text(encoding="utf-8")
    list_src = (front_src / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")

    # 등록 후 목록 화면으로 전환되어 GET /api/items 결과를 렌더링하는 흐름 확인
    assert "createItem(" in register_src
    assert "onDone();" in register_src
    assert "onDone={() => setScreen('list')}" in app_src
    assert "postJson('/api/items'" in api_src
    assert "request(`/api/items" in api_src
    assert "listItems(" in list_src

    # 목록 화면이 등록일과 보관 기한(retention_due_on)을 표시하는지 확인
    assert re.search(r"<dt>등록일</dt>\s*<dd>\{item\.registered_on\}</dd>", list_src)
    assert re.search(r"<dt>보관 기한</dt>\s*<dd>\{item\.retention_due_on\}</dd>", list_src)

    # 실제 API를 통해 등록된 물건이 목록 조회 시 등록일 + 30일의 보관 기한을 가지는지 확인
    created = client.post(
        "/api/items",
        json={"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
    )
    assert created.status_code == 201

    listed = client.get("/api/items")
    assert listed.status_code == 200
    items = listed.json()["items"]
    assert len(items) == 1

    item = items[0]
    registered_on = date.fromisoformat(item["registered_on"])
    expected_due_on = (registered_on + timedelta(days=30)).isoformat()
    assert item["retention_due_on"] == expected_due_on
