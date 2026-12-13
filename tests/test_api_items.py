import sqlite3
from datetime import date, timedelta

from app import repository


def create(client, name="우산", category="기타", place="로비", **extra):
    return client.post(
        "/api/items",
        json={"name": name, "category": category, "found_place": place, **extra},
    )


def test_AC_001_01_list_newest_first_with_fields(client):
    create(client, "첫째")
    create(client, "둘째")
    body = client.get("/api/items").json()
    assert [i["name"] for i in body["items"]] == ["둘째", "첫째"]
    item = body["items"][0]
    for key in ("id", "name", "category", "found_place", "description",
                "registered_on", "retention_due_on", "status", "claimed_by", "claimed_on"):
        assert key in item
    assert body["stored_count"] == 2


def test_AC_001_02_search(client):
    create(client, "Black Umbrella")
    create(client, "지갑")
    names = [i["name"] for i in client.get("/api/items", params={"q": "umbrella"}).json()["items"]]
    assert names == ["Black Umbrella"]


def test_AC_001_03_category_filter_all_and_invalid(client):
    create(client, "폰", "전자기기")
    create(client, "카드", "지갑·카드")
    r = client.get("/api/items", params={"category": "전자기기"}).json()
    assert [i["name"] for i in r["items"]] == ["폰"]
    assert r["stored_count"] == 2  # 필터와 무관
    assert len(client.get("/api/items", params={"category": "전체"}).json()["items"]) == 2
    bad = client.get("/api/items", params={"category": "없는분류"})
    assert bad.status_code == 422
    assert bad.json()["detail"] == "올바른 분류를 선택해 주세요"


def test_AC_001_04_empty_result(client):
    create(client, "폰")
    r = client.get("/api/items", params={"q": "없음", "category": "기타"})
    assert r.status_code == 200 and r.json()["items"] == []


def test_AC_002_01_create_returns_stored_item(client):
    r = create(client, "  노트북 ", "전자기기", " 3층 ", description="은색")
    assert r.status_code == 201
    body = r.json()
    assert body["status"] == "보관 중"
    assert body["name"] == "노트북" and body["found_place"] == "3층"
    assert body["description"] == "은색"
    assert body["claimed_by"] is None and body["claimed_on"] is None
    assert client.get("/api/items").json()["items"][0]["id"] == body["id"]


def test_AC_002_01_default_category(client):
    r = client.post("/api/items", json={"name": "열쇠", "found_place": "주차장"})
    assert r.status_code == 201 and r.json()["category"] == "기타"


def test_AC_002_02_due_30_days_after_registered(client):
    body = create(client).json()
    registered = date.fromisoformat(body["registered_on"])
    assert body["retention_due_on"] == (registered + timedelta(days=30)).isoformat()


def test_AC_002_03_empty_name_or_place_rejected(client):
    r = create(client, name="   ")
    assert r.status_code == 422 and r.json()["detail"] == "물건 이름을 입력해 주세요"
    r = create(client, place="  ")
    assert r.status_code == 422 and r.json()["detail"] == "발견 장소를 입력해 주세요"
    r = client.post("/api/items", json={"category": "기타"})
    assert r.status_code == 422
    assert client.get("/api/items").json()["items"] == []


def test_AC_002_03_limits_and_category_rejected(client):
    assert create(client, name="가" * 51).status_code == 422
    assert create(client, place="가" * 51).status_code == 422
    assert create(client, description="가" * 201).status_code == 422
    assert create(client, category="없음").status_code == 422
    assert create(client, name="가" * 50, description="가" * 200).status_code == 201


def test_AC_002_03_save_failure_returns_500(client, monkeypatch):
    def boom(*a, **k):
        raise sqlite3.OperationalError("disk")

    monkeypatch.setattr(repository, "create_item", boom)
    r = create(client)
    assert r.status_code == 500
    assert r.json()["detail"] == "저장하지 못했습니다. 다시 시도해 주세요"


def test_AC_002_04_persists_after_restart(client, make_client):
    create(client, "남는 물건")
    again = make_client()
    assert [i["name"] for i in again.get("/api/items").json()["items"]] == ["남는 물건"]


def test_AC_003_01_claim(client):
    item = create(client).json()
    r = client.post(f"/api/items/{item['id']}/claim", json={"claimed_by": " 홍길동 "})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "주인 찾음" and body["claimed_by"] == "홍길동"
    assert body["claimed_on"] == date.fromisoformat(body["claimed_on"]).isoformat()
    assert client.get("/api/items").json()["stored_count"] == 0


def test_AC_003_02_claim_empty_name_rejected(client):
    item = create(client).json()
    for payload in ({"claimed_by": "   "}, {}, None):
        r = client.post(f"/api/items/{item['id']}/claim", json=payload)
        assert r.status_code == 422
        assert r.json()["detail"] == "받아 가는 사람 이름을 입력해 주세요"
    r = client.post(f"/api/items/{item['id']}/claim", json={"claimed_by": "가" * 21})
    assert r.status_code == 422
    assert r.json()["detail"] == "받아 가는 사람 이름은 20자 이하로 입력해 주세요"
    assert client.get("/api/items").json()["items"][0]["status"] == "보관 중"


def test_AC_003_03_claim_twice_conflicts(client):
    item = create(client).json()
    client.post(f"/api/items/{item['id']}/claim", json={"claimed_by": "첫째"})
    r = client.post(f"/api/items/{item['id']}/claim", json={"claimed_by": "둘째"})
    assert r.status_code == 409
    assert r.json()["detail"] == "이미 주인이 찾아간 물건입니다"
    assert client.get("/api/items").json()["items"][0]["claimed_by"] == "첫째"


def test_AC_003_03_claim_missing_item_404(client):
    r = client.post("/api/items/999/claim", json={"claimed_by": "누구"})
    assert r.status_code == 404 and r.json()["detail"] == "물건을 찾을 수 없습니다"


def test_AC_003_04_claim_persists_after_restart(client, make_client):
    item = create(client).json()
    client.post(f"/api/items/{item['id']}/claim", json={"claimed_by": "홍길동"})
    saved = make_client().get("/api/items").json()["items"][0]
    assert saved["status"] == "주인 찾음" and saved["claimed_by"] == "홍길동"


def test_AC_004_01_revert_clears(client):
    item = create(client).json()
    client.post(f"/api/items/{item['id']}/claim", json={"claimed_by": "홍길동"})
    r = client.post(f"/api/items/{item['id']}/revert")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "보관 중"
    assert body["claimed_by"] is None and body["claimed_on"] is None
    listed = client.get("/api/items").json()["items"][0]
    assert listed["claimed_by"] is None and listed["claimed_on"] is None


def test_AC_004_02_claim_after_revert(client):
    item = create(client).json()
    client.post(f"/api/items/{item['id']}/claim", json={"claimed_by": "가"})
    client.post(f"/api/items/{item['id']}/revert")
    r = client.post(f"/api/items/{item['id']}/claim", json={"claimed_by": "나"})
    assert r.status_code == 200 and r.json()["claimed_by"] == "나"


def test_AC_004_03_revert_stored_conflicts(client):
    item = create(client).json()
    r = client.post(f"/api/items/{item['id']}/revert")
    assert r.status_code == 409
    assert r.json()["detail"] == "보관 중인 물건은 되돌릴 수 없습니다"
    assert client.get("/api/items").json()["items"][0]["status"] == "보관 중"
    assert client.post("/api/items/999/revert").status_code == 404
