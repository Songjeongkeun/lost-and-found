from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"
LIST = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
API = (FRONT / "api.js").read_text(encoding="utf-8")


def test_AC_003_01_list_screen_claims_item_and_shows_owner_and_date():
    assert "item.status === STORED && (" in LIST
    assert "item.status === FOUND && (" in LIST
    stored_block = LIST.split("item.status === STORED && (")[1].split("item.status === FOUND && (")[0]
    assert "받아 가는 사람 이름 (20자 이하)" in stored_block
    assert "handleClaim(item)" in stored_block
    assert "주인 찾음" in stored_block

    assert "claimItem(item.id, name)" in LIST
    assert "reload()" in LIST
    assert "/api/items/${id}/claim" in API
    assert "claimed_by: claimedBy" in API

    assert "const FOUND = '주인 찾음';" in LIST
    assert "{item.status}" in LIST
    assert "item.claimed_by && (" in LIST
    assert "받아 간 사람" in LIST and "{item.claimed_by}" in LIST
    assert "처리일" in LIST and "{item.claimed_on}" in LIST
