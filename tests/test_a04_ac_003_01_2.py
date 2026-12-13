from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"
LIST_SCREEN = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
API_CLIENT = (FRONT / "api.js").read_text(encoding="utf-8")


def test_AC_003_01_list_screen_renders_claim_action_and_info():
    assert "const STORED = '보관 중';" in LIST_SCREEN
    assert "const FOUND = '주인 찾음';" in LIST_SCREEN
    assert "{item.status}" in LIST_SCREEN

    stored_block = LIST_SCREEN.split("item.status === STORED && (")[1].split("item.status === FOUND && (")[0]
    assert "받아 가는 사람 이름" in stored_block
    assert "names[item.id]" in stored_block
    assert "handleClaim(item)" in stored_block
    assert "주인 찾음" in stored_block

    assert "async function handleClaim(item)" in LIST_SCREEN
    assert "await claimItem(item.id, name);" in LIST_SCREEN
    assert "reload();" in LIST_SCREEN.split("async function handleClaim(item)")[1].split("async function handleRevert(item)")[0]

    assert "/api/items/${id}/claim" in API_CLIENT
    assert "claimed_by: claimedBy" in API_CLIENT

    claimed_info_block = LIST_SCREEN.split("item.claimed_by && (")[1].split("</dl>")[0]
    assert "받아 간 사람" in claimed_info_block
    assert "{item.claimed_by}" in claimed_info_block
    assert "처리일" in claimed_info_block
    assert "{item.claimed_on}" in claimed_info_block
