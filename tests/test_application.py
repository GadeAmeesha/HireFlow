import re
import sqlite3
from contextlib import closing


def prepare_form(client, job="DEV-001"):
    response = client.get(f"/apply?job={job}")
    assert response.status_code == 200

    match = re.search(
        r'name="csrf_token"\s+value="([^"]+)"',
        response.get_data(as_text=True)
    )

    assert match is not None
    return match.group(1)


def submit_form(client, data):
    payload = dict(data)
    payload["csrf_token"] = prepare_form(
        client, payload["job_id"]
    )
    return client.post("/submit", data=payload)


def get_applications(hireflow):
    with closing(sqlite3.connect(hireflow.DATABASE)) as conn:
        conn.row_factory = sqlite3.Row
        return conn.execute(
            "SELECT * FROM applications"
        ).fetchall()


def test_short_form_submission(client, valid_data):
    data = {
        key: valid_data[key]
        for key in ("job_id", "full_name", "email", "skills")
    }

    response = submit_form(client, data)
    assert response.status_code == 302
    assert response.location.endswith("/success")


def test_control_form_submission(
    client, hireflow, valid_data
):
    hireflow.flagsmith.get_experiment_flag.return_value.value = "control"

    response = submit_form(client, valid_data)
    assert response.status_code == 302

    rows = get_applications(hireflow)
    assert len(rows) == 1
    assert rows[0]["variant"] == "control"
    assert rows[0]["phone"] == valid_data["phone"]


def test_application_saved(
    client, hireflow, valid_data
):
    submit_form(client, valid_data)

    rows = get_applications(hireflow)
    assert len(rows) == 1
    assert rows[0]["email"] == valid_data["email"]


def test_application_reference_generated(
    client, hireflow, valid_data
):
    submit_form(client, valid_data)

    reference = get_applications(hireflow)[0]["application_id"]

    assert re.fullmatch(r"HF-[A-F0-9]{32}", reference)


def test_default_application_status(
    client, hireflow, valid_data
):
    submit_form(client, valid_data)

    assert get_applications(hireflow)[0]["status"] == "Submitted"


def test_duplicate_application(
    client, hireflow, valid_data
):
    first = submit_form(client, valid_data)
    second = submit_form(client, valid_data)

    assert first.status_code == 302
    assert second.status_code == 409
    assert len(get_applications(hireflow)) == 1


def test_same_email_different_jobs(
    client, hireflow, valid_data
):
    first = submit_form(client, valid_data)

    data = dict(valid_data)
    data["job_id"] = "QA-002"

    second = submit_form(client, data)

    assert first.status_code == 302
    assert second.status_code == 302
    assert len(get_applications(hireflow)) == 2


def test_email_normalization(
    client, hireflow, valid_data
):
    valid_data["email"] = "  Candidate@EXAMPLE.COM  "

    response = submit_form(client, valid_data)

    assert response.status_code == 302
    assert get_applications(hireflow)[0]["email"] == "candidate@example.com"


def test_success_page(client, valid_data):
    response = submit_form(client, valid_data)
    success = client.get(response.location)

    assert success.status_code == 200


def test_success_without_application(client):
    response = client.get("/success")

    assert response.status_code == 302
    assert response.location == "/"
