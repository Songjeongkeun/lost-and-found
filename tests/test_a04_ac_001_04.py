def test_AC_001_04_empty_filter_result_returns_empty_list(client):
    create_resp = client.post(
        "/api/items",
        json={"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
    )
    assert create_resp.status_code == 201

    res_by_q = client.get("/api/items", params={"q": "존재하지않는물건"})
    assert res_by_q.status_code == 200
    assert res_by_q.json() == {"stored_count": 1, "items": []}

    res_by_category = client.get("/api/items", params={"category": "전자기기"})
    assert res_by_category.status_code == 200
    assert res_by_category.json() == {"stored_count": 1, "items": []}

    res_by_both = client.get("/api/items", params={"q": "우산", "category": "지갑·카드"})
    assert res_by_both.status_code == 200
    assert res_by_both.json() == {"stored_count": 1, "items": []}
