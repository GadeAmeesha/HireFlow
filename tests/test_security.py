import re

import pytest
from flask_wtf.csrf import CSRFError


def get_csrf_token(client, path="/track"):
    response = client.get(path)
    assert response.status_code == 200

    match = re.search(
        r'name="csrf_token"\s+value="([^"]+)"',
        response.get_data(as_text=True)
    )

    assert match is not None
    return match.group(1)


@pytest.mark.parametrize("path", [
    "/submit",
    "/track"
])
def test_missing_csrf_token(client, path):
    response = client.post(path)

    assert response.status_code == 400
    assert b"Security verification failed" in response.data


def test_invalid_csrf_token(client):
    get_csrf_token(client)

    response = client.post(
        "/track",
        data={"csrf_token": "invalid-token"}
    )

    assert response.status_code == 400
    assert b"Security verification failed" in response.data


def test_method_not_allowed(client):
    response = client.get("/submit")

    assert response.status_code == 405


def test_security_headers(client):
    response = client.get("/")

    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == (
        "strict-origin-when-cross-origin"
    )
    assert "camera=()" in response.headers["Permissions-Policy"]


def test_session_cookie_security(client, hireflow):
    assert hireflow.app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert hireflow.app.config["SESSION_COOKIE_SAMESITE"] == "Lax"

    response = client.get("/track")
    cookies = response.headers.getlist("Set-Cookie")

    assert any(
        "HttpOnly" in cookie and "SameSite=Lax" in cookie
        for cookie in cookies
    )


def test_production_cookie_configuration(hireflow):
    hireflow.app.config["SESSION_COOKIE_SECURE"] = True

    with hireflow.app.test_client() as secure_client:
        response = secure_client.get(
            "/track",
            base_url="https://localhost"
        )

    cookies = response.headers.getlist("Set-Cookie")

    assert any("Secure" in cookie for cookie in cookies)


def test_sensitive_page_cache_control(client):
    response = client.get("/track")

    assert response.headers["Cache-Control"] == "no-store"


def test_csrf_token_available(client):
    token = get_csrf_token(client)

    assert len(token) > 0


def test_rate_limit(client):
    token = get_csrf_token(client)

    for _ in range(20):
        response = client.post(
            "/track",
            data={
                "csrf_token": token,
                "application_id": "HF-" + "A" * 32,
                "email": "test@example.com"
            }
        )

        assert response.status_code != 429

    response = client.post(
        "/track",
        data={
            "csrf_token": token,
            "application_id": "HF-" + "A" * 32,
            "email": "test@example.com"
        }
    )

    assert response.status_code == 429
    assert b"Too many requests" in response.data


def test_request_too_large(client):
    token = get_csrf_token(client)

    response = client.post(
        "/track",
        data={
            "csrf_token": token,
            "email": "a" * (1024 * 1024 + 100)
        }
    )

    assert response.status_code == 413


def test_internal_server_error(client, hireflow, monkeypatch):
    hireflow.app.config["PROPAGATE_EXCEPTIONS"] = False

    def raise_error():
        raise RuntimeError("Simulated server failure")

    monkeypatch.setitem(
        hireflow.app.view_functions,
        "home",
        raise_error
    )

    response = client.get("/")

    assert response.status_code == 500
    assert b"Simulated server failure" not in response.data
