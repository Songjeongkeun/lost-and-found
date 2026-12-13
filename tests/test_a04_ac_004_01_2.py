from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"


def test_AC_004_01_list_screen_reverts_item_and_clears_claim_info():
    list_src = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_src = (FRONT / "api.js").read_text(encoding="utf-8")

    assert "const STORED = '보관 중';" in list_src
    assert "const FOUND = '주인 찾음';" in list_src
    assert "{item.status}" in list_src

    revert_api_block = api_src.split("export function revertItem(id)")[1]
    assert "`/api/items/${id}/revert`" in revert_api_block
    assert "method: 'POST'" in revert_api_block

    handle_revert_block = list_src.split("async function handleRevert(item)")[1].split("return (")[0]
    assert "await revertItem(item.id);" in handle_revert_block
    assert "reload();" in handle_revert_block
    assert handle_revert_block.index("revertItem(item.id)") < handle_revert_block.index("reload()")

    found_actions_block = list_src.split("item.status === FOUND && (")[2]
    assert "onClick={() => handleRevert(item)}" in found_actions_block
    assert "되돌리기" in found_actions_block

    dl_block = list_src.split('<dl className="item-fields">')[1].split("</dl>")[0]
    common_fields, found_only_fields = dl_block.split("item.status === FOUND && (")
    assert "받아 간 사람" not in common_fields
    assert "처리일" not in common_fields
    assert "item.claimed_by" not in common_fields
    assert "item.claimed_on" not in common_fields

    assert "받아 간 사람" in found_only_fields
    assert "item.claimed_by" in found_only_fields
    assert "처리일" in found_only_fields
    assert "item.claimed_on" in found_only_fields
