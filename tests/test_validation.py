import pytest
from test_application import submit_form, get_applications


@pytest.mark.parametrize(
    "field,value",
    [
        ("full_name", ""),
        ("full_name", "   "),
        ("email", ""),
        ("email", "invalid-email"),
        ("email", "candidate@"),
        ("email", "@example.com"),
        ("email", "candidate example.com"),
        ("skills", ""),
        ("skills", "   "),
    ],
    ids=[
        "empty-name",
        "whitespace-name",
        "empty-email",
        "invalid-email",
        "missing-domain",
        "missing-username",
        "missing-at-symbol",
        "empty-skills",
        "whitespace-skills",
    ]
)
def test_invalid_short_form(
    client, hireflow, valid_data, field, value
):
    valid_data[field] = value

    response = submit_form(client, valid_data)

    assert response.status_code in (400, 422)
    assert len(get_applications(hireflow)) == 0


@pytest.mark.parametrize(
    "field",
    ["phone", "qualification", "experience"]
)
def test_missing_control_field(
    client, hireflow, valid_data, field
):
    hireflow.flagsmith.get_experiment_flag.return_value.value = "control"

    valid_data[field] = ""

    response = submit_form(client, valid_data)

    assert response.status_code in (400, 422)
    assert len(get_applications(hireflow)) == 0
