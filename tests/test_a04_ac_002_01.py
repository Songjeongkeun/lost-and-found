def test_AC_002_01_create_item_stored_at_top_of_list(client):
    first_resp = client.post(
        "/api/items",
        json={"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
    )
    assert first_resp.status_code == 201

    create_resp = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["name"] == "무선 이어폰"
    assert created["category"] == "전자기기"
    assert created["found_place"] == "3층 회의실"
    assert created["status"] == "보관 중"
    assert created["claimed_by"] is None
    assert created["claimed_on"] is None

    list_resp = client.get("/api/items")
    assert list_resp.status_code == 200
    body = list_resp.json()
    assert body["stored_count"] == 2
    assert len(body["items"]) == 2

    top_item = body["items"][0]
    assert top_item["id"] == created["id"]
    assert top_item["name"] == "무선 이어폰"
    assert top_item["category"] == "전자기기"
    assert top_item["found_place"] == "3층 회의실"
    assert top_item["status"] == "보관 중"
