from pathlib import Path

LIST_SCREEN = (
    Path(__file__).resolve().parent.parent
    / "frontend"
    / "src"
    / "screens"
    / "LostItemListScreen.jsx"
)


def test_AC_004_03_list_screen_hides_revert_button_for_stored_item():
    source = LIST_SCREEN.read_text(encoding="utf-8")

    assert "const STORED = '보관 중';" in source
    assert "const FOUND = '주인 찾음';" in source
    assert "item.status === STORED && (" in source
    assert "item.status === FOUND && (" in source

    before_found, found_and_after = source.split("item.status === FOUND && (", 1)
    stored_block = before_found.split("item.status === STORED && (", 1)[1]
    found_block, after_found = found_and_after.split(")}", 1)

    assert "주인 찾음" in stored_block
    assert "되돌리기" not in stored_block
    assert "handleRevert" not in stored_block

    assert "되돌리기" in found_block
    assert "handleRevert" in found_block

    assert "되돌리기" not in before_found
    assert "되돌리기" not in after_found
