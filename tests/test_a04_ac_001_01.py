from datetime import date


def test_AC_001_01_list_all_items_recent_first(client):
    payloads = [
        {"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
        {"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
        {"name": "가죽 지갑", "category": "지갑·카드", "found_place": "사내 카페"},
        {"name": "남색 백팩", "category": "옷·가방", "found_place": "지하 주차장"},
    ]

    created_items = []
    for payload in payloads:
        res = client.post("/api/items", json=payload)
        assert res.status_code == 201
        created_items.append(res.json())

    # 보관 상태가 '주인 찾음'인 물건도 목록에 함께 나타나는지 검증하기 위해 1건 처리
    claim_res = client.post(
        f"/api/items/{created_items[1]['id']}/claim",
        json={"claimed_by": "김사과"},
    )
    assert claim_res.status_code == 200

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    body = list_res.json()

    items = body["items"]
    assert len(items) == len(created_items)
    assert body["stored_count"] == 3

    # 가장 최근에 등록한 물건부터 나타나는지 확인 (id 내림차순)
    assert [item["id"] for item in items] == [item["id"] for item in reversed(created_items)]
    assert [item["name"] for item in items] == [
        "남색 백팩",
        "가죽 지갑",
        "무선 이어폰",
        "검정 우산",
    ]

    expected_by_id = {
        created_items[0]["id"]: {**payloads[0], "status": "보관 중"},
        created_items[1]["id"]: {**payloads[1], "status": "주인 찾음"},
        created_items[2]["id"]: {**payloads[2], "status": "보관 중"},
        created_items[3]["id"]: {**payloads[3], "status": "보관 중"},
    }

    for item in items:
        expected = expected_by_id[item["id"]]
        assert item["name"] == expected["name"]
        assert item["category"] == expected["category"]
        assert item["found_place"] == expected["found_place"]
        assert item["status"] == expected["status"]
        assert item["registered_on"] == date.fromisoformat(item["registered_on"]).isoformat()
