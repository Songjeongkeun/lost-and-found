def test_AC_002_03_reject_create_with_empty_name_or_found_place(client):
    empty_name_payloads = [
        {"name": "", "category": "기타", "found_place": "로비"},
        {"name": "   \t\n ", "category": "기타", "found_place": "로비"},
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
        {"name": "우산", "category": "기타"},
    ]
    for payload in empty_place_payloads:
        res = client.post("/api/items", json=payload)
        assert res.status_code == 422
        body = res.json()
        assert body["detail"] == "발견 장소를 입력해 주세요"
        assert body["field"] == "found_place"

    listed = client.get("/api/items")
    assert listed.status_code == 200
    assert listed.json()["items"] == []
    assert listed.json()["stored_count"] == 0
