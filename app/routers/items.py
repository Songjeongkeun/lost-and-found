"""/api/items 엔드포인트."""
import sqlite3
from typing import Any, Callable

from fastapi import APIRouter, Body

from .. import db, repository, schemas
from ..schemas import ApiError

router = APIRouter(prefix="/api/items")


def _run(fn: Callable[[sqlite3.Connection], Any]) -> Any:
    conn = None
    try:
        conn = db.get_conn()
        return fn(conn)
    except sqlite3.Error:
        raise ApiError(500, schemas.MSG_SAVE_FAILED)
    finally:
        if conn is not None:
            conn.close()


@router.get("")
def list_items(q: str | None = None, category: str | None = None):
    cat = schemas.validate_category_filter(category)
    return _run(lambda conn: repository.list_items(conn, q, cat))


@router.post("", status_code=201)
def create_item(payload: Any = Body(default=None)):
    values = schemas.validate_new_item(payload)
    return _run(lambda conn: repository.create_item(conn, **values))


@router.post("/{item_id}/claim")
def claim_item(item_id: int, payload: Any = Body(default=None)):
    claimed_by = schemas.validate_claim(payload)
    try:
        return _run(lambda conn: repository.claim_item(conn, item_id, claimed_by))
    except repository.NotFound:
        raise ApiError(404, schemas.MSG_NOT_FOUND)
    except repository.Conflict:
        raise ApiError(409, schemas.MSG_ALREADY_FOUND)


@router.post("/{item_id}/revert")
def revert_item(item_id: int):
    try:
        return _run(lambda conn: repository.revert_item(conn, item_id))
    except repository.NotFound:
        raise ApiError(404, schemas.MSG_NOT_FOUND)
    except repository.Conflict:
        raise ApiError(409, schemas.MSG_NOT_REVERTIBLE)
