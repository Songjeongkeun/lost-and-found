def test_AC_004_03_revert_stored_item_returns_409(client):
    create_resp = client.post(
        "/api/items",
        json={"name": "우산", "category": "기타", "found_place": "로비"},
    )
    assert create_resp.status_code == 201
    item = create_resp.json()
    assert item["status"] == "보관 중"

    revert_resp = client.post(f"/api/items/{item['id']}/revert")
    assert revert_resp.status_code == 409
    assert revert_resp.json()["detail"] == "보관 중인 물건은 되돌릴 수 없습니다"

    list_resp = client.get("/api/items")
    assert list_resp.status_code == 200
    body = list_resp.json()
    assert body["stored_count"] == 1
    saved = body["items"][0]
    assert saved["id"] == item["id"]
    assert saved["status"] == "보관 중"
    assert saved["claimed_by"] is None
    assert saved["claimed_on"] is None
