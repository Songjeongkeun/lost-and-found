def test_AC_001_03_filter_items_by_category_and_all(client):
    items_to_create = [
        {"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
        {"name": "사원증 지갑", "category": "지갑·카드", "found_place": "1층 로비"},
        {"name": "검정 백팩", "category": "옷·가방", "found_place": "2층 휴게실"},
        {"name": "노트북 충전기", "category": "전자기기", "found_place": "4층 데스크"},
        {"name": "장우산", "category": "기타", "found_place": "현관 우산꽂이"},
    ]
    for payload in items_to_create:
        res = client.post("/api/items", json=payload)
        assert res.status_code == 201

    res_electronics = client.get("/api/items", params={"category": "전자기기"})
    assert res_electronics.status_code == 200
    electronics_body = res_electronics.json()
    assert [item["name"] for item in electronics_body["items"]] == [
        "노트북 충전기",
        "무선 이어폰",
    ]
    assert all(item["category"] == "전자기기" for item in electronics_body["items"])
    assert electronics_body["stored_count"] == 5

    res_wallet = client.get("/api/items", params={"category": "지갑·카드"})
    assert res_wallet.status_code == 200
    wallet_body = res_wallet.json()
    assert [item["name"] for item in wallet_body["items"]] == ["사원증 지갑"]
    assert wallet_body["stored_count"] == 5

    res_all = client.get("/api/items", params={"category": "전체"})
    assert res_all.status_code == 200
    all_body = res_all.json()
    assert [item["name"] for item in all_body["items"]] == [
        "장우산",
        "노트북 충전기",
        "검정 백팩",
        "사원증 지갑",
        "무선 이어폰",
    ]
    assert all_body["stored_count"] == 5
