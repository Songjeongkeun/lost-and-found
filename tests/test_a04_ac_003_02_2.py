from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"
LIST_SCREEN = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")


def test_AC_003_02_list_screen_validates_empty_claimed_by():
    assert "const NAME_REQUIRED = '받아 가는 사람 이름을 입력해 주세요'" in LIST_SCREEN
    assert "onClick={() => handleClaim(item)}" in LIST_SCREEN
    assert "itemErrors[item.id]" in LIST_SCREEN

    handle_claim = LIST_SCREEN.split("async function handleClaim(item)")[1].split(
        "async function handleRevert(item)"
    )[0]
    before_claim_api = handle_claim.split("claimItem(")[0]

    assert ".trim()" in before_claim_api
    assert "if (!name)" in before_claim_api
    assert "setItemError(item.id, NAME_REQUIRED)" in before_claim_api
    assert "return;" in before_claim_api
    assert before_claim_api.index("if (!name)") < before_claim_api.index("return;")
