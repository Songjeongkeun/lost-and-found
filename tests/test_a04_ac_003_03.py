def test_AC_003_03_claim_already_claimed_item_returns_409(client):
    create_res = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "2층 회의실"},
    )
    assert create_res.status_code == 201
    item_id = create_res.json()["id"]

    first_claim = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "김철수"},
    )
    assert first_claim.status_code == 200
    first_body = first_claim.json()
    assert first_body["status"] == "주인 찾음"
    assert first_body["claimed_by"] == "김철수"
    first_claimed_on = first_body["claimed_on"]

    second_claim = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "이영희"},
    )
    assert second_claim.status_code == 409
    assert second_claim.json()["detail"] == "이미 주인이 찾아간 물건입니다"

    items_res = client.get("/api/items")
    assert items_res.status_code == 200
    items = items_res.json()["items"]
    saved = next(item for item in items if item["id"] == item_id)
    assert saved["status"] == "주인 찾음"
    assert saved["claimed_by"] == "김철수"
    assert saved["claimed_on"] == first_claimed_on
    assert items_res.json()["stored_count"] == 0
