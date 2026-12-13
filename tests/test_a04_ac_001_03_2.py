from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST_SCREEN_PATH = ROOT / "frontend" / "src" / "screens" / "LostItemListScreen.jsx"
API_JS_PATH = ROOT / "frontend" / "src" / "api.js"


def test_AC_001_03_list_screen_category_filter_and_all(client):
    list_source = LIST_SCREEN_PATH.read_text(encoding="utf-8")
    api_source = API_JS_PATH.read_text(encoding="utf-8")

    # 화면: 분류 선택(<select>)에 '전체'와 허용 분류가 있고 기본값은 '전체'이다.
    assert "const CATEGORIES = ['전체', '전자기기', '지갑·카드', '옷·가방', '기타'];" in list_source
    assert "const [category, setCategory] = useState('전체');" in list_source
    assert "분류" in list_source
    assert "<select value={category} onChange={(e) => setCategory(e.target.value)}>" in list_source
    assert "CATEGORIES.map((c) => (" in list_source
    assert "<option key={c} value={c}>" in list_source

    # 화면: 분류 상태가 바뀔 때마다 API를 다시 호출해 목록(data.items)을 갱신한다.
    assert "listItems({ q, category })" in list_source
    assert "setData(result);" in list_source
    assert "}, [q, category, reloadKey]);" in list_source
    assert "data.items.map((item) => (" in list_source

    # API 클라이언트: '전체'가 아닐 때만 category 쿼리를 붙이고, '전체'면 쿼리를 생략해 전체를 조회한다.
    assert "if (category && category !== '전체') params.set('category', category);" in api_source
    assert "return request(`/api/items${qs ? `?${qs}` : ''}`);" in api_source

    # 화면이 호출하는 API 동작 검증: 분류 선택 시 해당 분류만, '전체' 선택 시 모든 물건이 다시 나타난다.
    for name, category, place in (
        ("무선 이어폰", "전자기기", "3층 회의실"),
        ("사원증 지갑", "지갑·카드", "1층 로비"),
        ("검정 백팩", "옷·가방", "2층 휴게실"),
    ):
        res = client.post(
            "/api/items",
            json={"name": name, "category": category, "found_place": place},
        )
        assert res.status_code == 201

    electronics = client.get("/api/items", params={"category": "전자기기"})
    assert electronics.status_code == 200
    assert [item["name"] for item in electronics.json()["items"]] == ["무선 이어폰"]

    wallet = client.get("/api/items", params={"category": "지갑·카드"})
    assert wallet.status_code == 200
    assert [item["name"] for item in wallet.json()["items"]] == ["사원증 지갑"]

    all_after_omit = client.get("/api/items")
    assert all_after_omit.status_code == 200
    assert [item["name"] for item in all_after_omit.json()["items"]] == [
        "검정 백팩",
        "사원증 지갑",
        "무선 이어폰",
    ]

    all_explicit = client.get("/api/items", params={"category": "전체"})
    assert all_explicit.status_code == 200
    assert [item["name"] for item in all_explicit.json()["items"]] == [
        "검정 백팩",
        "사원증 지갑",
        "무선 이어폰",
    ]
