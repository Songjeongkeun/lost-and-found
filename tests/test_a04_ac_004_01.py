def test_AC_004_01_revert_claimed_item_to_stored(client):
    created = client.post(
        "/api/items",
        json={
            "name": "네이비 후드 집업",
            "category": "옷·가방",
            "found_place": "5층 휴게실",
        },
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    claimed = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "김민지"},
    )
    assert claimed.status_code == 200
    assert claimed.json()["status"] == "주인 찾음"
    assert claimed.json()["claimed_by"] == "김민지"
    assert claimed.json()["claimed_on"] is not None

    before_list = client.get("/api/items")
    assert before_list.status_code == 200
    assert before_list.json()["stored_count"] == 0

    reverted = client.post(f"/api/items/{item_id}/revert")
    assert reverted.status_code == 200
    reverted_body = reverted.json()
    assert reverted_body["id"] == item_id
    assert reverted_body["status"] == "보관 중"
    assert reverted_body["claimed_by"] is None
    assert reverted_body["claimed_on"] is None

    after_list = client.get("/api/items")
    assert after_list.status_code == 200
    list_body = after_list.json()
    assert list_body["stored_count"] == 1
    assert len(list_body["items"]) == 1

    item = list_body["items"][0]
    assert item["id"] == item_id
    assert item["status"] == "보관 중"
    assert item["claimed_by"] is None
    assert item["claimed_on"] is None
