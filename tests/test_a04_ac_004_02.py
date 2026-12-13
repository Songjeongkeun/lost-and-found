from datetime import date


def test_AC_004_02_reverted_item_can_be_claimed_again(client):
    created = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    first_claim = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "홍길동"},
    )
    assert first_claim.status_code == 200
    assert first_claim.json()["status"] == "주인 찾음"
    assert first_claim.json()["claimed_by"] == "홍길동"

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
    second_body = second_claim.json()
    assert second_body["status"] == "주인 찾음"
    assert second_body["claimed_by"] == "김철수"
    assert second_body["claimed_on"] == date.fromisoformat(second_body["claimed_on"]).isoformat()

    listed = client.get("/api/items")
    assert listed.status_code == 200
    list_body = listed.json()
    assert list_body["stored_count"] == 0
    assert len(list_body["items"]) == 1
    saved = list_body["items"][0]
    assert saved["id"] == item_id
    assert saved["status"] == "주인 찾음"
    assert saved["claimed_by"] == "김철수"
    assert saved["claimed_on"] == second_body["claimed_on"]
