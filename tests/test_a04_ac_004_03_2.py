def test_AC_004_03_reject_revert_on_stored_item(client):
    created = client.post(
        "/api/items",
        json={
            "name": "무선 이어폰",
            "category": "전자기기",
            "found_place": "3층 회의실 A",
        },
    )
    assert created.status_code == 201
    item = created.json()
    assert item["status"] == "보관 중"
    item_id = item["id"]

    res = client.post(f"/api/items/{item_id}/revert")
    assert res.status_code == 409
    assert res.json()["detail"] == "보관 중인 물건은 되돌릴 수 없습니다"

    listed = client.get("/api/items")
    assert listed.status_code == 200
    body = listed.json()
    assert body["stored_count"] == 1
    assert len(body["items"]) == 1
    stored_item = body["items"][0]
    assert stored_item["id"] == item_id
    assert stored_item["status"] == "보관 중"
    assert stored_item["claimed_by"] is None
    assert stored_item["claimed_on"] is None
