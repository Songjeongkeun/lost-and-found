def test_AC_001_04_empty_filter_result_returns_empty_list(client):
    create_res = client.post(
        "/api/items",
        json={"name": "무선 마우스", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert create_res.status_code == 201

    search_res = client.get("/api/items", params={"q": "존재하지않는물건"})
    assert search_res.status_code == 200
    search_body = search_res.json()
    assert search_body["items"] == []
    assert search_body["stored_count"] == 1

    category_res = client.get("/api/items", params={"category": "옷·가방"})
    assert category_res.status_code == 200
    category_body = category_res.json()
    assert category_body["items"] == []
    assert category_body["stored_count"] == 1

    combined_res = client.get("/api/items", params={"q": "마우스", "category": "지갑·카드"})
    assert combined_res.status_code == 200
    combined_body = combined_res.json()
    assert combined_body["items"] == []
    assert combined_body["stored_count"] == 1
