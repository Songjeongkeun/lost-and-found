def test_AC_002_04_created_item_persists_across_queries(client, make_client):
    create_resp = client.post(
        "/api/items",
        json={
            "name": "무선 이어폰",
            "category": "전자기기",
            "found_place": "3층 회의실",
            "description": "흰색 충전 케이스 포함",
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.json()

    first_list_resp = client.get("/api/items")
    assert first_list_resp.status_code == 200
    first_body = first_list_resp.json()
    assert first_body["stored_count"] == 1
    assert any(item["id"] == created["id"] for item in first_body["items"])

    refreshed_client = make_client()
    second_list_resp = refreshed_client.get("/api/items")
    assert second_list_resp.status_code == 200
    second_body = second_list_resp.json()
    assert second_body["stored_count"] == 1
    assert len(second_body["items"]) == 1

    persisted = second_body["items"][0]
    assert persisted["id"] == created["id"]
    assert persisted["name"] == "무선 이어폰"
    assert persisted["category"] == "전자기기"
    assert persisted["found_place"] == "3층 회의실"
    assert persisted["description"] == "흰색 충전 케이스 포함"
    assert persisted["status"] == "보관 중"
    assert persisted["registered_on"] == created["registered_on"]
    assert persisted["retention_due_on"] == created["retention_due_on"]
    assert persisted["claimed_by"] is None
    assert persisted["claimed_on"] is None

    third_list_resp = refreshed_client.get("/api/items")
    assert third_list_resp.status_code == 200
    assert [item["id"] for item in third_list_resp.json()["items"]] == [created["id"]]
