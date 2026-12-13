from pathlib import Path

LIST_SCREEN = (
    Path(__file__).resolve().parent.parent
    / "frontend"
    / "src"
    / "screens"
    / "LostItemListScreen.jsx"
).read_text(encoding="utf-8")


def test_AC_003_02_list_screen_blocks_claim_with_empty_name():
    assert "받아 가는 사람 이름을 입력해 주세요" in LIST_SCREEN
    assert "async function handleClaim(item)" in LIST_SCREEN

    handle_claim_block = LIST_SCREEN.split("async function handleClaim(item)")[1].split(
        "async function handleRevert(item)"
    )[0]
    assert ".trim()" in handle_claim_block
    assert "if (!name)" in handle_claim_block
    assert "setItemError(item.id, NAME_REQUIRED)" in handle_claim_block
    assert "return;" in handle_claim_block
    assert "await claimItem(" in handle_claim_block

    guard_pos = handle_claim_block.index("if (!name)")
    return_pos = handle_claim_block.index("return;", guard_pos)
    claim_pos = handle_claim_block.index("await claimItem(")
    assert guard_pos < return_pos < claim_pos

    assert "onClick={() => handleClaim(item)}" in LIST_SCREEN
    assert "주인 찾음" in LIST_SCREEN
    assert "itemErrors[item.id]" in LIST_SCREEN
