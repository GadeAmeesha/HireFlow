from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from test_security import get_csrf_token


@pytest.mark.parametrize("enabled,value", [
    (False, "short_form"),
    (True, "unknown_variant"),
    (True, None),
    (True, "")
])
def test_flagsmith_fallback(hireflow, monkeypatch, enabled, value):
    monkeypatch.setattr(
        hireflow.flagsmith,
        "get_experiment_flag",
        Mock(return_value=SimpleNamespace(
            enabled=enabled,
            value=value
        ))
    )

    with hireflow.app.test_request_context("/apply"):
        assert hireflow.get_variant() == "control"


def test_flagsmith_evaluation_failure(client, hireflow, monkeypatch):
    monkeypatch.setattr(
        hireflow.flagsmith,
        "get_experiment_flag",
        Mock(side_effect=RuntimeError("Flagsmith unavailable"))
    )

    response = client.get("/apply")

    assert response.status_code == 503
    assert b"Temporarily unavailable" in response.data


def prepare_submission(client, variant="short_form"):
    token = get_csrf_token(client)

    with client.session_transaction() as session:
        session["variant"] = variant

    return {
        "csrf_token": token,
        "job_id": "GENERAL",
        "full_name": "Test Candidate",
        "email": "advanced@example.com",
        "skills": "Python, SQL",
        "phone": "9876543210",
        "qualification": "B.Tech",
        "experience": "Fresher"
    }


def test_submit_without_variant(client):
    token = get_csrf_token(client)

    with client.session_transaction() as session:
        session.pop("variant", None)

    response = client.post(
        "/submit",
        data={"csrf_token": token}
    )

    assert response.status_code == 302
    assert "/apply" in response.headers["Location"]


def test_invalid_job_selection(client):
    data = prepare_submission(client)
    data["job_id"] = "INVALID_JOB"

    response = client.post("/submit", data=data)

    assert response.status_code == 400
    assert b"Invalid job selection" in response.data


@pytest.mark.parametrize("field,value", [
    ("full_name", "A" * 101),
    ("skills", "S" * 1001)
])
def test_input_length_exceeded(client, field, value):
    data = prepare_submission(client)
    data[field] = value

    response = client.post("/submit", data=data)

    assert response.status_code == 400
    assert b"Input too long" in response.data


@pytest.mark.parametrize("field,value", [
    ("full_name", "A" * 100),
    ("skills", "S" * 1000)
])
def test_valid_maximum_length(client, field, value):
    data = prepare_submission(client)
    data[field] = value

    response = client.post("/submit", data=data)

    assert response.status_code == 302
    assert "/success" in response.headers["Location"]


@pytest.mark.parametrize("phone", [
    "123456789",
    "12345678901",
    "abcdefghij",
    "12345abcde",
    "+919876543210"
])
def test_invalid_phone_number(client, phone):
    data = prepare_submission(client, "control")
    data["phone"] = phone

    response = client.post("/submit", data=data)

    assert response.status_code == 400
    assert b"Invalid phone number" in response.data


def test_invalid_qualification(client):
    data = prepare_submission(client, "control")
    data["qualification"] = "INVALID"

    response = client.post("/submit", data=data)

    assert response.status_code == 400
    assert b"Invalid qualification" in response.data


def test_invalid_experience(client):
    data = prepare_submission(client, "control")
    data["experience"] = "INVALID"

    response = client.post("/submit", data=data)

    assert response.status_code == 400
    assert b"Invalid experience" in response.data


def test_conversion_tracking_failure(client, hireflow, monkeypatch):
    data = prepare_submission(client)

    monkeypatch.setattr(
        hireflow.flagsmith,
        "track_event",
        Mock(side_effect=RuntimeError("Tracking unavailable"))
    )

    response = client.post("/submit", data=data)

    assert response.status_code == 302
    assert "/success" in response.headers["Location"]

    success = client.get("/success")
    assert success.status_code == 200


def test_conversion_flush_failure(client, hireflow, monkeypatch):
    data = prepare_submission(client)

    monkeypatch.setattr(
        hireflow.flagsmith,
        "flush_events",
        Mock(side_effect=RuntimeError("Flush unavailable"))
    )

    response = client.post("/submit", data=data)

    assert response.status_code == 302
    assert "/success" in response.headers["Location"]
