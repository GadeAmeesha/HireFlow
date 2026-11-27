import re
import pytest
from test_application import submit_form, get_applications


@pytest.fixture
def saved_application(client, hireflow, valid_data):
    hireflow.flagsmith.get_experiment_flag.return_value.value = "short_form"

    response = submit_form(client, valid_data)
    assert response.status_code in (200, 302, 303)

    rows = get_applications(hireflow)
    assert len(rows) == 1

    return rows[0]


def track(client, reference, email):
    page = client.get("/track")
    assert page.status_code == 200

    html = page.get_data(as_text=True)

    match = re.search(
        r'name="csrf_token"\s+value="([^"]+)"',
        html
    )

    assert match is not None, "CSRF token not found"

    csrf_token = match.group(1)

    return client.post(
        "/track",
        data={
            "application_id": reference,
            "email": email,
            "csrf_token": csrf_token
        }
    )


def test_valid_tracking(client, saved_application, valid_data):
    response = track(
        client,
        saved_application["application_id"],
        valid_data["email"]
    )

    assert response.status_code == 200
    assert b"APPLICATION DETAILS" in response.data


@pytest.mark.parametrize("reference", [
    "",
    "12345",
    "HF-INVALID",
    "HF-" + "G" * 32
])
def test_invalid_reference(client, reference):
    response = track(client, reference, "test@example.com")

    assert b"Please enter a valid application reference ID" in response.data


@pytest.mark.parametrize("email", [
    "",
    " ",
    "a" * 255
])
def test_invalid_tracking_email(client, email):
    response = track(client, "HF-" + "A" * 32, email)

    assert b"Please enter your registered email address" in response.data


def test_nonexistent_application(client):
    response = track(
        client,
        "HF-" + "F" * 32,
        "unknown@example.com"
    )

    assert b"No matching application found" in response.data


def test_wrong_email(client, saved_application):
    response = track(
        client,
        saved_application["application_id"],
        "wrong@example.com"
    )

    assert b"No matching application found" in response.data
    assert b"APPLICATION DETAILS" not in response.data


def test_lowercase_reference(client, saved_application, valid_data):
    response = track(
        client,
        saved_application["application_id"].lower(),
        valid_data["email"]
    )

    assert b"APPLICATION DETAILS" in response.data


def test_uppercase_email(client, saved_application, valid_data):
    response = track(
        client,
        saved_application["application_id"],
        valid_data["email"].upper()
    )

    assert b"APPLICATION DETAILS" in response.data


def test_tracking_whitespace(client, saved_application, valid_data):
    response = track(
        client,
        "  " + saved_application["application_id"] + "  ",
        "  " + valid_data["email"] + "  "
    )

    assert b"APPLICATION DETAILS" in response.data


def test_tracking_sql_injection(client, saved_application):
    response = track(
        client,
        saved_application["application_id"],
        "' OR 1=1 --"
    )

    assert b"No matching application found" in response.data
    assert b"APPLICATION DETAILS" not in response.data


def test_tracking_status(client, saved_application, valid_data):
    response = track(
        client,
        saved_application["application_id"],
        valid_data["email"]
    )

    assert b"Current Status" in response.data
    assert saved_application["status"].encode() in response.data
