def test_AC_004_01_revert_claimed_item_restores_stored_and_clears_fields(client):
    create_res = client.post(
        "/api/items",
        json={"name": "검정 우산", "category": "기타", "found_place": "3층 로비"},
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

    before_list = client.get("/api/items").json()
    assert before_list["stored_count"] == 0

    revert_res = client.post(f"/api/items/{item_id}/revert")
    assert revert_res.status_code == 200
    reverted = revert_res.json()
    assert reverted["id"] == item_id
    assert reverted["status"] == "보관 중"
    assert reverted["claimed_by"] is None
    assert reverted["claimed_on"] is None

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    list_body = list_res.json()
    assert list_body["stored_count"] == 1
    assert len(list_body["items"]) == 1
    listed_item = list_body["items"][0]
    assert listed_item["id"] == item_id
    assert listed_item["status"] == "보관 중"
    assert listed_item["claimed_by"] is None
    assert listed_item["claimed_on"] is None
