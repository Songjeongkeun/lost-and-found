def test_AC_003_04_claimed_item_persists_across_reload(client, make_client):
    create_res = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert create_res.status_code == 201
    item_id = create_res.json()["id"]

    claim_res = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "홍길동"},
    )
    assert claim_res.status_code == 200
    claimed = claim_res.json()
    assert claimed["status"] == "주인 찾음"
    assert claimed["claimed_by"] == "홍길동"
    assert claimed["claimed_on"] is not None

    reloaded_client = make_client()
    list_res = reloaded_client.get("/api/items")
    assert list_res.status_code == 200

    body = list_res.json()
    assert body["stored_count"] == 0
    matching = [item for item in body["items"] if item["id"] == item_id]
    assert len(matching) == 1

    persisted = matching[0]
    assert persisted["status"] == "주인 찾음"
    assert persisted["claimed_by"] == "홍길동"
    assert persisted["claimed_on"] == claimed["claimed_on"]
