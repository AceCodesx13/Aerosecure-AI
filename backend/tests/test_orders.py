import csv

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.services import access_service


client = TestClient(app)


@pytest.fixture(autouse=True)
def temp_log(tmp_path, monkeypatch):
    # dont write to the real log
    log_path = tmp_path / "access_log.csv"
    monkeypatch.setattr(access_service, "LOG_PATH", log_path)
    monkeypatch.setenv(
        "AEROSECURE_AUTH_SECRET",
        "test-only-secret-that-is-at-least-32-characters",
    )
    return log_path


def get_token(role):
    password = "admin-test" if role == "administrator" else f"{role}-test"
    response = client.post(
        "/auth/login",
        json={"username": role, "password": password},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def get_orders(role, limit=None, extra_headers=None):
    params = {"limit": limit} if limit else {}
    headers = {"Authorization": f"Bearer {get_token(role)}"}
    headers.update(extra_headers or {})
    return client.get("/orders", headers=headers, params=params)


def test_student_only_gets_unrestricted():
    response = get_orders("student", limit=500)
    data = response.json()

    assert response.status_code == 200
    assert data["visible_count"] == 6637
    labels = {order["data_access_classification"] for order in data["orders"]}
    assert labels == {"Unrestricted"}


def test_mentor_does_not_get_highly_restricted():
    data = get_orders("mentor", limit=500).json()

    assert data["visible_count"] == 13377
    labels = {order["data_access_classification"] for order in data["orders"]}
    assert "Highly Restricted" not in labels


def test_administrator_gets_everything():
    data = get_orders("administrator").json()
    assert data["visible_count"] == 20000


def test_limit_controls_how_many_are_returned():
    data = get_orders("administrator", limit=10).json()
    assert data["returned"] == 10
    assert len(data["orders"]) == 10


def test_missing_login_is_rejected():
    response = client.get("/orders")
    assert response.status_code == 401


def test_role_headers_cannot_escalate_permissions():
    response = get_orders(
        "student",
        extra_headers={"X-User": "administrator", "X-Role": "administrator"},
    )

    assert response.status_code == 200
    assert response.json()["role"] == "student"
    assert response.json()["visible_count"] == 6637


def test_every_request_is_logged(temp_log):
    get_orders("student")
    get_orders("administrator")

    with temp_log.open(encoding="utf-8", newline="") as f:
        lines = list(csv.DictReader(f))

    assert [line["user"] for line in lines] == ["student", "administrator"]
    assert [line["allowed"] for line in lines] == ["6637", "20000"]
