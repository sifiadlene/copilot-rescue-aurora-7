import pytest

from app import create_app


@pytest.fixture
def make_client(tmp_path):
    def factory(systems_dir=None):
        config = {"DATABASE": str(tmp_path / "test.sqlite3"), "TESTING": True}
        if systems_dir is not None:
            config["SYSTEMS_DIR"] = str(systems_dir)
        return create_app(config).test_client()

    return factory


@pytest.fixture
def client(make_client):
    return make_client()
