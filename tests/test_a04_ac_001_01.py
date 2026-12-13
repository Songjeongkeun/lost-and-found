def test_AC_001_01_list_items_recent_first_with_fields(client):
    first = client.post(
        "/api/items",
        json={"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
    )
    assert first.status_code == 201
    first_id = first.json()["id"]

    second = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert second.status_code == 201
    second_id = second.json()["id"]

    third = client.post(
        "/api/items",
        json={"name": "사원증 지갑", "category": "지갑·카드", "found_place": "구내식당"},
    )
    assert third.status_code == 201
    third_id = third.json()["id"]

    claim_resp = client.post(f"/api/items/{first_id}/claim", json={"claimed_by": "홍길동"})
    assert claim_resp.status_code == 200

    res = client.get("/api/items")
    assert res.status_code == 200
    body = res.json()

    assert body["stored_count"] == 2
    items = body["items"]
    assert len(items) == 3
    assert [item["id"] for item in items] == [third_id, second_id, first_id]

    expected = [
        ("사원증 지갑", "지갑·카드", "구내식당", "보관 중"),
        ("무선 이어폰", "전자기기", "3층 회의실", "보관 중"),
        ("검정 우산", "기타", "1층 로비", "주인 찾음"),
    ]
    for item, (name, category, found_place, status) in zip(items, expected):
        assert item["name"] == name
        assert item["category"] == category
        assert item["found_place"] == found_place
        assert item["registered_on"]
        assert item["status"] == status
