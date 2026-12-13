from datetime import date
from pathlib import Path
import re


FRONT_SRC = Path(__file__).resolve().parent.parent / "frontend" / "src"


def test_AC_003_01_list_screen_claims_item_and_shows_claimer_and_date(client):
    list_src = (FRONT_SRC / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
    api_src = (FRONT_SRC / "api.js").read_text(encoding="utf-8")

    # 보관 중인 물건에 받아 가는 사람 이름 입력칸과 '주인 찾음' 버튼이 제공된다
    assert "item.status === STORED && (" in list_src
    stored_block = list_src.split("item.status === STORED && (", 1)[1].split("item.status === FOUND && (", 1)[0]
    assert "받아 가는 사람 이름" in stored_block
    assert "setNames" in stored_block
    assert "handleClaim(item)" in stored_block
    assert "주인 찾음" in stored_block

    # 처리 시 /api/items/{id}/claim 호출 후 목록을 다시 불러와 화면 상태를 갱신한다
    assert "await claimItem(item.id, name);" in list_src
    assert "reload();" in list_src
    assert re.search(r"listItems\(\{\s*q,\s*category\s*\}\)", list_src)
    assert "setData(result);" in list_src
    assert "claimItem(id, claimedBy)" in api_src
    assert "`/api/items/${id}/claim`" in api_src
    assert "{ claimed_by: claimedBy }" in api_src

    # 상태 배지와 받아 간 사람 이름, 처리일이 화면에 렌더링된다
    assert "{item.status}" in list_src
    assert "item.status === STORED ? 'badge stored' : 'badge found'" in list_src
    assert "item.claimed_by && (" in list_src
    assert "<dt>받아 간 사람</dt>" in list_src
    assert "<dd>{item.claimed_by}</dd>" in list_src
    assert "<dt>처리일</dt>" in list_src
    assert "<dd>{item.claimed_on}</dd>" in list_src

    # 화면이 호출하는 API 흐름으로 상태 변경과 이름·처리일 반환을 확인한다
    created = client.post(
        "/api/items",
        json={"name": "무선 마우스", "category": "전자기기", "found_place": "3층 회의실"},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    claimed = client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "김철수"})
    assert claimed.status_code == 200

    listed = client.get("/api/items")
    assert listed.status_code == 200
    body = listed.json()
    assert body["stored_count"] == 0
    item = body["items"][0]
    assert item["id"] == item_id
    assert item["status"] == "주인 찾음"
    assert item["claimed_by"] == "김철수"
    assert date.fromisoformat(item["claimed_on"]).isoformat() == item["claimed_on"]
