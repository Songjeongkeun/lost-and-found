from datetime import date, timedelta

from app import repository


def test_AC_002_02_retention_due_on_is_30_days_after_registered(client, monkeypatch):
    create_resp = client.post(
        "/api/items",
        json={
            "name": "검정 우산",
            "category": "기타",
            "found_place": "1층 로비",
            "description": "장우산",
            "registered_on": "2000-01-01",
            "retention_due_on": "2000-01-02",
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    registered = date.fromisoformat(created["registered_on"])
    expected_due = (registered + timedelta(days=30)).isoformat()
    assert created["registered_on"] != "2000-01-01"
    assert created["retention_due_on"] == expected_due

    listed = client.get("/api/items")
    assert listed.status_code == 200
    listed_item = next(i for i in listed.json()["items"] if i["id"] == created["id"])
    assert listed_item["registered_on"] == created["registered_on"]
    assert listed_item["retention_due_on"] == expected_due

    monkeypatch.setattr(repository, "today", lambda: date(2026, 1, 31))
    boundary_resp = client.post(
        "/api/items",
        json={
            "name": "지갑",
            "category": "지갑·카드",
            "found_place": "2층 회의실",
        },
    )
    assert boundary_resp.status_code == 201
    boundary_item = boundary_resp.json()
    assert boundary_item["registered_on"] == "2026-01-31"
    assert boundary_item["retention_due_on"] == "2026-03-02"

    after_list = client.get("/api/items").json()["items"]
    saved_boundary = next(i for i in after_list if i["id"] == boundary_item["id"])
    assert saved_boundary["registered_on"] == "2026-01-31"
    assert saved_boundary["retention_due_on"] == "2026-03-02"
