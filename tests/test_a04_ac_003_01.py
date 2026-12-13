from datetime import date

from app import repository


def test_AC_003_01_claim_item_updates_status_and_claim_info(client):
    create_resp = client.post(
        "/api/items",
        json={
            "name": "무선 이어폰",
            "category": "전자기기",
            "found_place": "3층 회의실",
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
    assert claimed["claimed_on"] == expected_date
    assert date.fromisoformat(claimed["claimed_on"]).isoformat() == expected_date

    list_resp = client.get("/api/items")
    assert list_resp.status_code == 200
    body = list_resp.json()
    assert body["stored_count"] == 0
    assert len(body["items"]) == 1
    listed = body["items"][0]
    assert listed["id"] == created["id"]
    assert listed["status"] == "주인 찾음"
    assert listed["claimed_by"] == "홍길동"
    assert listed["claimed_on"] == expected_date
