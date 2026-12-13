"""SQLite 연결과 스키마. DB 경로는 환경 변수 LOST_ITEMS_DB (기본값: ./lost_items.db)."""
import os
import sqlite3

DEFAULT_DB_PATH = "lost_items.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS lost_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT '기타'
        CHECK (category IN ('전자기기','지갑·카드','옷·가방','기타')),
    found_place TEXT NOT NULL,
    description TEXT,
    registered_on DATE NOT NULL,
    retention_due_on DATE NOT NULL,
    status TEXT NOT NULL DEFAULT '보관 중'
        CHECK (status IN ('보관 중','주인 찾음')),
    claimed_by TEXT,
    claimed_on DATE,
    CHECK (
        (status = '주인 찾음' AND claimed_by IS NOT NULL AND claimed_on IS NOT NULL)
        OR (status = '보관 중' AND claimed_by IS NULL AND claimed_on IS NULL)
    )
);
"""


def get_db_path() -> str:
    return os.environ.get("LOST_ITEMS_DB", DEFAULT_DB_PATH)


def get_conn(path: str | None = None) -> sqlite3.Connection:
    """연결을 열고 스키마를 보장한다. 호출한 쪽이 close 한다.

    쓰기는 `with conn:` 블록 안에서 하면 실패 시 자동으로 롤백된다.
    """
    conn = sqlite3.connect(path or get_db_path(), check_same_thread=False, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn
