def test_AC_003_03_reject_claim_on_already_claimed_item(client):
    create_res = client.post(
        "/api/items",
        json={
            "name": "무선 이어폰",
            "category": "전자기기",
            "found_place": "3층 회의실 A",
        },
    )
    assert create_res.status_code == 201
    item_id = create_res.json()["id"]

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

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    data = list_res.json()
    assert data["stored_count"] == 0
    assert len(data["items"]) == 1
    item = data["items"][0]
    assert item["id"] == item_id
    assert item["status"] == "주인 찾음"
    assert item["claimed_by"] == "홍길동"
    assert item["claimed_on"] == first_body["claimed_on"]
