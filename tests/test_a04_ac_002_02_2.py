from datetime import date, timedelta
from pathlib import Path


def test_AC_002_02_list_screen_displays_retention_due_on(client):
    front_dir = Path(__file__).resolve().parent.parent / "frontend" / "src"
    list_screen = (front_dir / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    register_screen = (front_dir / "screens" / "LostItemRegisterScreen.jsx").read_text(encoding="utf-8")
    api_js = (front_dir / "api.js").read_text(encoding="utf-8")

    # 목록 화면이 서버 목록 API(listItems)로부터 받은 등록일과 보관 기한을 표시한다.
    assert "listItems(" in list_screen
    assert "<dt>등록일</dt>" in list_screen
    assert "<dd>{item.registered_on}</dd>" in list_screen
    assert "<dt>보관 기한</dt>" in list_screen
    assert "<dd>{item.retention_due_on}</dd>" in list_screen

    # 등록 화면은 보관 기한을 직접 보내지 않고 서버가 계산한 값을 목록 조회로 보여 준다.
    assert "retention_due_on" not in register_screen
    assert "registered_on" not in register_screen
    assert "postJson('/api/items', values)" in api_js
    assert "`/api/items" in api_js

    # 물건 등록 후 목록 화면이 조회하는 API 응답에서 보관 기한이 등록일 + 30일인지 검증한다.
    created = client.post(
        "/api/items",
        json={"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
    )
    assert created.status_code == 201

    items = client.get("/api/items").json()["items"]
    assert len(items) == 1
    item = items[0]
    registered_on = date.fromisoformat(item["registered_on"])
    assert item["retention_due_on"] == (registered_on + timedelta(days=30)).isoformat()
