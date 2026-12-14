def test_AC_001_03_filter_items_by_category_and_all(client):
    items_to_create = [
        {"name": "무선 마우스", "category": "전자기기", "found_place": "2층 라운지"},
        {"name": "검정 카드지갑", "category": "지갑·카드", "found_place": "1층 로비"},
        {"name": "네이비 백팩", "category": "옷·가방", "found_place": "5층 휴게실"},
        {"name": "검정 우산", "category": "기타", "found_place": "현관"},
        {"name": "노트북 충전기", "category": "전자기기", "found_place": "3층 회의실"},
    ]
    for payload in items_to_create:
        res = client.post("/api/items", json=payload)
        assert res.status_code == 201

    res_electronics = client.get("/api/items", params={"category": "전자기기"})
    assert res_electronics.status_code == 200
    electronics_data = res_electronics.json()
    assert [item["name"] for item in electronics_data["items"]] == [
        "노트북 충전기",
        "무선 마우스",
    ]
    assert all(item["category"] == "전자기기" for item in electronics_data["items"])
    assert electronics_data["stored_count"] == 5

    res_wallet = client.get("/api/items", params={"category": "지갑·카드"})
    assert res_wallet.status_code == 200
    wallet_data = res_wallet.json()
    assert [item["name"] for item in wallet_data["items"]] == ["검정 카드지갑"]
    assert all(item["category"] == "지갑·카드" for item in wallet_data["items"])
    assert wallet_data["stored_count"] == 5

    res_all = client.get("/api/items", params={"category": "전체"})
    assert res_all.status_code == 200
    all_data = res_all.json()
    assert [item["name"] for item in all_data["items"]] == [
        "노트북 충전기",
        "검정 우산",
        "네이비 백팩",
        "검정 카드지갑",
        "무선 마우스",
    ]
    assert all_data["stored_count"] == 5

    res_omitted = client.get("/api/items")
    assert res_omitted.status_code == 200
    assert [item["name"] for item in res_omitted.json()["items"]] == [
        item["name"] for item in all_data["items"]
    ]

    res_invalid = client.get("/api/items", params={"category": "없는분류"})
    assert res_invalid.status_code == 422
    assert res_invalid.json()["detail"] == "올바른 분류를 선택해 주세요"
