from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST_SCREEN = (ROOT / "frontend" / "src" / "screens" / "LostItemListScreen.jsx").read_text(
    encoding="utf-8"
)


def test_AC_003_03_list_screen_hides_claim_button_for_claimed(client):
    assert "const STORED = '보관 중';" in LIST_SCREEN
    assert "const FOUND = '주인 찾음';" in LIST_SCREEN
    assert "item.status === STORED && (" in LIST_SCREEN
    assert "item.status === FOUND && (" in LIST_SCREEN

    stored_block = LIST_SCREEN.split("item.status === STORED && (")[1].split(
        "item.status === FOUND && ("
    )[0]
    found_block = LIST_SCREEN.split("item.status === FOUND && (")[1].split(
        "{itemErrors[item.id] && ("
    )[0]

    assert "handleClaim(item)" in stored_block
    assert "주인 찾음" in stored_block

    assert "주인 찾음" not in found_block
    assert "handleClaim" not in found_block
    assert "받아 가는 사람 이름" not in found_block
    assert "되돌리기" in found_block
    assert "handleRevert(item)" in found_block

    assert "setItemError(item.id, e.message);" in LIST_SCREEN
    assert "if (e.status === 409 || e.status === 404) reload();" in LIST_SCREEN

    created = client.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    first_claim = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "홍길동"},
    )
    assert first_claim.status_code == 200
    assert first_claim.json()["status"] == "주인 찾음"

    second_claim = client.post(
        f"/api/items/{item_id}/claim",
        json={"claimed_by": "김철수"},
    )
    assert second_claim.status_code == 409
    assert second_claim.json()["detail"] == "이미 주인이 찾아간 물건입니다"

    items = client.get("/api/items").json()["items"]
    assert len(items) == 1
    assert items[0]["status"] == "주인 찾음"
    assert items[0]["claimed_by"] == "홍길동"
