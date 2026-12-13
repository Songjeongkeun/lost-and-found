from datetime import date

from app import repository


def test_AC_003_01_claim_stored_item_sets_claimed_status_and_info(client):
    create_resp = client.post(
        "/api/items",
        json={
            "name": "검정 우산",
            "category": "기타",
            "found_place": "3층 로비",
            "description": "장우산",
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["status"] == "보관 중"
    assert created["claimed_by"] is None
    assert created["claimed_on"] is None

    claim_resp = client.post(
        f"/api/items/{created['id']}/claim",
        json={"claimed_by": " 홍길동 "},
    )
    assert claim_resp.status_code == 200
    claimed = claim_resp.json()
    expected_date = repository.today().isoformat()
    assert claimed["id"] == created["id"]
    assert claimed["status"] == "주인 찾음"
    assert claimed["claimed_by"] == "홍길동"
    assert claimed["claimed_on"] == date.fromisoformat(claimed["claimed_on"]).isoformat()
    assert claimed["claimed_on"] == expected_date

    list_resp = client.get("/api/items")
    assert list_resp.status_code == 200
    list_body = list_resp.json()
    assert list_body["stored_count"] == 0
    assert len(list_body["items"]) == 1
    listed_item = list_body["items"][0]
    assert listed_item["id"] == created["id"]
    assert listed_item["status"] == "주인 찾음"
    assert listed_item["claimed_by"] == "홍길동"
    assert listed_item["claimed_on"] == expected_date
