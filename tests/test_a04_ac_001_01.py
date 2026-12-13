def test_AC_001_01_list_items_recent_first_with_fields(client):
    first_res = client.post(
        "/api/items",
        json={
            "name": "검정 우산",
            "category": "기타",
            "found_place": "1층 로비",
            "description": "접이식 우산",
        },
    )
    second_res = client.post(
        "/api/items",
        json={
            "name": "무선 이어폰",
            "category": "전자기기",
            "found_place": "3층 회의실",
        },
    )
    third_res = client.post(
        "/api/items",
        json={
            "name": "가죽 지갑",
            "category": "지갑·카드",
            "found_place": "2층 휴게실",
        },
    )

    assert first_res.status_code == 201
    assert second_res.status_code == 201
    assert third_res.status_code == 201

    first = first_res.json()
    second = second_res.json()
    third = third_res.json()

    claim_res = client.post(
        f"/api/items/{second['id']}/claim",
        json={"claimed_by": "홍길동"},
    )
    assert claim_res.status_code == 200

    res = client.get("/api/items")
    assert res.status_code == 200
    body = res.json()

    items = body["items"]
    assert len(items) == 3
    assert [item["id"] for item in items] == [third["id"], second["id"], first["id"]]
    assert [item["name"] for item in items] == ["가죽 지갑", "무선 이어폰", "검정 우산"]
    assert body["stored_count"] == 2

    expected = [
        ("가죽 지갑", "지갑·카드", "2층 휴게실", third["registered_on"], "보관 중"),
        ("무선 이어폰", "전자기기", "3층 회의실", second["registered_on"], "주인 찾음"),
        ("검정 우산", "기타", "1층 로비", first["registered_on"], "보관 중"),
    ]
    for item, (name, category, found_place, registered_on, status) in zip(items, expected):
        for field in ("name", "category", "found_place", "registered_on", "status"):
            assert field in item
            assert item[field]
        assert item["name"] == name
        assert item["category"] == category
        assert item["found_place"] == found_place
        assert item["registered_on"] == registered_on
        assert item["status"] == status
