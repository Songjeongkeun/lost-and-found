def test_AC_003_04_claimed_item_persists_across_queries(client, make_client):
    create_res = client.post(
        "/api/items",
        json={"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
    )
    assert create_res.status_code == 201
    item_id = create_res.json()["id"]

    claim_res = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "김철수"},
    )
    assert claim_res.status_code == 200
    claimed_body = claim_res.json()
    assert claimed_body["status"] == "주인 찾음"
    assert claimed_body["claimed_by"] == "김철수"
    assert claimed_body["claimed_on"] is not None

    first_query_res = client.get("/api/items")
    assert first_query_res.status_code == 200
    first_data = first_query_res.json()
    assert first_data["stored_count"] == 0
    assert len(first_data["items"]) == 1
    assert first_data["items"][0]["id"] == item_id
    assert first_data["items"][0]["status"] == "주인 찾음"
    assert first_data["items"][0]["claimed_by"] == "김철수"
    assert first_data["items"][0]["claimed_on"] == claimed_body["claimed_on"]

    refreshed_client = make_client()
    refreshed_query_res = refreshed_client.get("/api/items")
    assert refreshed_query_res.status_code == 200
    refreshed_data = refreshed_query_res.json()
    assert refreshed_data["stored_count"] == 0
    assert len(refreshed_data["items"]) == 1
    persisted_item = refreshed_data["items"][0]
    assert persisted_item["id"] == item_id
    assert persisted_item["status"] == "주인 찾음"
    assert persisted_item["claimed_by"] == "김철수"
    assert persisted_item["claimed_on"] == claimed_body["claimed_on"]
