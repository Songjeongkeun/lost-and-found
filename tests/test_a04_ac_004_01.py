def test_AC_004_01_revert_item_resets_status_and_clears_claim_info(client):
    create_res = client.post(
        "/api/items",
        json={
            "name": "검정 우산",
            "category": "기타",
            "found_place": "1층 로비",
            "description": "손잡이가 나무 재질",
        },
    )
    assert create_res.status_code == 201
    item_id = create_res.json()["id"]

    claim_res = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "홍길동"},
    )
    assert claim_res.status_code == 200
    claimed_body = claim_res.json()
    assert claimed_body["status"] == "주인 찾음"
    assert claimed_body["claimed_by"] == "홍길동"
    assert claimed_body["claimed_on"] is not None

    before_revert_list = client.get("/api/items")
    assert before_revert_list.status_code == 200
    assert before_revert_list.json()["stored_count"] == 0

    revert_res = client.post(f"/api/items/{item_id}/revert")
    assert revert_res.status_code == 200
    reverted_body = revert_res.json()
    assert reverted_body["id"] == item_id
    assert reverted_body["status"] == "보관 중"
    assert reverted_body["claimed_by"] is None
    assert reverted_body["claimed_on"] is None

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
