def test_AC_002_03_reject_empty_name_or_found_place(client):
    empty_name_payloads = [
        {"name": "", "category": "기타", "found_place": "로비"},
        {"name": "   \t\n ", "category": "기타", "found_place": "로비"},
        {"name": None, "category": "기타", "found_place": "로비"},
        {"category": "기타", "found_place": "로비"},
    ]
    for payload in empty_name_payloads:
        res = client.post("/api/items", json=payload)
        assert res.status_code == 422
        body = res.json()
        assert body["detail"] == "물건 이름을 입력해 주세요"
        assert body["field"] == "name"

    empty_place_payloads = [
        {"name": "우산", "category": "기타", "found_place": ""},
        {"name": "우산", "category": "기타", "found_place": "   \t\n "},
        {"name": "우산", "category": "기타", "found_place": None},
        {"name": "우산", "category": "기타"},
    ]
    for payload in empty_place_payloads:
        res = client.post("/api/items", json=payload)
        assert res.status_code == 422
        body = res.json()
        assert body["detail"] == "발견 장소를 입력해 주세요"
        assert body["field"] == "found_place"

    res_both_empty = client.post(
        "/api/items",
        json={"name": "  ", "category": "기타", "found_place": "  "},
    )
    assert res_both_empty.status_code == 422

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    assert list_res.json() == {"stored_count": 0, "items": []}
