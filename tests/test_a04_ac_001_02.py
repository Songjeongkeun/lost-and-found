def test_AC_001_02_search_items_by_name_substring(client):
    items_to_create = [
        {"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
        {"name": "가죽 지갑", "category": "지갑·카드", "found_place": "우산 꽂이 옆", "description": "우산 옆에 떨어져 있었음"},
        {"name": "접이식 우산", "category": "기타", "found_place": "회의실"},
        {"name": "Black Umbrella", "category": "기타", "found_place": "3층 복도"},
    ]
    for payload in items_to_create:
        res = client.post("/api/items", json=payload)
        assert res.status_code == 201

    res_ko = client.get("/api/items", params={"q": "우산"})
    assert res_ko.status_code == 200
    body_ko = res_ko.json()
    assert [item["name"] for item in body_ko["items"]] == ["접이식 우산", "검정 우산"]
    assert all("우산" in item["name"] for item in body_ko["items"])
    assert body_ko["stored_count"] == 4

    res_en = client.get("/api/items", params={"q": "  umbrella  "})
    assert res_en.status_code == 200
    body_en = res_en.json()
    assert [item["name"] for item in body_en["items"]] == ["Black Umbrella"]
    assert body_en["stored_count"] == 4

    res_none = client.get("/api/items", params={"q": "이어폰"})
    assert res_none.status_code == 200
    body_none = res_none.json()
    assert body_none["items"] == []
    assert body_none["stored_count"] == 4
