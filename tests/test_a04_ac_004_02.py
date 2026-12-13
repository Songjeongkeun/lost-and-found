from datetime import date


def test_AC_004_02_reverted_item_can_be_claimed_again(client):
    created = client.post(
        "/api/items",
        json={"name": "우산", "category": "기타", "found_place": "로비"},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    first_claim = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "홍길동"},
    )
    assert first_claim.status_code == 200
    assert first_claim.json()["status"] == "주인 찾음"

    reverted = client.post(f"/api/items/{item_id}/revert")
    assert reverted.status_code == 200
    reverted_body = reverted.json()
    assert reverted_body["status"] == "보관 중"
    assert reverted_body["claimed_by"] is None
    assert reverted_body["claimed_on"] is None

    second_claim = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": " 김철수 "},
    )
    assert second_claim.status_code == 200
    claimed_body = second_claim.json()
    assert claimed_body["status"] == "주인 찾음"
    assert claimed_body["claimed_by"] == "김철수"
    assert claimed_body["claimed_on"] == date.fromisoformat(claimed_body["claimed_on"]).isoformat()

    listed = client.get("/api/items").json()
    assert listed["stored_count"] == 0
    saved = listed["items"][0]
    assert saved["id"] == item_id
    assert saved["status"] == "주인 찾음"
    assert saved["claimed_by"] == "김철수"
    assert saved["claimed_on"] == claimed_body["claimed_on"]
