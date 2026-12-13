def test_AC_001_03_filter_items_by_category_and_all(client):
    items = [
        ("무선 이어폰", "전자기기", "3층 회의실"),
        ("검정 지갑", "지갑·카드", "1층 로비"),
        ("회색 후드집업", "옷·가방", "2층 라운지"),
        ("접이식 우산", "기타", "정문 우산꽂이"),
    ]
    for name, category, place in items:
        res = client.post(
            "/api/items",
            json={"name": name, "category": category, "found_place": place},
        )
        assert res.status_code == 201

    res_electronics = client.get("/api/items", params={"category": "전자기기"})
    assert res_electronics.status_code == 200
    body_electronics = res_electronics.json()
    assert [item["name"] for item in body_electronics["items"]] == ["무선 이어폰"]
    assert all(item["category"] == "전자기기" for item in body_electronics["items"])
    assert body_electronics["stored_count"] == 4

    res_wallet = client.get("/api/items", params={"category": "지갑·카드"})
    assert res_wallet.status_code == 200
    body_wallet = res_wallet.json()
    assert [item["name"] for item in body_wallet["items"]] == ["검정 지갑"]
    assert all(item["category"] == "지갑·카드" for item in body_wallet["items"])

    res_all = client.get("/api/items", params={"category": "전체"})
    assert res_all.status_code == 200
    body_all = res_all.json()
    assert [item["name"] for item in body_all["items"]] == [
        "접이식 우산",
        "회색 후드집업",
        "검정 지갑",
        "무선 이어폰",
    ]
    assert body_all["stored_count"] == 4
