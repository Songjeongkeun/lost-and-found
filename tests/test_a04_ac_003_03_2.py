from pathlib import Path


def test_AC_003_03_list_screen_hides_claim_button_when_already_claimed(client):
    front_src = Path(__file__).resolve().parent.parent / "frontend" / "src"
    list_source = (front_src / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_source = (front_src / "api.js").read_text(encoding="utf-8")

    # 화면 소스에서 '주인 찾음' 버튼과 이름 입력칸은 '보관 중' 상태 블록에만 존재해야 한다.
    assert "const STORED = '보관 중';" in list_source
    assert "const FOUND = '주인 찾음';" in list_source
    assert "item.status === STORED && (" in list_source
    assert "item.status === FOUND && (" in list_source

    stored_block = list_source.split("item.status === STORED && (")[1].split("item.status === FOUND && (")[0]
    found_block = list_source.split("item.status === FOUND && (")[1].split("{itemErrors[item.id] && (")[0]

    assert "handleClaim(item)" in stored_block
    assert "주인 찾음" in stored_block
    assert "handleClaim" not in found_block
    assert "주인 찾음" not in found_block
    assert "<input" not in found_block
    assert "되돌리기" in found_block

    # 동시 요청 등으로 이미 '주인 찾음'인 물건에 요청을 보내 409를 받으면 오류를 표시하고 목록을 다시 불러온다.
    assert "claimItem(" in list_source and "/claim" in api_source
    assert "setItemError(item.id, e.message);" in list_source
    assert "if (e.status === 409 || e.status === 404) reload();" in list_source

    # 실제 API로 처리 요청을 보내도 409로 거부되며 기존 처리 기록이 유지된다.
    created = client.post(
        "/api/items",
        json={"name": "검정 우산", "category": "기타", "found_place": "1층 로비"},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    first_claim = client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "홍길동"})
    assert first_claim.status_code == 200
    claimed_on = first_claim.json()["claimed_on"]

    second_claim = client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "김철수"})
    assert second_claim.status_code == 409
    assert second_claim.json()["detail"] == "이미 주인이 찾아간 물건입니다"

    listed = client.get("/api/items").json()
    assert listed["stored_count"] == 0
    item = listed["items"][0]
    assert item["status"] == "주인 찾음"
    assert item["claimed_by"] == "홍길동"
    assert item["claimed_on"] == claimed_on
