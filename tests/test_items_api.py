"""/api/items 백엔드 검증 (AC-001-01 ~ AC-004-03)."""
from datetime import date, timedelta


def create(client, name="무선 이어폰", category="전자기기", found_place="3층 회의실 A", **extra):
    body = {"name": name, "category": category, "found_place": found_place, **extra}
    return client.post("/api/items", json=body)


def names(client, **params):
    r = client.get("/api/items", params=params)
    assert r.status_code == 200
    return [i["name"] for i in r.json()["items"]]


# ---------- FEAT-001 ----------
def test_AC_001_01_list_newest_first_with_fields(client):
    create(client, name="첫째")
    create(client, name="둘째")
    create(client, name="셋째")
    data = client.get("/api/items").json()
    assert [i["name"] for i in data["items"]] == ["셋째", "둘째", "첫째"]
    item = data["items"][0]
    for key in ("name", "category", "found_place", "registered_on", "status", "retention_due_on"):
        assert item[key]
    assert data["stored_count"] == 3


def test_AC_001_02_search_by_name_case_insensitive(client):
    create(client, name="Black Wallet")
    create(client, name="우산")
    assert names(client, q="wall") == ["Black Wallet"]
    assert names(client, q="WALLET") == ["Black Wallet"]
    assert names(client, q="산") == ["우산"]


def test_AC_001_03_category_filter_and_all(client):
    create(client, name="이어폰", category="전자기기")
    create(client, name="지갑", category="지갑·카드")
    assert names(client, category="지갑·카드") == ["지갑"]
    assert sorted(names(client, category="전체")) == ["이어폰", "지갑"]
    assert names(client, q="이어", category="지갑·카드") == []
    bad = client.get("/api/items", params={"category": "없는분류"})
    assert bad.status_code == 422
    assert bad.json()["detail"] == "올바른 분류를 선택해 주세요"


def test_AC_001_04_no_result_is_empty_list(client):
    create(client, name="우산")
    r = client.get("/api/items", params={"q": "없는물건"})
    assert r.status_code == 200
    assert r.json()["items"] == []


# ---------- FEAT-002 ----------
def test_AC_002_01_register_shows_on_top_as_stored(client):
    create(client, name="먼저")
    r = create(client, name="나중", description="  특징  ")
    assert r.status_code == 201
    body = r.json()
    assert body["status"] == "보관 중"
    assert body["claimed_by"] is None and body["claimed_on"] is None
    assert body["description"] == "특징"
    assert names(client)[0] == "나중"


def test_AC_002_01_default_category_is_etc(client):
    r = client.post("/api/items", json={"name": "물건", "found_place": "로비"})
    assert r.status_code == 201 and r.json()["category"] == "기타"


def test_AC_002_02_retention_due_is_30_days_after_registration(client):
    body = create(client).json()
    registered = date.fromisoformat(body["registered_on"])
    assert date.fromisoformat(body["retention_due_on"]) == registered + timedelta(days=30)


def test_AC_002_03_blank_name_or_place_is_rejected(client):
    r = create(client, name="   ")
    assert r.status_code == 422 and r.json()["detail"] == "물건 이름을 입력해 주세요"
    r = create(client, found_place="")
    assert r.status_code == 422 and r.json()["detail"] == "발견 장소를 입력해 주세요"
    r = client.post("/api/items", json={"category": "기타"})
    assert r.status_code == 422
    assert client.get("/api/items").json()["items"] == []


def test_AC_002_03_length_and_category_limits(client):
    assert create(client, name="가" * 51).status_code == 422
    assert create(client, found_place="가" * 51).status_code == 422
    assert create(client, description="가" * 201).status_code == 422
    assert create(client, category="없는분류").status_code == 422
    assert create(client, name="가" * 50, found_place="나" * 50, description="다" * 200).status_code == 201


def test_AC_002_04_registered_item_survives_reload(client, make_client):
    create(client, name="오래 남는 물건")
    fresh = make_client()  # 새로고침/서버 재시작 시뮬레이션
    assert names(fresh) == ["오래 남는 물건"]


# ---------- FEAT-003 ----------
def test_AC_003_01_claim_sets_status_name_and_date(client):
    item_id = create(client).json()["id"]
    r = client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "  김민지  "})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "주인 찾음"
    assert body["claimed_by"] == "김민지"
    assert body["claimed_on"] == date.today().isoformat() or body["claimed_on"]
    assert client.get("/api/items").json()["stored_count"] == 0


def test_AC_003_02_empty_claimer_is_rejected(client):
    item_id = create(client).json()["id"]
    for payload in ({"claimed_by": "   "}, {"claimed_by": ""}, {}):
        r = client.post(f"/api/items/{item_id}/claim", json=payload)
        assert r.status_code == 422
        assert r.json()["detail"] == "받아 가는 사람 이름을 입력해 주세요"
    r = client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "가" * 21})
    assert r.status_code == 422
    assert client.get("/api/items").json()["items"][0]["status"] == "보관 중"


def test_AC_003_03_already_claimed_item_cannot_be_claimed_again(client):
    item_id = create(client).json()["id"]
    client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "먼저"})
    r = client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "나중"})
    assert r.status_code == 409
    assert r.json()["detail"] == "이미 주인이 찾아간 물건입니다"
    assert client.get("/api/items").json()["items"][0]["claimed_by"] == "먼저"


def test_AC_003_03_claim_unknown_id_is_404(client):
    r = client.post("/api/items/9999/claim", json={"claimed_by": "누구"})
    assert r.status_code == 404 and r.json()["detail"] == "물건을 찾을 수 없습니다"


def test_AC_003_04_claim_survives_reload(client, make_client):
    item_id = create(client).json()["id"]
    client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "김민지"})
    item = make_client().get("/api/items").json()["items"][0]
    assert item["status"] == "주인 찾음" and item["claimed_by"] == "김민지"


# ---------- FEAT-004 ----------
def test_AC_004_01_revert_clears_claim(client):
    item_id = create(client).json()["id"]
    client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "김민지"})
    r = client.post(f"/api/items/{item_id}/revert")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "보관 중"
    assert body["claimed_by"] is None and body["claimed_on"] is None
    listed = client.get("/api/items").json()["items"][0]
    assert listed["claimed_by"] is None and listed["claimed_on"] is None


def test_AC_004_02_reverted_item_can_be_claimed_again(client):
    item_id = create(client).json()["id"]
    client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "김민지"})
    client.post(f"/api/items/{item_id}/revert")
    r = client.post(f"/api/items/{item_id}/claim", json={"claimed_by": "이서연"})
    assert r.status_code == 200 and r.json()["claimed_by"] == "이서연"


def test_AC_004_03_revert_of_stored_item_is_conflict(client):
    item_id = create(client).json()["id"]
    r = client.post(f"/api/items/{item_id}/revert")
    assert r.status_code == 409
    assert r.json()["detail"] == "보관 중인 물건은 되돌릴 수 없습니다"
    assert client.get("/api/items").json()["items"][0]["status"] == "보관 중"


def test_AC_004_03_revert_unknown_id_is_404(client):
    assert client.post("/api/items/9999/revert").status_code == 404


# ---------- 실행 계약 ----------
def test_health_and_version(client, monkeypatch):
    assert client.get("/health").json() == {"status": "ok"}
    monkeypatch.setenv("GIT_SHA", "abc123")
    assert client.get("/version").json() == {"sha": "abc123"}
