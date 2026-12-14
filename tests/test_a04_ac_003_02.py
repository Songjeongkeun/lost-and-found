def test_AC_003_02_reject_claim_with_empty_claimed_by(client):
    create_res = client.post(
        "/api/items",
        json={
            "name": "검정 카드지갑",
            "category": "지갑·카드",
            "found_place": "1층 로비",
        },
    )
    assert create_res.status_code == 201
    item_id = create_res.json()["id"]

    for payload in ({"claimed_by": ""}, {"claimed_by": "   "}, {}):
        res = client.post(f"/api/items/{item_id}/claim", json=payload)
        assert res.status_code == 422
        assert res.json()["detail"] == "받아 가는 사람 이름을 입력해 주세요"

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    body = list_res.json()
    assert body["stored_count"] == 1
    assert len(body["items"]) == 1
    item = body["items"][0]
    assert item["id"] == item_id
    assert item["status"] == "보관 중"
    assert item["claimed_by"] is None
    assert item["claimed_on"] is None
