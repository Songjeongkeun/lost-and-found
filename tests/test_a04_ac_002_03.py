"""AC-002-03: 물건 이름이나 발견 장소가 비어 있으면 등록되지 않는다."""


def test_AC_002_03_reject_empty_name_or_found_place(client):
    for empty_name in ("", "   "):
        res = client.post(
            "/api/items",
            json={"name": empty_name, "category": "기타", "found_place": "1층 로비"},
        )
        assert res.status_code == 422
        assert res.json()["detail"] == "물건 이름을 입력해 주세요"

    for empty_place in ("", "   "):
        res = client.post(
            "/api/items",
            json={"name": "우산", "category": "기타", "found_place": empty_place},
        )
        assert res.status_code == 422
        assert res.json()["detail"] == "발견 장소를 입력해 주세요"

    missing_name = client.post(
        "/api/items",
        json={"category": "기타", "found_place": "1층 로비"},
    )
    assert missing_name.status_code == 422

    missing_place = client.post(
        "/api/items",
        json={"name": "우산", "category": "기타"},
    )
    assert missing_place.status_code == 422

    both_empty = client.post(
        "/api/items",
        json={"name": "   ", "category": "기타", "found_place": ""},
    )
    assert both_empty.status_code == 422

    listed = client.get("/api/items")
    assert listed.status_code == 200
    assert listed.json()["items"] == []
    assert listed.json()["stored_count"] == 0
