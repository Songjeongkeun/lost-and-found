def test_AC_003_03_reject_claim_for_already_claimed_item(client):
    create_res = client.post(
        "/api/items",
        json={
            "name": "무선 이어폰",
            "category": "전자기기",
            "found_place": "3층 회의실",
        },
    )
    assert create_res.status_code == 201
    item_id = create_res.json()["id"]

    first_claim_res = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "김사과"},
    )
    assert first_claim_res.status_code == 200
    first_claim_body = first_claim_res.json()
    assert first_claim_body["status"] == "주인 찾음"
    assert first_claim_body["claimed_by"] == "김사과"
    assert first_claim_body["claimed_on"] is not None

    second_claim_res = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "오렌지"},
    )
    assert second_claim_res.status_code == 409
    assert second_claim_res.json()["detail"] == "이미 주인이 찾아간 물건입니다"

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    list_body = list_res.json()
    assert list_body["stored_count"] == 0
    assert len(list_body["items"]) == 1

    saved_item = list_body["items"][0]
    assert saved_item["id"] == item_id
    assert saved_item["status"] == "주인 찾음"
    assert saved_item["claimed_by"] == "김사과"
    assert saved_item["claimed_on"] == first_claim_body["claimed_on"]
