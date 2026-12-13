from pathlib import Path

LIST_SCREEN_PATH = (
    Path(__file__).resolve().parent.parent
    / "frontend"
    / "src"
    / "screens"
    / "LostItemListScreen.jsx"
)


def test_AC_004_03_list_screen_hides_revert_button_for_stored_item():
    list_source = LIST_SCREEN_PATH.read_text(encoding="utf-8")

    assert "const STORED = '보관 중';" in list_source
    assert "const FOUND = '주인 찾음';" in list_source
    assert "item.status === STORED && (" in list_source
    assert "item.status === FOUND && (" in list_source

    assert list_source.count("되돌리기") == 1

    before_found, after_found = list_source.split("item.status === FOUND && (", 1)
    assert "되돌리기" not in before_found

    stored_block = before_found.split("item.status === STORED && (", 1)[1]
    assert "주인 찾음" in stored_block
    assert "되돌리기" not in stored_block
    assert "handleRevert" not in stored_block

    found_block, after_found_block = after_found.split("{itemErrors", 1)
    assert "<button" in found_block
    assert "되돌리기" in found_block
    assert "handleRevert" in found_block
    assert "되돌리기" not in after_found_block
