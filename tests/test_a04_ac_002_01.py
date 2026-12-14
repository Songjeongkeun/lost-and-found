def test_AC_002_01_register_item_with_stored_status(client):
    first_res = client.post(
        "/api/items",
        json={
            "name": "검정 우산",
            "category": "기타",
            "found_place": "1층 로비",
        },
    )
    assert first_res.status_code == 201

    res = client.post(
        "/api/items",
        json={
            "name": "무선 이어폰",
            "category": "전자기기",
            "found_place": "3층 회의실 A",
        },
    )
    assert res.status_code == 201
    created = res.json()
    assert created["name"] == "무선 이어폰"
    assert created["category"] == "전자기기"
    assert created["found_place"] == "3층 회의실 A"
    assert created["status"] == "보관 중"
    assert created["claimed_by"] is None
    assert created["claimed_on"] is None

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    data = list_res.json()
    assert data["stored_count"] == 2
    assert len(data["items"]) == 2

    top_item = data["items"][0]
    assert top_item["id"] == created["id"]
    assert top_item["name"] == "무선 이어폰"
    assert top_item["category"] == "전자기기"
    assert top_item["found_place"] == "3층 회의실 A"
    assert top_item["status"] == "보관 중"
