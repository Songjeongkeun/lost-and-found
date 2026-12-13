def test_AC_003_02_claim_item_rejects_empty_claimed_by(client):
    create_res = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert create_res.status_code == 201
    item_id = create_res.json()["id"]

    for payload in ({"claimed_by": ""}, {"claimed_by": "   \t\n "}, {}, None):
        res = client.post(f"/api/items/{item_id}/claim", json=payload)
        assert res.status_code == 422
        body = res.json()
        assert body["detail"] == "받아 가는 사람 이름을 입력해 주세요"

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    list_body = list_res.json()
    assert list_body["stored_count"] == 1
    assert len(list_body["items"]) == 1
    item = list_body["items"][0]
    assert item["id"] == item_id
    assert item["status"] == "보관 중"
    assert item["claimed_by"] is None
    assert item["claimed_on"] is None
