"""lost_items 테이블 접근 계층."""
import sqlite3
from datetime import date, datetime, timedelta, timezone

STORED = "보관 중"
FOUND = "주인 찾음"
RETENTION_DAYS = 30
# TODO(결정 필요): 날짜 기준 시간대. 기본값은 한국 표준시(UTC+9).
KST = timezone(timedelta(hours=9))


class NotFound(Exception):
    """해당 id의 물건이 없음."""


class Conflict(Exception):
    """현재 상태에서 허용되지 않는 상태 변경(동시 처리 포함)."""


def today() -> date:
    return datetime.now(KST).date()


def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def get_item(conn: sqlite3.Connection, item_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM lost_items WHERE id = ?", (item_id,)).fetchone()
    return dict(row) if row else None


def list_items(conn: sqlite3.Connection, q: str | None = None, category: str | None = None) -> dict:
    sql = "SELECT * FROM lost_items WHERE 1=1"
    params: list = []
    q = (q or "").strip()
    if q:
        sql += " AND name LIKE ? ESCAPE '\\'"
        params.append("%" + _escape_like(q) + "%")
    if category and category != "전체":
        sql += " AND category = ?"
        params.append(category)
    sql += " ORDER BY id DESC"
    items = [dict(r) for r in conn.execute(sql, params).fetchall()]
    stored_count = conn.execute(
        "SELECT COUNT(*) FROM lost_items WHERE status = ?", (STORED,)
    ).fetchone()[0]
    return {"stored_count": stored_count, "items": items}


def create_item(
    conn: sqlite3.Connection,
    name: str,
    category: str,
    found_place: str,
    description: str | None = None,
    on: date | None = None,
) -> dict:
    registered = on or today()
    due = registered + timedelta(days=RETENTION_DAYS)
    with conn:
        cur = conn.execute(
            "INSERT INTO lost_items (name, category, found_place, description,"
            " registered_on, retention_due_on, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                name.strip(),
                category,
                found_place.strip(),
                description or None,
                registered.isoformat(),
                due.isoformat(),
                STORED,
            ),
        )
        new_id = cur.lastrowid
    return get_item(conn, new_id)


def _raise_for_missing_update(conn: sqlite3.Connection, item_id: int) -> None:
    if get_item(conn, item_id) is None:
        raise NotFound()
    raise Conflict()


def claim_item(conn: sqlite3.Connection, item_id: int, claimed_by: str, on: date | None = None) -> dict:
    """보관 중 -> 주인 찾음. 조건부 UPDATE라 동시 요청 중 한 번만 반영된다."""
    with conn:
        cur = conn.execute(
            "UPDATE lost_items SET status = ?, claimed_by = ?, claimed_on = ?"
            " WHERE id = ? AND status = ?",
            (FOUND, claimed_by.strip(), (on or today()).isoformat(), item_id, STORED),
        )
        if cur.rowcount == 0:
            _raise_for_missing_update(conn, item_id)
    return get_item(conn, item_id)


def revert_item(conn: sqlite3.Connection, item_id: int) -> dict:
    """주인 찾음 -> 보관 중. 받아 간 사람 이름과 처리일을 비운다."""
    with conn:
        cur = conn.execute(
            "UPDATE lost_items SET status = ?, claimed_by = NULL, claimed_on = NULL"
            " WHERE id = ? AND status = ?",
            (STORED, item_id, FOUND),
        )
        if cur.rowcount == 0:
            _raise_for_missing_update(conn, item_id)
    return get_item(conn, item_id)
