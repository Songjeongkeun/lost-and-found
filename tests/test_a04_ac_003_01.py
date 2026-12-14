from datetime import date, datetime, timedelta, timezone


KST = timezone(timedelta(hours=9))


def test_AC_003_01_claim_stored_item(client):
    create_res = client.post(
        "/api/items",
        json={
            "name": "무선 이어폰",
            "category": "전자기기",
            "found_place": "3층 회의실 A",
        },
    )
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["status"] == "보관 중"
    assert created["claimed_by"] is None
    assert created["claimed_on"] is None

    item_id = created["id"]
    claim_res = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "  김민지  "},
    )
    assert claim_res.status_code == 200
    claimed = claim_res.json()

    expected_date = datetime.now(KST).date().isoformat()
    assert claimed["id"] == item_id
    assert claimed["status"] == "주인 찾음"
    assert claimed["claimed_by"] == "김민지"
    assert claimed["claimed_on"] == expected_date
    assert date.fromisoformat(claimed["claimed_on"]).isoformat() == claimed["claimed_on"]

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    list_data = list_res.json()
    assert list_data["stored_count"] == 0
    assert len(list_data["items"]) == 1
    listed = list_data["items"][0]
    assert listed["status"] == "주인 찾음"
    assert listed["claimed_by"] == "김민지"
    assert listed["claimed_on"] == expected_date
