from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"


def test_AC_003_03_list_screen_hides_claim_button_for_claimed_item(client):
    list_src = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")

    assert "const STORED = '보관 중';" in list_src
    assert "const FOUND = '주인 찾음';" in list_src
    assert "item.status === STORED && (" in list_src
    assert "item.status === FOUND && (" in list_src

    stored_block = list_src.split("item.status === STORED && (")[1].split("item.status === FOUND && (")[0]
    found_block = list_src.split("item.status === FOUND && (")[1].split("{itemErrors[item.id] && (")[0]

    assert "handleClaim" in stored_block
    assert "주인 찾음" in stored_block
    assert "되돌리기" not in stored_block

    assert "되돌리기" in found_block
    assert "handleRevert" in found_block
    assert "주인 찾음" not in found_block
    assert "handleClaim" not in found_block
    assert "<input" not in found_block

    assert "setItemError(item.id, e.message);" in list_src
    assert "if (e.status === 409 || e.status === 404) reload();" in list_src
    assert 'role="alert"' in list_src

    created = client.post(
        "/api/items",
        json={"name": "우산", "category": "기타", "found_place": "로비"},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    first_claim = client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "홍길동"})
    assert first_claim.status_code == 200
    assert first_claim.json()["status"] == "주인 찾음"

    second_claim = client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "김철수"})
    assert second_claim.status_code == 409
    assert second_claim.json()["detail"] == "이미 주인이 찾아간 물건입니다"

    items = client.get("/api/items").json()["items"]
    saved = next(i for i in items if i["id"] == item_id)
    assert saved["status"] == "주인 찾음"
    assert saved["claimed_by"] == "홍길동"
    assert saved["claimed_on"] == first_claim.json()["claimed_on"]
