def test_AC_003_04_claimed_status_and_name_persist_after_reload(client, make_client):
    create_res = client.post(
        "/api/items",
        json={
            "name": "검정 우산",
            "category": "기타",
            "found_place": "1층 로비",
            "description": "장우산",
        },
    )
    assert create_res.status_code == 201
    created = create_res.json()

    claim_res = client.post(
        f"/api/items/{created['id']}/claim",
        json={"claimed_by": "홍길동"},
    )
    assert claim_res.status_code == 200
    claimed = claim_res.json()
    assert claimed["status"] == "주인 찾음"
    assert claimed["claimed_by"] == "홍길동"
    assert claimed["claimed_on"] is not None

    reloaded_client = make_client()
    list_res = reloaded_client.get("/api/items")
    assert list_res.status_code == 200
    body = list_res.json()

    assert body["stored_count"] == 0
    matched = [item for item in body["items"] if item["id"] == created["id"]]
    assert len(matched) == 1
    persisted = matched[0]
    assert persisted["status"] == "주인 찾음"
    assert persisted["claimed_by"] == "홍길동"
    assert persisted["claimed_on"] == claimed["claimed_on"]
