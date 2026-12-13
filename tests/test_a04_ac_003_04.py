def test_AC_003_04_claimed_item_persists_across_requests(client, make_client):
    create_resp = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert create_resp.status_code == 201
    item_id = create_resp.json()["id"]

    claim_resp = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "  김사과  "},
    )
    assert claim_resp.status_code == 200
    claimed = claim_resp.json()
    assert claimed["status"] == "주인 찾음"
    assert claimed["claimed_by"] == "김사과"
    assert claimed["claimed_on"] is not None

    refreshed_client = make_client()
    list_resp = refreshed_client.get("/api/items")
    assert list_resp.status_code == 200
    body = list_resp.json()
    assert body["stored_count"] == 0
    assert len(body["items"]) == 1

    persisted = body["items"][0]
    assert persisted["id"] == item_id
    assert persisted["status"] == "주인 찾음"
    assert persisted["claimed_by"] == "김사과"
    assert persisted["claimed_on"] == claimed["claimed_on"]
