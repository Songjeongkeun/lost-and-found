from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"
LIST_SCREEN = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
API_CLIENT = (FRONT / "api.js").read_text(encoding="utf-8")


def test_AC_001_04_list_screen_shows_empty_message():
    assert "onChange={(e) => setQ(e.target.value)}" in LIST_SCREEN
    assert "onChange={(e) => setCategory(e.target.value)}" in LIST_SCREEN
    assert "listItems({ q, category })" in LIST_SCREEN
    assert "}, [q, category, reloadKey]);" in LIST_SCREEN

    assert "params.set('q', q.trim())" in API_CLIENT
    assert "params.set('category', category)" in API_CLIENT
    assert "/api/items" in API_CLIENT

    assert "setData(result);" in LIST_SCREEN
    assert "setListError('');" in LIST_SCREEN
    assert "setLoaded(true);" in LIST_SCREEN

    assert "loaded && !listError && data.items.length === 0" in LIST_SCREEN
    assert '<p className="empty">조건에 맞는 물건이 없습니다</p>' in LIST_SCREEN
    assert "data.items.length > 0" in LIST_SCREEN
