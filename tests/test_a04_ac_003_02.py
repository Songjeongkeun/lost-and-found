def test_AC_003_02_claim_rejects_empty_claimed_by(client):
    create_resp = client.post(
        "/api/items",
        json={"name": "우산", "category": "기타", "found_place": "로비"},
    )
    assert create_resp.status_code == 201
    item_id = create_resp.json()["id"]

    invalid_payloads = [
        {"claimed_by": ""},
        {"claimed_by": "   "},
        {"claimed_by": "\t\n"},
        {"claimed_by": None},
        {},
        None,
    ]
    for payload in invalid_payloads:
        resp = client.post(f"/api/items/{item_id}/claim", json=payload)
        assert resp.status_code == 422
        assert resp.json()["detail"] == "받아 가는 사람 이름을 입력해 주세요"

    list_resp = client.get("/api/items")
    assert list_resp.status_code == 200
    data = list_resp.json()
    assert data["stored_count"] == 1
    assert len(data["items"]) == 1
    item = data["items"][0]
    assert item["id"] == item_id
    assert item["status"] == "보관 중"
    assert item["claimed_by"] is None
    assert item["claimed_on"] is None
