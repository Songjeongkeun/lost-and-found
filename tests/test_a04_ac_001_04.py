def test_AC_001_04_empty_result_returns_empty_items_list(client):
    empty_res = client.get("/api/items")
    assert empty_res.status_code == 200
    assert empty_res.json() == {"stored_count": 0, "items": []}

    created = client.post(
        "/api/items",
        json={
            "name": "검정 우산",
            "category": "옷·가방",
            "found_place": "1층 로비",
        },
    )
    assert created.status_code == 201

    no_search_match = client.get("/api/items", params={"q": "존재하지않는물건"})
    assert no_search_match.status_code == 200
    assert no_search_match.json()["items"] == []
    assert no_search_match.json()["stored_count"] == 1

    no_category_match = client.get("/api/items", params={"category": "전자기기"})
    assert no_category_match.status_code == 200
    assert no_category_match.json()["items"] == []
    assert no_category_match.json()["stored_count"] == 1

    no_combined_match = client.get(
        "/api/items", params={"q": "우산", "category": "전자기기"}
    )
    assert no_combined_match.status_code == 200
    assert no_combined_match.json()["items"] == []
    assert no_combined_match.json()["stored_count"] == 1
