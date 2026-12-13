def test_AC_003_02_reject_claim_with_empty_claimed_by(client):
    created = client.post(
        "/api/items",
        json={"name": "우산", "category": "기타", "found_place": "로비"},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    for payload in ({"claimed_by": ""}, {"claimed_by": "   "}, {}, None):
        response = client.post(f"/api/items/{item_id}/claim", json=payload)
        assert response.status_code == 422
        body = response.json()
        assert body["detail"] == "받아 가는 사람 이름을 입력해 주세요"
        assert body.get("field") == "claimed_by"

    listed = client.get("/api/items").json()
    assert listed["stored_count"] == 1
    item = listed["items"][0]
    assert item["id"] == item_id
    assert item["status"] == "보관 중"
    assert item["claimed_by"] is None
    assert item["claimed_on"] is None
