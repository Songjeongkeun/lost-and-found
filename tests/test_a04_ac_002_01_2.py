from pathlib import Path


def test_AC_002_01_register_screen_submits_and_navigates(client):
    front = Path(__file__).resolve().parent.parent / "frontend" / "src"
    app_src = (front / "App.jsx").read_text(encoding="utf-8")
    register_src = (front / "screens" / "LostItemRegisterScreen.jsx").read_text(encoding="utf-8")
    list_src = (front / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_src = (front / "api.js").read_text(encoding="utf-8")

    # 화면 전환: 목록 화면에서 등록 화면으로 이동하고, 등록 완료 시 목록 화면으로 복귀한다
    assert "onRegister={() => setScreen('register')}" in app_src
    assert "onDone={() => setScreen('list')}" in app_src

    # 등록 화면: 물건 이름, 분류, 발견 장소 입력칸과 등록 제출 시 createItem 호출 후 onDone() 실행
    assert "물건 이름 (필수, 50자 이하)" in register_src
    assert "['전자기기', '지갑·카드', '옷·가방', '기타']" in register_src
    assert "발견 장소 (필수, 50자 이하)" in register_src
    assert 'type="submit"' in register_src
    assert "await createItem({" in register_src
    assert "name: name.trim()" in register_src
    assert "category," in register_src
    assert "found_place: foundPlace.trim()" in register_src
    assert "onDone();" in register_src

    # API 연동 및 목록 화면: 마운트 시 listItems 호출 후 최신 항목부터 상태('보관 중')를 렌더링한다
    assert "postJson('/api/items', values)" in api_src
    assert "listItems({ q, category })" in list_src
    assert "STORED = '보관 중'" in list_src
    assert "data.items.map((item) => (" in list_src
    assert "{item.name}" in list_src
    assert "{item.status}" in list_src

    # 등록 요청과 목록 재조회 시뮬레이션: 새 물건이 목록 맨 위에 '보관 중' 상태로 나타난다
    first_res = client.post(
        "/api/items",
        json={"name": "기존 우산", "category": "기타", "found_place": "1층 로비"},
    )
    assert first_res.status_code == 201

    submit_res = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert submit_res.status_code == 201
    created = submit_res.json()
    assert created["status"] == "보관 중"

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    items = list_res.json()["items"]
    assert items[0]["id"] == created["id"]
    assert items[0]["name"] == "무선 이어폰"
    assert items[0]["category"] == "전자기기"
    assert items[0]["found_place"] == "3층 회의실"
    assert items[0]["status"] == "보관 중"
    assert items[1]["name"] == "기존 우산"
