import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest
from retailiq import create_app


@pytest.fixture()
def app():
    return create_app({"TESTING": True, "DATABASE_CONFIGURED": False, "SECRET_KEY": "test-only-key"})


@pytest.fixture()
def client(app):
    client = app.test_client()
    client.get("/")
    return client


def csrf_headers(client):
    with client.session_transaction() as session:
        return {"X-CSRF-Token": session["csrf_token"]}
