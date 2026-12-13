def test_AC_003_03_reject_claim_request_on_already_claimed_item(client):
    created = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "2층 회의실"},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    first_claim = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "홍길동"},
    )
    assert first_claim.status_code == 200
    claimed_item = first_claim.json()
    assert claimed_item["status"] == "주인 찾음"
    assert claimed_item["claimed_by"] == "홍길동"
    assert claimed_item["claimed_on"] is not None

    second_claim = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "김철수"},
    )
    assert second_claim.status_code == 409
    assert second_claim.json()["detail"] == "이미 주인이 찾아간 물건입니다"

    listed = client.get("/api/items")
    assert listed.status_code == 200
    body = listed.json()
    assert body["stored_count"] == 0
    saved = next(i for i in body["items"] if i["id"] == item_id)
    assert saved["status"] == "주인 찾음"
    assert saved["claimed_by"] == "홍길동"
    assert saved["claimed_on"] == claimed_item["claimed_on"]
