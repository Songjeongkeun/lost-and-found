from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"


def test_AC_004_01_list_screen_reverts_item_and_hides_claim_fields(client):
    list_src = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_src = (FRONT / "api.js").read_text(encoding="utf-8")

    # 화면에서 '주인 찾음' 물건의 '되돌리기' 버튼이 handleRevert -> revertItem -> reload 흐름으로 동작하는지 검증
    assert "const STORED = '보관 중';" in list_src
    assert "const FOUND = '주인 찾음';" in list_src
    assert "/api/items/${id}/revert" in api_src
    assert "method: 'POST'" in api_src

    found_block = list_src.split("item.status === FOUND && (")[1].split("itemErrors[item.id]")[0]
    assert "handleRevert(item)" in found_block
    assert "되돌리기" in found_block

    revert_fn = list_src.split("async function handleRevert(item) {")[1].split("return (")[0]
    assert "await revertItem(item.id);" in revert_fn
    assert "reload();" in revert_fn

    assert "setReloadKey((k) => k + 1)" in list_src
    assert "[q, category, reloadKey]" in list_src
    assert "setData(result);" in list_src

    # 상태 표시와 받아 간 사람 이름·처리일의 조건부 렌더링 검증
    assert "item.status === STORED ? 'badge stored' : 'badge found'" in list_src
    assert "{item.status}" in list_src

    claim_block = list_src.split("{item.claimed_by && (")[1].split(")}")[0]
    assert "받아 간 사람" in claim_block
    assert "{item.claimed_by}" in claim_block
    assert "처리일" in claim_block
    assert "{item.claimed_on}" in claim_block
    assert list_src.count("받아 간 사람") == 1
    assert list_src.count("처리일") == 1

    # 화면이 호출하는 API 응답에서도 되돌리기 후 상태가 '보관 중'이고 claim 필드가 비워지는지 검증
    created = client.post(
        "/api/items",
        json={"name": "우산", "category": "기타", "found_place": "로비"},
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
    reverted_body = reverted.json()
    assert reverted_body["status"] == "보관 중"
    assert reverted_body["claimed_by"] is None
    assert reverted_body["claimed_on"] is None

    listed = client.get("/api/items").json()
    assert listed["stored_count"] == 1
    assert listed["items"][0]["status"] == "보관 중"
    assert listed["items"][0]["claimed_by"] is None
    assert listed["items"][0]["claimed_on"] is None
