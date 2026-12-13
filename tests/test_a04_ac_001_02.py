def test_AC_001_02_search_items_by_name_substring(client):
    items_to_create = [
        {"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
        {"name": "가죽 지갑", "category": "지갑·카드", "found_place": "우산 보관함 옆", "description": "우산 무늬 키링 달림"},
        {"name": "접이식 장우산", "category": "기타", "found_place": "회의실"},
        {"name": "Black Umbrella", "category": "기타", "found_place": "정문"},
    ]
    for payload in items_to_create:
        res = client.post("/api/items", json=payload)
        assert res.status_code == 201

    res_ko = client.get("/api/items", params={"q": " 우산 "})
    assert res_ko.status_code == 200
    body_ko = res_ko.json()
    assert [item["name"] for item in body_ko["items"]] == ["접이식 장우산", "검정 우산"]
    assert body_ko["stored_count"] == 4

    res_en = client.get("/api/items", params={"q": "umbrella"})
    assert res_en.status_code == 200
    body_en = res_en.json()
    assert [item["name"] for item in body_en["items"]] == ["Black Umbrella"]

    res_wildcard = client.get("/api/items", params={"q": "%"})
    assert res_wildcard.status_code == 200
    assert res_wildcard.json()["items"] == []
