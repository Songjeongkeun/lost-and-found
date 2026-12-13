from pathlib import Path


def test_AC_004_03_hide_revert_button_for_stored_item():
    list_screen_path = (
        Path(__file__).resolve().parent.parent
        / "frontend"
        / "src"
        / "screens"
        / "LostItemListScreen.jsx"
    )
    source = list_screen_path.read_text(encoding="utf-8")

    assert "const STORED = '보관 중';" in source
    assert "const FOUND = '주인 찾음';" in source
    assert "item.status === STORED && (" in source
    assert "item.status === FOUND && (" in source

    before_found, after_found = source.split("item.status === FOUND && (", 1)
    stored_block = before_found.split("item.status === STORED && (", 1)[1]
    found_block, after_found_block = after_found.split(")}", 1)

    assert "주인 찾음" in stored_block
    assert "되돌리기" not in stored_block
    assert "handleRevert" not in stored_block

    assert "<button" in found_block
    assert "되돌리기" in found_block

    assert "되돌리기" not in before_found
    assert "되돌리기" not in after_found_block
