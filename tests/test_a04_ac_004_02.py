from datetime import date


def test_AC_004_02_reclaim_reverted_item(client):
    create_res = client.post(
        "/api/items",
        json={
            "name": "네이비 후드 집업",
            "category": "옷·가방",
            "found_place": "5층 휴게실",
        },
    )
    assert create_res.status_code == 201
    item_id = create_res.json()["id"]

    first_claim_res = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "김민지"},
    )
    assert first_claim_res.status_code == 200
    assert first_claim_res.json()["status"] == "주인 찾음"
    assert first_claim_res.json()["claimed_by"] == "김민지"

    revert_res = client.post(f"/api/items/{item_id}/revert")
    assert revert_res.status_code == 200
    reverted = revert_res.json()
    assert reverted["status"] == "보관 중"
    assert reverted["claimed_by"] is None
    assert reverted["claimed_on"] is None

    reclaim_res = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "  이서연  "},
    )
    assert reclaim_res.status_code == 200
    reclaimed = reclaim_res.json()
    assert reclaimed["status"] == "주인 찾음"
    assert reclaimed["claimed_by"] == "이서연"
    assert reclaimed["claimed_on"] is not None
    date.fromisoformat(reclaimed["claimed_on"])

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    list_body = list_res.json()
    assert list_body["stored_count"] == 0
    assert len(list_body["items"]) == 1
    assert list_body["items"][0]["status"] == "주인 찾음"
    assert list_body["items"][0]["claimed_by"] == "이서연"
    assert list_body["items"][0]["claimed_on"] == reclaimed["claimed_on"]
