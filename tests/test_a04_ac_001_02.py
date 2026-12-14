def test_AC_001_02_search_items_by_name(client):
    items_to_create = [
        {
            "name": "Black Wallet",
            "category": "지갑·카드",
            "found_place": "1층 로비",
            "description": "USB 포켓 있음",
        },
        {
            "name": "무선 이어폰 USB",
            "category": "전자기기",
            "found_place": "3층 회의실 A",
        },
        {
            "name": "노트북 USB 허브",
            "category": "전자기기",
            "found_place": "2층 라운지",
        },
        {
            "name": "검정 우산",
            "category": "기타",
            "found_place": "USB 충전존 앞",
        },
    ]
    for payload in items_to_create:
        res = client.post("/api/items", json=payload)
        assert res.status_code == 201

    res_lower = client.get("/api/items", params={"q": "usb"})
    assert res_lower.status_code == 200
    body_lower = res_lower.json()
    assert [item["name"] for item in body_lower["items"]] == [
        "노트북 USB 허브",
        "무선 이어폰 USB",
    ]
    assert body_lower["stored_count"] == 4

    res_trimmed = client.get("/api/items", params={"q": "  USB  "})
    assert res_trimmed.status_code == 200
    assert [item["name"] for item in res_trimmed.json()["items"]] == [
        "노트북 USB 허브",
        "무선 이어폰 USB",
    ]

    res_korean = client.get("/api/items", params={"q": "우산"})
    assert res_korean.status_code == 200
    assert [item["name"] for item in res_korean.json()["items"]] == ["검정 우산"]

    res_case = client.get("/api/items", params={"q": "wallet"})
    assert res_case.status_code == 200
    assert [item["name"] for item in res_case.json()["items"]] == ["Black Wallet"]

    res_blank = client.get("/api/items", params={"q": "   "})
    assert res_blank.status_code == 200
    assert len(res_blank.json()["items"]) == 4
