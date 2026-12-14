"""AC-001-04: 검색이나 분류 선택 결과가 없으면 빈 목록을 반환하는지 검증."""


def test_AC_001_04_empty_search_or_category_returns_empty_list(client):
    created = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실 A"},
    )
    assert created.status_code == 201

    search_empty = client.get("/api/items", params={"q": "없는물건"})
    assert search_empty.status_code == 200
    assert search_empty.json() == {"stored_count": 1, "items": []}

    category_empty = client.get("/api/items", params={"category": "지갑·카드"})
    assert category_empty.status_code == 200
    assert category_empty.json() == {"stored_count": 1, "items": []}

    combined_empty = client.get("/api/items", params={"q": "이어폰", "category": "옷·가방"})
    assert combined_empty.status_code == 200
    assert combined_empty.json() == {"stored_count": 1, "items": []}
