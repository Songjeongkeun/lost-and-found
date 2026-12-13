from pathlib import Path


def test_AC_002_03_register_screen_blocks_empty_name_or_found_place():
    register_path = (
        Path(__file__).resolve().parent.parent
        / "frontend"
        / "src"
        / "screens"
        / "LostItemRegisterScreen.jsx"
    )
    source = register_path.read_text(encoding="utf-8")

    assert "const NAME_REQUIRED = '물건 이름을 입력해 주세요';" in source
    assert "const PLACE_REQUIRED = '발견 장소를 입력해 주세요';" in source

    submit_block = source.split("async function handleSubmit(event) {")[1].split("return (")[0]

    empty_name_check = "if (!name.trim()) nextErrors.name = NAME_REQUIRED;"
    empty_place_check = "if (!foundPlace.trim()) nextErrors.found_place = PLACE_REQUIRED;"
    early_return = "if (Object.keys(nextErrors).length > 0) return;"

    assert empty_name_check in submit_block
    assert empty_place_check in submit_block
    assert "setErrors(nextErrors);" in submit_block
    assert early_return in submit_block

    return_idx = submit_block.index(early_return)
    assert submit_block.index(empty_name_check) < return_idx
    assert submit_block.index(empty_place_check) < return_idx
    assert return_idx < submit_block.index("await createItem(")
    assert submit_block.index("await createItem(") < submit_block.index("onDone();")

    jsx_block = source.split("return (")[1]
    assert "{errors.name && <p className=\"error\">{errors.name}</p>}" in jsx_block
    assert "{errors.found_place && <p className=\"error\">{errors.found_place}</p>}" in jsx_block
    assert jsx_block.index("value={name}") < jsx_block.index("errors.name")
    assert jsx_block.index("value={foundPlace}") < jsx_block.index("errors.found_place")

    assert "setName('')" not in source
    assert "setFoundPlace('')" not in source
