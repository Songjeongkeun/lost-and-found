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
    assert "{errors.name && <p className=\"error\">{errors.name}</p>}" in source
    assert "{errors.found_place && <p className=\"error\">{errors.found_place}</p>}" in source

    submit_block = source.split("async function handleSubmit")[1]
    name_check_idx = submit_block.index("if (!name.trim()) nextErrors.name = NAME_REQUIRED;")
    place_check_idx = submit_block.index("if (!foundPlace.trim()) nextErrors.found_place = PLACE_REQUIRED;")
    early_return_idx = submit_block.index("if (Object.keys(nextErrors).length > 0) return;")
    create_call_idx = submit_block.index("await createItem(")
    done_call_idx = submit_block.index("onDone();")

    assert name_check_idx < early_return_idx
    assert place_check_idx < early_return_idx
    assert early_return_idx < create_call_idx < done_call_idx

    assert "e.status === 422 && (e.field === 'name' || e.field === 'found_place')" in submit_block
    assert "setName('')" not in source
    assert "setFoundPlace('')" not in source
