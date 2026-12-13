def test_AC_002_04_registered_item_persists_across_reload(client, make_client):
    payload = {
        "name": "검정 장우산",
        "category": "기타",
        "found_place": "3층 휴게실",
        "description": "손잡이에 스티커가 붙어 있음",
    }
    created_resp = client.post("/api/items", json=payload)
    assert created_resp.status_code == 201
    created = created_resp.json()

    reloaded_client = make_client()
    list_resp = reloaded_client.get("/api/items")
    assert list_resp.status_code == 200

    body = list_resp.json()
    assert body["stored_count"] == 1
    assert len(body["items"]) == 1

    saved = body["items"][0]
    assert saved["id"] == created["id"]
    assert saved["name"] == "검정 장우산"
    assert saved["category"] == "기타"
    assert saved["found_place"] == "3층 휴게실"
    assert saved["description"] == "손잡이에 스티커가 붙어 있음"
    assert saved["status"] == "보관 중"
    assert saved["registered_on"] == created["registered_on"]
    assert saved["retention_due_on"] == created["retention_due_on"]
    assert saved["claimed_by"] is None
    assert saved["claimed_on"] is None
