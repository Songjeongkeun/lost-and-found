"""AC-001-01: 목록 조회 시 모든 물건이 필수 필드와 함께 최근 등록 순으로 반환되는지 검증."""
from datetime import date


def test_AC_001_01_list_items_sorted_newest_first(client):
    payloads = [
        {"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
        {"name": "가죽 지갑", "category": "지갑·카드", "found_place": "2층 카페테리아"},
        {"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실 A"},
    ]
    created = []
    for payload in payloads:
        res = client.post("/api/items", json=payload)
        assert res.status_code == 201
        created.append(res.json())

    claim_res = client.post(
        f"/api/items/{created[1]['id']}/claim",
        json={"claimed_by": "김민지"},
    )
    assert claim_res.status_code == 200

    res = client.get("/api/items")
    assert res.status_code == 200
    data = res.json()

    assert data["stored_count"] == 2
    items = data["items"]
    assert len(items) == 3

    assert [item["id"] for item in items] == [
        created[2]["id"],
        created[1]["id"],
        created[0]["id"],
    ]
    assert [item["name"] for item in items] == [
        "무선 이어폰",
        "가죽 지갑",
        "검정 우산",
    ]

    expected = [
        ("무선 이어폰", "전자기기", "3층 회의실 A", "보관 중"),
        ("가죽 지갑", "지갑·카드", "2층 카페테리아", "주인 찾음"),
        ("검정 우산", "기타", "1층 로비", "보관 중"),
    ]
    for item, (name, category, found_place, status) in zip(items, expected):
        assert item["name"] == name
        assert item["category"] == category
        assert item["found_place"] == found_place
        assert item["status"] == status
        assert item["registered_on"]
        date.fromisoformat(item["registered_on"])
