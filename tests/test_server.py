from fastapi.testclient import TestClient

from app.main import create_app


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


def test_version_reads_env(client, monkeypatch):
    monkeypatch.setenv("GIT_SHA", "abc123")
    assert client.get("/version").json() == {"sha": "abc123"}


def test_root_serves_index_and_static_files(tmp_path):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<html><body>분실물 화면</body></html>", encoding="utf-8")
    (dist / "assets" / "app.js").write_text("console.log('hi')", encoding="utf-8")
    c = TestClient(create_app(dist_dir=dist))
    root = c.get("/")
    assert root.status_code == 200 and "분실물 화면" in root.text
    js = c.get("/assets/app.js")
    assert js.status_code == 200 and "console.log" in js.text


def test_root_not_404_without_build(client):
    r = client.get("/")
    assert r.status_code == 200
