from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"


def test_AC_001_04_list_screen_shows_empty_message():
    list_screen = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_js = (FRONT / "api.js").read_text(encoding="utf-8")
    app_jsx = (FRONT / "App.jsx").read_text(encoding="utf-8")

    # 기본 화면이 목록 화면(LostItemListScreen)인지 확인
    assert "useState('list')" in app_jsx
    assert "<LostItemListScreen" in app_jsx

    # 검색어와 분류 선택 변경 시 API 조회를 다시 수행하는지 확인
    assert "onChange={(e) => setQ(e.target.value)}" in list_screen
    assert "onChange={(e) => setCategory(e.target.value)}" in list_screen
    assert "listItems({ q, category })" in list_screen
    assert "[q, category, reloadKey]" in list_screen
    assert "params.set('q'" in api_js
    assert "params.set('category'" in api_js
    assert "/api/items" in api_js

    # 조회 완료 후 오류가 없고 결과 배열이 비었을 때 빈 결과 문구를 표시하는지 확인
    empty_condition = "loaded && !listError && data.items.length === 0"
    assert empty_condition in list_screen
    empty_block = list_screen.split(empty_condition)[1].split("data.items.length > 0")[0]
    assert '<p className="empty">조건에 맞는 물건이 없습니다</p>' in empty_block
    assert "data.items.length > 0" in list_screen
