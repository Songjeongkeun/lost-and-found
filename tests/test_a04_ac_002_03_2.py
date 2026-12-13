from pathlib import Path

REGISTER_SCREEN = (
    Path(__file__).resolve().parent.parent
    / "frontend"
    / "src"
    / "screens"
    / "LostItemRegisterScreen.jsx"
)


def test_AC_002_03_register_screen_validates_empty_required_fields():
    source = REGISTER_SCREEN.read_text(encoding="utf-8")

    assert "물건 이름을 입력해 주세요" in source
    assert "발견 장소를 입력해 주세요" in source
    assert "if (!name.trim()) nextErrors.name = NAME_REQUIRED;" in source
    assert "if (!foundPlace.trim()) nextErrors.found_place = PLACE_REQUIRED;" in source
    assert "if (Object.keys(nextErrors).length > 0) return;" in source

    validation_pos = source.index("if (Object.keys(nextErrors).length > 0) return;")
    submit_pos = source.index("await createItem(")
    assert validation_pos < submit_pos

    assert "{errors.name && <p className=\"error\">{errors.name}</p>}" in source
    assert "{errors.found_place && <p className=\"error\">{errors.found_place}</p>}" in source
    assert "<form onSubmit={handleSubmit} noValidate>" in source
    assert "setName('')" not in source
    assert "setFoundPlace('')" not in source
