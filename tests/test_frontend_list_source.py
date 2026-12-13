from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"
LIST = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
API = (FRONT / "api.js").read_text(encoding="utf-8")


def test_AC_001_01_list_shows_fields_and_count():
    for text in ("분실물 목록", "보관 중인 물건 수", "물건 등록", "발견 장소", "등록일", "보관 기한", "item.status"):
        assert text in LIST


def test_AC_001_02_search_input_calls_api():
    assert "검색어 (물건 이름)" in LIST
    assert "params.set('q'" in API


def test_AC_001_03_category_select_default_all():
    assert "'전체', '전자기기', '지갑·카드', '옷·가방', '기타'" in LIST
    assert "useState('전체')" in LIST
    assert "params.set('category'" in API


def test_AC_001_04_empty_message():
    assert "조건에 맞는 물건이 없습니다" in LIST


def test_AC_003_01_claim_calls_api_and_shows_claim_fields():
    assert "/claim" in API
    assert "받아 간 사람" in LIST and "처리일" in LIST


def test_AC_003_02_empty_name_message():
    assert "받아 가는 사람 이름을 입력해 주세요" in LIST


def test_AC_003_03_claim_button_only_when_stored():
    assert "item.status === STORED && (" in LIST
    assert "item.status === FOUND && (" in LIST
    stored_block = LIST.split("item.status === STORED && (")[1].split("item.status === FOUND && (")[0]
    assert "주인 찾음" in stored_block and "되돌리기" not in stored_block


def test_AC_003_04_reload_after_409():
    assert "e.status === 409" in LIST and "reload()" in LIST


def test_AC_004_01_revert_calls_api():
    assert "/revert" in API


def test_AC_004_03_revert_button_only_when_found():
    found_block = LIST.split("item.status === FOUND && (")[-1]
    assert "되돌리기" in found_block
    stored_block = LIST.split("item.status === STORED && (")[1].split("item.status === FOUND && (")[0]
    assert "되돌리기" not in stored_block
