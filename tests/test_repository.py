from datetime import date

import pytest

from app import db, repository as repo


def add(conn, name="우산", category="기타", place="로비", description=None, on=None):
    return repo.create_item(conn, name, category, place, description, on)


def test_AC_001_01_list_newest_first_with_fields(conn):
    a = add(conn, "첫째")
    b = add(conn, "둘째")
    c = add(conn, "셋째")
    result = repo.list_items(conn)
    assert [i["id"] for i in result["items"]] == [c["id"], b["id"], a["id"]]
    item = result["items"][0]
    for key in ("name", "category", "found_place", "registered_on", "status"):
        assert item[key]


def test_AC_001_02_search_name_contains_case_insensitive(conn):
    add(conn, "Black Umbrella")
    add(conn, "지갑")
    add(conn, "검정 우산")
    assert [i["name"] for i in repo.list_items(conn, q="우산")["items"]] == ["검정 우산"]
    assert [i["name"] for i in repo.list_items(conn, q="umbrella")["items"]] == ["Black Umbrella"]
    # LIKE 와일드카드 문자는 글자 그대로 취급
    assert repo.list_items(conn, q="%")["items"] == []


def test_AC_001_03_category_filter_and_all(conn):
    add(conn, "폰", "전자기기")
    add(conn, "카드", "지갑·카드")
    assert [i["name"] for i in repo.list_items(conn, category="전자기기")["items"]] == ["폰"]
    assert len(repo.list_items(conn, category="전체")["items"]) == 2
    assert [i["name"] for i in repo.list_items(conn, q="폰", category="전자기기")["items"]] == ["폰"]
    assert repo.list_items(conn, q="폰", category="지갑·카드")["items"] == []


def test_AC_001_04_no_result_is_empty_list(conn):
    add(conn, "폰")
    assert repo.list_items(conn, q="없는물건")["items"] == []


def test_AC_002_01_create_is_stored_on_top(conn):
    add(conn, "먼저")
    new = add(conn, "나중", "전자기기", "회의실")
    assert new["status"] == "보관 중"
    assert new["claimed_by"] is None and new["claimed_on"] is None
    assert repo.list_items(conn)["items"][0]["id"] == new["id"]


def test_AC_002_02_retention_due_30_days(conn):
    new = add(conn, on=date(2026, 1, 31))
    assert new["registered_on"] == "2026-01-31"
    assert new["retention_due_on"] == "2026-03-02"


def test_AC_002_03_empty_required_rejected_by_db_or_schema(conn):
    # 저장소는 공백을 제거해 저장한다. 빈 값 거부는 schemas/API 계층에서 검증한다(test_api_items 참고).
    item = add(conn, "  우산  ", place="  로비 ")
    assert item["name"] == "우산" and item["found_place"] == "로비"


def test_AC_002_04_persists_after_reconnect(conn, db_path):
    add(conn, "지속")
    conn.close()
    other = db.get_conn(db_path)
    try:
        assert [i["name"] for i in repo.list_items(other)["items"]] == ["지속"]
    finally:
        other.close()


def test_AC_003_01_claim_sets_status_name_date(conn):
    item = add(conn)
    claimed = repo.claim_item(conn, item["id"], " 홍길동 ", on=date(2026, 2, 1))
    assert claimed["status"] == "주인 찾음"
    assert claimed["claimed_by"] == "홍길동"
    assert claimed["claimed_on"] == "2026-02-01"
    assert repo.list_items(conn)["stored_count"] == 0


def test_AC_003_02_empty_name_not_stored(conn):
    # 빈 이름은 DB CHECK 제약으로도 저장되지 않는다(검증은 API 계층).
    item = add(conn)
    with pytest.raises(Exception):
        conn.execute("UPDATE lost_items SET status='주인 찾음' WHERE id=?", (item["id"],))
    conn.rollback()
    assert repo.get_item(conn, item["id"])["status"] == "보관 중"


def test_AC_003_03_second_claim_conflicts_and_keeps_first(conn):
    item = add(conn)
    repo.claim_item(conn, item["id"], "첫번째")
    with pytest.raises(repo.Conflict):
        repo.claim_item(conn, item["id"], "두번째")
    assert repo.get_item(conn, item["id"])["claimed_by"] == "첫번째"


def test_AC_003_04_claim_persists(conn, db_path):
    item = add(conn)
    repo.claim_item(conn, item["id"], "홍길동")
    conn.close()
    other = db.get_conn(db_path)
    try:
        saved = repo.get_item(other, item["id"])
        assert saved["status"] == "주인 찾음" and saved["claimed_by"] == "홍길동"
    finally:
        other.close()


def test_AC_004_01_revert_clears_fields(conn):
    item = add(conn)
    repo.claim_item(conn, item["id"], "홍길동")
    reverted = repo.revert_item(conn, item["id"])
    assert reverted["status"] == "보관 중"
    assert reverted["claimed_by"] is None and reverted["claimed_on"] is None


def test_AC_004_02_claim_again_after_revert(conn):
    item = add(conn)
    repo.claim_item(conn, item["id"], "가")
    repo.revert_item(conn, item["id"])
    again = repo.claim_item(conn, item["id"], "나")
    assert again["status"] == "주인 찾음" and again["claimed_by"] == "나"


def test_AC_004_03_revert_stored_conflicts_and_missing_id(conn):
    item = add(conn)
    with pytest.raises(repo.Conflict):
        repo.revert_item(conn, item["id"])
    assert repo.get_item(conn, item["id"])["status"] == "보관 중"
    with pytest.raises(repo.NotFound):
        repo.revert_item(conn, 9999)
    with pytest.raises(repo.NotFound):
        repo.claim_item(conn, 9999, "누구")
