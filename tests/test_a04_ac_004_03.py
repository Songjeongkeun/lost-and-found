def test_AC_004_03_revert_stored_item_returns_409(client):
    created = client.post(
        "/api/items",
        json={"name": "우산", "category": "기타", "found_place": "로비"},
    )
    assert created.status_code == 201
    item = created.json()
    assert item["status"] == "보관 중"

    reverted = client.post(f"/api/items/{item['id']}/revert")
    assert reverted.status_code == 409
    assert reverted.json()["detail"] == "보관 중인 물건은 되돌릴 수 없습니다"

    listed = client.get("/api/items")
    assert listed.status_code == 200
    body = listed.json()
    assert body["stored_count"] == 1
    assert len(body["items"]) == 1
    assert body["items"][0]["id"] == item["id"]
    assert body["items"][0]["status"] == "보관 중"
    assert body["items"][0]["claimed_by"] is None
    assert body["items"][0]["claimed_on"] is None
