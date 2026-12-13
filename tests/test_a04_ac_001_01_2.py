from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"


def test_AC_001_01_list_screen_renders_item_fields():
    list_src = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_src = (FRONT / "api.js").read_text(encoding="utf-8")
    app_src = (FRONT / "App.jsx").read_text(encoding="utf-8")

    # 초기 화면은 목록 화면(LostItemListScreen)이며 /api/items를 조회한다.
    assert "useState('list')" in app_src
    assert "<LostItemListScreen" in app_src
    assert "listItems(" in list_src
    assert "/api/items" in api_src

    # 서버가 내려주는 최근 등록 순(id 내림차순)을 클라이언트에서 임의로 재정렬하지 않고 그대로 렌더링한다.
    assert "최근 등록 순" in list_src
    assert ".sort(" not in list_src
    assert ".reverse(" not in list_src
    assert "data.items.map((item) => (" in list_src

    # 목록의 각 물건 카드에 물건 이름, 분류, 발견 장소, 등록일, 보관 상태가 모두 표시된다.
    item_block = list_src.split("data.items.map((item) => (")[1].split("</ul>")[0]
    for expr in (
        "item.name",
        "item.category",
        "item.found_place",
        "item.registered_on",
        "item.status",
    ):
        assert expr in item_block

    for label in ("분류", "발견 장소", "등록일"):
        assert label in item_block
