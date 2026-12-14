"""화면 정적 제공과 API 공존 검증 (AC-002-01, AC-002-04 통합)."""
import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def dist(tmp_path):
    d = tmp_path / "dist"
    (d / "assets").mkdir(parents=True)
    (d / "index.html").write_text(
        "<!doctype html><html><body><div id='root'>사내 분실물 센터 화면</div></body></html>",
        encoding="utf-8",
    )
    (d / "assets" / "app.js").write_text("console.log('lost-and-found')", encoding="utf-8")
    (d / "assets" / "app.css").write_text("body{margin:0}", encoding="utf-8")
    return d


@pytest.fixture
def web(db_path, dist):
    return TestClient(create_app(dist_dir=dist))


def test_root_serves_index_html(web):
    r = web.get("/")
    assert r.status_code == 200
    assert "사내 분실물 센터 화면" in r.text
    assert "text/html" in r.headers["content-type"]


def test_static_assets_are_served_by_same_server(web):
    js = web.get("/assets/app.js")
    assert js.status_code == 200 and "lost-and-found" in js.text
    css = web.get("/assets/app.css")
    assert css.status_code == 200 and "margin" in css.text


def test_api_and_health_are_not_shadowed_by_static_files(web):
    assert web.get("/health").json() == {"status": "ok"}
    r = web.get("/api/items")
    assert r.status_code == 200
    assert r.json() == {"stored_count": 0, "items": []}
    assert web.get("/api/없는-경로").status_code == 404


def test_root_is_not_404_without_build(db_path, tmp_path):
    c = TestClient(create_app(dist_dir=tmp_path / "missing"))
    assert c.get("/").status_code == 200


def test_AC_002_01_AC_002_04_registered_item_remains_after_reload(db_path, dist):
    first = TestClient(create_app(dist_dir=dist))
    r = first.post(
        "/api/items",
        json={"name": "무선 이어폰", "category": "전자기기", "found_place": "3층 회의실 A"},
    )
    assert r.status_code == 201

    reloaded = TestClient(create_app(dist_dir=dist))  # 새로고침: 새 서버 인스턴스, 같은 DB
    assert reloaded.get("/").status_code == 200
    items = reloaded.get("/api/items").json()["items"]
    assert [i["name"] for i in items] == ["무선 이어폰"]
    assert items[0]["status"] == "보관 중"
