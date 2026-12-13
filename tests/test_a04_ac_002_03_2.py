from pathlib import Path

REGISTER_SCREEN = (
    Path(__file__).resolve().parent.parent
    / "frontend"
    / "src"
    / "screens"
    / "LostItemRegisterScreen.jsx"
)


def test_AC_002_03_register_screen_validates_required_fields():
    source = REGISTER_SCREEN.read_text(encoding="utf-8")

    assert "물건 이름을 입력해 주세요" in source
    assert "발견 장소를 입력해 주세요" in source
    assert "onSubmit={handleSubmit}" in source

    submit_block = source.split("async function handleSubmit")[1].split("return (")[0]
    assert "!name.trim()" in submit_block
    assert "!foundPlace.trim()" in submit_block
    assert "nextErrors.name" in submit_block
    assert "nextErrors.found_place" in submit_block

    early_return = "if (Object.keys(nextErrors).length > 0) return;"
    assert early_return in submit_block
    assert "createItem(" in submit_block
    assert submit_block.index(early_return) < submit_block.index("createItem(")

    assert "{errors.name &&" in source
    assert "{errors.found_place &&" in source
