import pytest
from fastapi.testclient import TestClient

from app import db
from app.main import create_app


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = str(tmp_path / "test.db")
    monkeypatch.setenv("LOST_ITEMS_DB", path)
    return path


@pytest.fixture
def conn(db_path):
    connection = db.get_conn(db_path)
    yield connection
    connection.close()


@pytest.fixture
def client(db_path, tmp_path):
    return TestClient(create_app(dist_dir=tmp_path / "no-dist"))


@pytest.fixture
def make_client(db_path, tmp_path):
    """같은 DB를 쓰는 새 서버(새로고침/재시작 시뮬레이션)."""

    def _make():
        return TestClient(create_app(dist_dir=tmp_path / "no-dist"))

    return _make
