from pathlib import Path


def test_AC_003_03_hide_claim_button_for_claimed_item(client):
    list_path = (
        Path(__file__).resolve().parent.parent
        / "frontend"
        / "src"
        / "screens"
        / "LostItemListScreen.jsx"
    )
    list_source = list_path.read_text(encoding="utf-8")

    assert "const STORED = '보관 중'" in list_source
    assert "const FOUND = '주인 찾음'" in list_source
    assert "item.status === STORED && (" in list_source
    assert "item.status === FOUND && (" in list_source

    stored_block = list_source.split("item.status === STORED && (", 1)[1].split(
        "item.status === FOUND && (", 1
    )[0]
    found_block = list_source.split("item.status === FOUND && (", 1)[1].split(")}", 1)[0]

    assert "주인 찾음" in stored_block
    assert "handleClaim" in stored_block
    assert "주인 찾음" not in found_block
    assert "handleClaim" not in found_block
    assert "되돌리기" in found_block
    assert "e.status === 409" in list_source and "reload()" in list_source

    created = client.post(
        "/api/items",
        json={"name": "우산", "category": "기타", "found_place": "로비"},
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
