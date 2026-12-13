from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent.parent
FRONT = ROOT / "frontend" / "src"


def test_AC_001_04_list_screen_renders_empty_message():
    list_src = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_src = (FRONT / "api.js").read_text(encoding="utf-8")

    # 검색어(q)와 분류(category) 변경 시 목록 API를 다시 조회한다
    assert "onChange={(e) => setQ(e.target.value)}" in list_src
    assert "onChange={(e) => setCategory(e.target.value)}" in list_src
    assert "listItems({ q, category })" in list_src
    assert "[q, category, reloadKey]" in list_src
    assert "params.set('q', q.trim())" in api_src
    assert "params.set('category', category)" in api_src
    assert "/api/items" in api_src

    # 조회 성공 시 결과를 반영하고 로딩 완료 상태를 설정한다
    assert "setData(result);" in list_src
    assert "setListError('');" in list_src
    assert "setLoaded(true);" in list_src

    # 로딩 완료 후 오류가 없고 결과 항목이 0건일 때만 빈 결과 안내 문구를 렌더링한다
    empty_block = re.search(
        r"\{loaded\s*&&\s*!listError\s*&&\s*data\.items\.length\s*===\s*0\s*&&\s*\((.*?)\)\}",
        list_src,
        re.DOTALL,
    )
    assert empty_block is not None
    assert '<p className="empty">조건에 맞는 물건이 없습니다</p>' in empty_block.group(1)
    assert "{data.items.length > 0 && (" in list_src
