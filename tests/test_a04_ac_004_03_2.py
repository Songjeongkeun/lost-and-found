from pathlib import Path
import re

LIST_SCREEN_PATH = (
    Path(__file__).resolve().parent.parent
    / "frontend"
    / "src"
    / "screens"
    / "LostItemListScreen.jsx"
)


def test_AC_004_03_list_screen_hides_revert_button_for_stored():
    source = LIST_SCREEN_PATH.read_text(encoding="utf-8")

    assert "const STORED = '보관 중';" in source
    assert "const FOUND = '주인 찾음';" in source
    assert "item.status === STORED && (" in source
    assert "item.status === FOUND && (" in source

    before_stored, after_stored_start = source.split("item.status === STORED && (", 1)
    stored_block, found_section = after_stored_start.split("item.status === FOUND && (", 1)

    assert "되돌리기" not in before_stored
    assert "주인 찾음" in stored_block
    assert "되돌리기" not in stored_block
    assert "handleRevert" not in stored_block
    assert re.search(
        r"<button[^>]*onClick=\{\(\)\s*=>\s*handleRevert\(item\)\}[^>]*>\s*되돌리기\s*</button>",
        found_section,
    )
