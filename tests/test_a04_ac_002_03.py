def test_AC_002_03_reject_empty_name_or_found_place(client):
    for empty_name in ("", "   ", None):
        payload = {"category": "기타", "found_place": "로비"}
        if empty_name is not None:
            payload["name"] = empty_name
        res = client.post("/api/items", json=payload)
        assert res.status_code == 422
        assert res.json()["detail"] == "물건 이름을 입력해 주세요"

    for empty_place in ("", "   ", None):
        payload = {"name": "우산", "category": "기타"}
        if empty_place is not None:
            payload["found_place"] = empty_place
        res = client.post("/api/items", json=payload)
        assert res.status_code == 422
        assert res.json()["detail"] == "발견 장소를 입력해 주세요"

    listed = client.get("/api/items")
    assert listed.status_code == 200
    body = listed.json()
    assert body["items"] == []
    assert body["stored_count"] == 0
