from pathlib import Path


def test_AC_003_01_list_screen_claims_item_and_shows_claimer():
    front_dir = Path(__file__).resolve().parent.parent / "frontend" / "src"
    list_src = (front_dir / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_src = (front_dir / "api.js").read_text(encoding="utf-8")

    # 보관 중인 물건에 받아 가는 사람 이름 입력칸과 '주인 찾음' 처리 버튼이 제공된다
    assert "const STORED = '보관 중';" in list_src
    assert "const FOUND = '주인 찾음';" in list_src
    assert "item.status === STORED && (" in list_src
    stored_action_block = list_src.split("item.status === STORED && (")[1].split("item.status === FOUND && (")[0]
    assert "names[item.id]" in stored_action_block
    assert "onClick={() => handleClaim(item)}" in stored_action_block
    assert "주인 찾음" in stored_action_block

    # 처리 시 /api/items/{id}/claim API를 호출하고 목록을 다시 불러온다
    assert "await claimItem(item.id, name);" in list_src
    assert "reload();" in list_src
    assert "export function claimItem(id, claimedBy)" in api_src
    assert "postJson(`/api/items/${id}/claim`, { claimed_by: claimedBy })" in api_src

    # 상태가 '주인 찾음'으로 표시되고 받아 간 사람 이름과 처리일이 나타난다
    assert "{item.status}" in list_src
    assert "item.status === FOUND && (" in list_src
    found_fields_block = list_src.split("item.status === FOUND && (")[1].split("</dl>")[0]
    assert "<dt>받아 간 사람</dt>" in found_fields_block
    assert "<dd>{item.claimed_by}</dd>" in found_fields_block
    assert "<dt>처리일</dt>" in found_fields_block
    assert "<dd>{item.claimed_on}</dd>" in found_fields_block
