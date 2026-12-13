from pathlib import Path

FRONT = Path(__file__).resolve().parent.parent / "frontend" / "src"
REGISTER = (FRONT / "screens" / "LostItemRegisterScreen.jsx").read_text(encoding="utf-8")
LIST = (FRONT / "screens" / "LostItemListScreen.jsx").read_text(encoding="utf-8")
API = (FRONT / "api.js").read_text(encoding="utf-8")
APP = (FRONT / "App.jsx").read_text(encoding="utf-8")


def test_AC_002_01_register_screen_submits_item_fields():
    # 등록 화면에 물건 이름, 분류, 발견 장소 입력칸과 등록 버튼이 있다.
    assert "물건 이름 (필수, 50자 이하)" in REGISTER and "value={name}" in REGISTER
    assert "분류 (필수: 전자기기, 지갑·카드, 옷·가방, 기타)" in REGISTER and "value={category}" in REGISTER
    assert "['전자기기', '지갑·카드', '옷·가방', '기타']" in REGISTER
    assert "발견 장소 (필수, 50자 이하)" in REGISTER and "value={foundPlace}" in REGISTER
    assert "onSubmit={handleSubmit}" in REGISTER and 'type="submit"' in REGISTER

    # 등록 시 입력한 이름, 분류, 발견 장소를 POST /api/items로 전송하고 목록 화면으로 이동한다.
    assert "await createItem(" in REGISTER
    assert "name: name.trim()," in REGISTER
    assert "category," in REGISTER
    assert "found_place: foundPlace.trim()," in REGISTER
    assert "onDone();" in REGISTER
    assert "export function createItem(values)" in API
    assert "postJson('/api/items', values)" in API
    assert "method: 'POST'" in API
    assert "onDone={() => setScreen('list')}" in APP

    # 목록 화면은 최근 등록 순으로 조회한 결과를 순서대로 표시하며 '보관 중' 상태를 보여 준다.
    assert "listItems({ q, category })" in LIST and "setData(result);" in LIST
    assert "const STORED = '보관 중';" in LIST
    assert "분실물 목록 (최근 등록 순)" in LIST
    assert "data.items.map((item) => (" in LIST
    assert "{item.status}" in LIST
