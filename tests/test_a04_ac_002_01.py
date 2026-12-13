def test_AC_002_01_create_item_appears_top_as_stored(client):
    first = client.post(
        "/api/items",
        json={"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
    )
    assert first.status_code == 201

    created = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert created.status_code == 201
    created_body = created.json()
    assert created_body["name"] == "무선 이어폰"
    assert created_body["category"] == "전자기기"
    assert created_body["found_place"] == "3층 회의실"
    assert created_body["status"] == "보관 중"
    assert created_body["claimed_by"] is None
    assert created_body["claimed_on"] is None

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    list_body = list_res.json()
    assert list_body["stored_count"] == 2
    assert len(list_body["items"]) == 2

    top_item = list_body["items"][0]
    assert top_item["id"] == created_body["id"]
    assert top_item["name"] == "무선 이어폰"
    assert top_item["category"] == "전자기기"
    assert top_item["found_place"] == "3층 회의실"
    assert top_item["status"] == "보관 중"
    assert list_body["items"][1]["id"] == first.json()["id"]
