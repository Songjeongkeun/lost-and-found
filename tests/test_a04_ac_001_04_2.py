from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"
LIST_SCREEN = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
API = (FRONT / "api.js").read_text(encoding="utf-8")


def test_AC_001_04_list_screen_shows_empty_message():
    # 검색어와 분류 선택 변경 시 목록 API를 다시 호출한다.
    assert "setQ(e.target.value)" in LIST_SCREEN
    assert "setCategory(e.target.value)" in LIST_SCREEN
    assert "listItems({ q, category })" in LIST_SCREEN
    assert "params.set('q'" in API
    assert "params.set('category'" in API
    assert "/api/items" in API

    # 조회 완료 후 오류가 없고 items가 비어 있으면 빈 결과 안내 문구를 표시한다.
    assert "setLoaded(true)" in LIST_SCREEN
    assert "data.items.length === 0" in LIST_SCREEN
    empty_block = LIST_SCREEN.split("data.items.length === 0")[1].split("data.items.length > 0")[0]
    assert "!listError" in LIST_SCREEN
    assert "조건에 맞는 물건이 없습니다" in empty_block
    assert "data.items.length > 0" in LIST_SCREEN
