def _create_item(client, name, category="기타", found_place="로비", description=None):
    payload = {
        "name": name,
        "category": category,
        "found_place": found_place,
    }
    if description is not None:
        payload["description"] = description
    res = client.post("/api/items", json=payload)
    assert res.status_code == 201
    return res.json()


def test_AC_001_02_search_items_by_name_substring(client):
    _create_item(client, "검정 우산", category="기타", found_place="1층 로비")
    _create_item(client, "가죽 지갑", category="지갑·카드", found_place="2층 회의실")
    _create_item(client, "Black Umbrella", category="기타", found_place="정문")
    _create_item(
        client,
        "무선 이어폰",
        category="전자기기",
        found_place="우산 꽂이 옆",
        description="우산 아래에서 발견됨",
    )
    _create_item(client, "파란 장우산", category="기타", found_place="휴게실")

    res_ko = client.get("/api/items", params={"q": "우산"})
    assert res_ko.status_code == 200
    body_ko = res_ko.json()
    assert [item["name"] for item in body_ko["items"]] == ["파란 장우산", "검정 우산"]
    assert body_ko["stored_count"] == 5

    res_en = client.get("/api/items", params={"q": "  umbrella  "})
    assert res_en.status_code == 200
    body_en = res_en.json()
    assert [item["name"] for item in body_en["items"]] == ["Black Umbrella"]
    assert body_en["stored_count"] == 5

    res_wildcard = client.get("/api/items", params={"q": "%"})
    assert res_wildcard.status_code == 200
    assert res_wildcard.json()["items"] == []

    res_blank = client.get("/api/items", params={"q": "   "})
    assert res_blank.status_code == 200
    assert len(res_blank.json()["items"]) == 5
