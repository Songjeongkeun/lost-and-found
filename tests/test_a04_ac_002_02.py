from datetime import date, timedelta


def test_AC_002_02_retention_due_date_is_30_days_after_registered(client):
    payload = {
        "name": "검정 우산",
        "category": "기타",
        "found_place": "1층 로비",
        "description": "접이식 우산",
    }
    res = client.post("/api/items", json=payload)
    assert res.status_code == 201

    created = res.json()
    registered_on = date.fromisoformat(created["registered_on"])
    retention_due_on = date.fromisoformat(created["retention_due_on"])
    assert retention_due_on == registered_on + timedelta(days=30)

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    items = list_res.json()["items"]
    matched = [item for item in items if item["id"] == created["id"]]
    assert len(matched) == 1
    assert matched[0]["registered_on"] == created["registered_on"]
    assert matched[0]["retention_due_on"] == (registered_on + timedelta(days=30)).isoformat()
    assert date.fromisoformat(matched[0]["retention_due_on"]) == (
        date.fromisoformat(matched[0]["registered_on"]) + timedelta(days=30)
    )
