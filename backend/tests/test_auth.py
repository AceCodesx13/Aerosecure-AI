import pytest
from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


@pytest.fixture(autouse=True)
def auth_secret(monkeypatch):
    monkeypatch.setenv(
        "AEROSECURE_AUTH_SECRET",
        "test-only-secret-that-is-at-least-32-characters",
    )


@pytest.mark.parametrize(
    ("username", "password", "role"),
    [
        ("student", "student-test", "student"),
        ("mentor", "mentor-test", "mentor"),
        ("administrator", "admin-test", "administrator"),
    ],
)
def test_valid_login_returns_assigned_role_and_bearer_token(
    username, password, role
):
    response = client.post(
        "/auth/login",
        json={"username": username, "password": password},
    )
    body = response.json()

    assert response.status_code == 200
    assert body["username"] == username
    assert body["role"] == role
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 3600
    assert body["access_token"]


@pytest.mark.parametrize(
    ("username", "password"),
    [("student", "wrong"), ("unknown", "student-test")],
)
def test_invalid_login_is_rejected(username, password):
    response = client.post(
        "/auth/login",
        json={"username": username, "password": password},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username or password"


def test_tampered_token_is_rejected():
    login_response = client.post(
        "/auth/login",
        json={"username": "student", "password": "student-test"},
    )
    token = login_response.json()["access_token"]
    replacement = "a" if token[-1] != "a" else "b"

    response = client.get(
        "/orders",
        headers={"Authorization": f"Bearer {token[:-1]}{replacement}"},
    )

    assert response.status_code == 401


def test_dashboard_origin_can_make_authenticated_requests():
    response = client.options(
        "/orders",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "http://localhost:5173"
    )
