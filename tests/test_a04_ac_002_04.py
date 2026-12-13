def test_AC_002_04_created_item_persists_after_reload(client, make_client):
    create_res = client.post(
        "/api/items",
        json={
            "name": "검정 장우산",
            "category": "기타",
            "found_place": "3층 휴게실",
            "description": "손잡이에 스티커가 붙어 있음",
        },
    )
    assert create_res.status_code == 201
    created = create_res.json()

    reloaded_client = make_client()
    list_res = reloaded_client.get("/api/items")
    assert list_res.status_code == 200
    body = list_res.json()

    assert body["stored_count"] == 1
    assert len(body["items"]) == 1
    persisted = body["items"][0]
    assert persisted["id"] == created["id"]
    assert persisted["name"] == "검정 장우산"
    assert persisted["category"] == "기타"
    assert persisted["found_place"] == "3층 휴게실"
    assert persisted["description"] == "손잡이에 스티커가 붙어 있음"
    assert persisted["registered_on"] == created["registered_on"]
    assert persisted["retention_due_on"] == created["retention_due_on"]
    assert persisted["status"] == "보관 중"
    assert persisted["claimed_by"] is None
    assert persisted["claimed_on"] is None
