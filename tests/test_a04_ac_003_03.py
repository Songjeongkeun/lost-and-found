def test_AC_003_03_claim_already_claimed_item_returns_409(client):
    created = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    first_claim = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "홍길동"},
    )
    assert first_claim.status_code == 200
    first_body = first_claim.json()
    assert first_body["status"] == "주인 찾음"
    assert first_body["claimed_by"] == "홍길동"
    assert first_body["claimed_on"] is not None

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
    assert len(body["items"]) == 1
    saved = body["items"][0]
    assert saved["id"] == item_id
    assert saved["status"] == "주인 찾음"
    assert saved["claimed_by"] == "홍길동"
    assert saved["claimed_on"] == first_body["claimed_on"]
