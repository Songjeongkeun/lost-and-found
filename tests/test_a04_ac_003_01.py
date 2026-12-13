from datetime import date


def test_AC_003_01_claim_stored_item_sets_claimed_fields(client):
    created = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "2층 회의실"},
    )
    assert created.status_code == 201
    item = created.json()
    assert item["status"] == "보관 중"
    assert item["claimed_by"] is None
    assert item["claimed_on"] is None

    claim_res = client.post(
        f"/api/items/{item['id']}/claim",
        json={"claimed_by": " 김철수 "},
    )
    assert claim_res.status_code == 200
    claimed = claim_res.json()
    assert claimed["status"] == "주인 찾음"
    assert claimed["claimed_by"] == "김철수"
    assert claimed["claimed_on"] is not None
    assert date.fromisoformat(claimed["claimed_on"]).isoformat() == claimed["claimed_on"]

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    body = list_res.json()
    assert body["stored_count"] == 0
    assert len(body["items"]) == 1
    listed = body["items"][0]
    assert listed["id"] == item["id"]
    assert listed["status"] == "주인 찾음"
    assert listed["claimed_by"] == "김철수"
    assert listed["claimed_on"] == claimed["claimed_on"]
