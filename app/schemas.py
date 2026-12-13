"""요청 검증(앞뒤 공백 제거, 글자 수, 분류 값)과 한국어 오류 문구."""
from typing import Any

CATEGORIES = ("전자기기", "지갑·카드", "옷·가방", "기타")
DEFAULT_CATEGORY = "기타"

NAME_MAX = 50
PLACE_MAX = 50
DESCRIPTION_MAX = 200
CLAIMED_BY_MAX = 20

MSG_NAME_REQUIRED = "물건 이름을 입력해 주세요"
MSG_PLACE_REQUIRED = "발견 장소를 입력해 주세요"
MSG_INVALID = "입력 글자 수 또는 분류를 확인해 주세요"
MSG_CATEGORY_INVALID = "올바른 분류를 선택해 주세요"
MSG_CLAIMER_REQUIRED = "받아 가는 사람 이름을 입력해 주세요"
MSG_CLAIMER_TOO_LONG = "받아 가는 사람 이름은 20자 이하로 입력해 주세요"
MSG_ALREADY_FOUND = "이미 주인이 찾아간 물건입니다"
MSG_NOT_REVERTIBLE = "보관 중인 물건은 되돌릴 수 없습니다"
MSG_NOT_FOUND = "물건을 찾을 수 없습니다"
MSG_SAVE_FAILED = "저장하지 못했습니다. 다시 시도해 주세요"


class ApiError(Exception):
    def __init__(self, status: int, message: str, field: str | None = None):
        super().__init__(message)
        self.status = status
        self.message = message
        self.field = field


def _text(data: dict, key: str) -> str:
    value = data.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ApiError(422, f"{MSG_INVALID} ({key})", key)
    return value.strip()


def _as_dict(payload: Any) -> dict:
    if payload is None:
        return {}
    if not isinstance(payload, dict):
        raise ApiError(422, MSG_INVALID)
    return payload


def validate_new_item(payload: Any) -> dict:
    data = _as_dict(payload)
    name = _text(data, "name")
    if not name:
        raise ApiError(422, MSG_NAME_REQUIRED, "name")
    found_place = _text(data, "found_place")
    if not found_place:
        raise ApiError(422, MSG_PLACE_REQUIRED, "found_place")
    if len(name) > NAME_MAX:
        raise ApiError(422, f"{MSG_INVALID} (name)", "name")
    if len(found_place) > PLACE_MAX:
        raise ApiError(422, f"{MSG_INVALID} (found_place)", "found_place")
    description = _text(data, "description")
    if len(description) > DESCRIPTION_MAX:
        raise ApiError(422, f"{MSG_INVALID} (description)", "description")
    category = data.get("category")
    if category is None or category == "":
        category = DEFAULT_CATEGORY
    if not isinstance(category, str) or category not in CATEGORIES:
        raise ApiError(422, f"{MSG_INVALID} (category)", "category")
    return {
        "name": name,
        "category": category,
        "found_place": found_place,
        "description": description or None,
    }


def validate_claim(payload: Any) -> str:
    data = _as_dict(payload)
    claimed_by = _text(data, "claimed_by")
    if not claimed_by:
        raise ApiError(422, MSG_CLAIMER_REQUIRED, "claimed_by")
    if len(claimed_by) > CLAIMED_BY_MAX:
        raise ApiError(422, MSG_CLAIMER_TOO_LONG, "claimed_by")
    return claimed_by


def validate_category_filter(category: str | None) -> str | None:
    if category is None or category == "" or category == "전체":
        return None
    if category not in CATEGORIES:
        raise ApiError(422, MSG_CATEGORY_INVALID, "category")
    return category
