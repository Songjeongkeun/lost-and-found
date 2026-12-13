from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST_SCREEN = (ROOT / "frontend" / "src" / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
API_CLIENT = (ROOT / "frontend" / "src" / "api.js").read_text(encoding="utf-8")


def test_AC_004_01_list_screen_reverts_item_and_hides_claimed_info(client):
    # 화면(LostItemListScreen): '주인 찾음' 상태일 때만 '되돌리기' 버튼이 보이고,
    # 클릭 시 handleRevert -> revertItem(item.id) 호출 후 reload()로 목록을 다시 불러온다.
    assert "const STORED = '보관 중';" in LIST_SCREEN
    assert "const FOUND = '주인 찾음';" in LIST_SCREEN
    assert "export function revertItem(id)" in API_CLIENT
    assert "/api/items/${id}/revert" in API_CLIENT
    assert "method: 'POST'" in API_CLIENT

    assert "async function handleRevert(item)" in LIST_SCREEN
    assert "await revertItem(item.id);" in LIST_SCREEN
    assert "reload();" in LIST_SCREEN
    assert "}, [q, category, reloadKey]);" in LIST_SCREEN
    assert "setData(result);" in LIST_SCREEN

    found_action_block = LIST_SCREEN.split("item.status === FOUND && (")[-1]
    assert "onClick={() => handleRevert(item)}" in found_action_block
    assert "되돌리기" in found_action_block

    # 목록 항목은 item.status를 표시하고, 받아 간 사람과 처리일은 item.claimed_by가 있을 때만 렌더링한다.
    assert "{item.status}" in LIST_SCREEN
    assert "{item.claimed_by && (" in LIST_SCREEN
    claimed_block = LIST_SCREEN.split("{item.claimed_by && (")[1].split(")}") [0]
    assert "<dt>받아 간 사람</dt>" in claimed_block
    assert "<dd>{item.claimed_by}</dd>" in claimed_block
    assert "<dt>처리일</dt>" in claimed_block
    assert "<dd>{item.claimed_on}</dd>" in claimed_block

    # 화면이 사용하는 API 흐름으로 '주인 찾음' -> '되돌리기' -> 목록 재조회 결과 검증
    created = client.post(
        "/api/items",
        json={"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    claimed = client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "홍길동"})
    assert claimed.status_code == 200
    assert claimed.json()["status"] == "주인 찾음"
    assert claimed.json()["claimed_by"] == "홍길동"
    assert claimed.json()["claimed_on"] is not None

    reverted = client.post(f"/api/items/{item_id}/revert")
    assert reverted.status_code == 200
    assert reverted.json()["status"] == "보관 중"
    assert reverted.json()["claimed_by"] is None
    assert reverted.json()["claimed_on"] is None

    reloaded = client.get("/api/items").json()
    assert reloaded["stored_count"] == 1
    item = reloaded["items"][0]
    assert item["status"] == "보관 중"
    assert item["claimed_by"] is None
    assert item["claimed_on"] is None
