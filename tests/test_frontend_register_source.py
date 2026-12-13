from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"
REGISTER = (FRONT / "screens" / "LostItemRegisterScreen.jsx").read_text(encoding="utf-8")
API = (FRONT / "api.js").read_text(encoding="utf-8")
APP = (FRONT / "App.jsx").read_text(encoding="utf-8")


def test_AC_002_01_form_fields_default_category_and_submit():
    for text in ("분실물 등록", "물건 이름 (필수, 50자 이하)", "발견 장소 (필수, 50자 이하)", "설명 (선택, 200자 이하)"):
        assert text in REGISTER
    assert "DEFAULT_CATEGORY = '기타'" in REGISTER
    assert "createItem(" in REGISTER
    assert "/api/items" in API


def test_AC_002_02_server_provides_due_date_not_client():
    assert "retention_due_on" not in REGISTER


def test_AC_002_03_required_messages_and_input_kept():
    assert "물건 이름을 입력해 주세요" in REGISTER
    assert "발견 장소를 입력해 주세요" in REGISTER
    assert "name.trim()" in REGISTER and "foundPlace.trim()" in REGISTER
    # 검증 실패 시 입력값을 지우는 setState가 없어야 한다
    assert "setName('')" not in REGISTER


def test_AC_002_03_save_failed_message_and_disabled_while_submitting():
    assert "저장하지 못했습니다. 다시 시도해 주세요" in API
    assert "SAVE_FAILED" in REGISTER
    assert "disabled={submitting}" in REGISTER


def test_AC_002_04_register_and_cancel_return_to_list():
    assert "onDone();" in REGISTER and "onClick={onDone}" in REGISTER
    assert "취소" in REGISTER and "등록" in REGISTER
    assert "setScreen('list')" in APP  # 목록이 다시 마운트되며 서버에서 재조회
