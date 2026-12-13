from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent.parent
FRONT_SRC = ROOT / "frontend" / "src"


def test_AC_001_01_list_screen_displays_item_fields(client):
    app_src = (FRONT_SRC / "App.jsx").read_text(encoding="utf-8")
    api_src = (FRONT_SRC / "api.js").read_text(encoding="utf-8")
    list_src = (FRONT_SRC / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")

    # 첫 화면이 분실물 목록 화면인지 확인
    assert "useState('list')" in app_src
    assert "<LostItemListScreen" in app_src

    # 목록 화면이 /api/items를 조회해 결과를 그대로 상태에 반영하는지 확인
    assert "listItems({ q, category })" in list_src
    assert "setData(result)" in list_src
    assert "/api/items" in api_src

    # 최근 등록 순 목록 영역이 전체 items를 재정렬·절단 없이 순회해 렌더링하는지 확인
    assert 'aria-label="분실물 목록 (최근 등록 순)"' in list_src
    map_match = re.search(r"data\.items\.map\(\(item\)\s*=>\s*\((.*?)\)\)\}", list_src, re.DOTALL)
    assert map_match is not None
    item_block = map_match.group(1)
    assert ".sort(" not in list_src and ".reverse(" not in list_src and "data.items.slice(" not in list_src

    # 각 물건 카드에 물건 이름, 분류, 발견 장소, 등록일, 보관 상태가 표시되는지 확인
    assert "{item.name}" in item_block
    assert "<dt>분류</dt>" in item_block and "{item.category}" in item_block
    assert "<dt>발견 장소</dt>" in item_block and "{item.found_place}" in item_block
    assert "<dt>등록일</dt>" in item_block and "{item.registered_on}" in item_block
    assert "{item.status}" in item_block

    # 목록 화면이 호출하는 API 응답이 모든 물건을 최근 등록 순과 필수 필드와 함께 반환하는지 확인
    created = []
    for name, category, place in (
        ("검정 우산", "기타", "1층 로비"),
        ("사원증 카드", "지갑·카드", "2층 카페"),
        ("무선 이어폰", "전자기기", "3층 회의실"),
    ):
        res = client.post(
            "/api/items",
            json={"name": name, "category": category, "found_place": place},
        )
        assert res.status_code == 201
        created.append(res.json())

    list_res = client.get("/api/items")
    assert list_res.status_code == 200
    items = list_res.json()["items"]

    assert len(items) == 3
    assert [item["name"] for item in items] == ["무선 이어폰", "사원증 카드", "검정 우산"]
    for item in items:
        assert item["name"]
        assert item["category"] in ("전자기기", "지갑·카드", "옷·가방", "기타")
        assert item["found_place"]
        assert item["registered_on"]
        assert item["status"] == "보관 중"
