def test_AC_001_03_filter_items_by_category_and_all(client):
    items_to_create = [
        {"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
        {"name": "사원증 지갑", "category": "지갑·카드", "found_place": "1층 로비"},
        {"name": "검정 백팩", "category": "옷·가방", "found_place": "지하 주차장"},
        {"name": "투명 우산", "category": "기타", "found_place": "정문"},
        {"name": "보조배터리", "category": "전자기기", "found_place": "라운지"},
    ]
    for payload in items_to_create:
        res = client.post("/api/items", json=payload)
        assert res.status_code == 201

    electronics_res = client.get("/api/items", params={"category": "전자기기"})
    assert electronics_res.status_code == 200
    electronics_body = electronics_res.json()
    assert [item["name"] for item in electronics_body["items"]] == ["보조배터리", "무선 이어폰"]
    assert all(item["category"] == "전자기기" for item in electronics_body["items"])
    assert electronics_body["stored_count"] == 5

    wallet_res = client.get("/api/items", params={"category": "지갑·카드"})
    assert wallet_res.status_code == 200
    assert [item["name"] for item in wallet_res.json()["items"]] == ["사원증 지갑"]

    all_res = client.get("/api/items", params={"category": "전체"})
    assert all_res.status_code == 200
    all_body = all_res.json()
    assert [item["name"] for item in all_body["items"]] == [
        "보조배터리",
        "투명 우산",
        "검정 백팩",
        "사원증 지갑",
        "무선 이어폰",
    ]
    assert all_body["stored_count"] == 5
