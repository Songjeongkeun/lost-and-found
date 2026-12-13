from datetime import date, timedelta


def test_AC_002_02_retention_due_is_30_days_after_registration(client):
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

    registered = date.fromisoformat(created["registered_on"])
    expected_due = (registered + timedelta(days=30)).isoformat()
    assert created["retention_due_on"] == expected_due

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    items = list_res.json()["items"]
    assert len(items) == 1
    assert items[0]["id"] == created["id"]
    assert items[0]["registered_on"] == created["registered_on"]
    assert items[0]["retention_due_on"] == expected_due
