def test_AC_001_04_empty_search_or_category_returns_empty_list(client):
    empty_res = client.get("/api/items")
    assert empty_res.status_code == 200
    assert empty_res.json() == {"stored_count": 0, "items": []}

    create_res = client.post(
        "/api/items",
        json={"name": "노트북", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert create_res.status_code == 201

    search_empty = client.get("/api/items", params={"q": "우산"})
    assert search_empty.status_code == 200
    assert search_empty.json()["items"] == []
    assert search_empty.json()["stored_count"] == 1

    category_empty = client.get("/api/items", params={"category": "지갑·카드"})
    assert category_empty.status_code == 200
    assert category_empty.json()["items"] == []
    assert category_empty.json()["stored_count"] == 1

    combined_empty = client.get("/api/items", params={"q": "노트북", "category": "기타"})
    assert combined_empty.status_code == 200
    assert combined_empty.json()["items"] == []
    assert combined_empty.json()["stored_count"] == 1
