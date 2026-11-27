import pytest

from flask import template_rendered
from contextlib import contextmanager

from test_application import submit_form


@contextmanager
def captured_templates(app):
    recorded = []

    def record(sender, template, context, **extra):
        recorded.append(context)

    template_rendered.connect(record, app)

    try:
        yield recorded
    finally:
        template_rendered.disconnect(record, app)


def get_stats(client, hireflow):
    with captured_templates(hireflow.app) as recorded:
        response = client.get("/analytics")

        assert response.status_code == 200
        assert recorded

    return recorded[-1]


def create_visitor(hireflow, variant, number, converted):
    hireflow.flagsmith.get_experiment_flag.return_value.value = variant

    with hireflow.app.test_client() as visitor:
        if converted:
            response = submit_form(visitor, {
                "job_id": "DEV-001",
                "full_name": "Analytics Test User",
                "email": f"{variant}{number}@example.com",
                "phone": "9876543210",
                "qualification": "B.Tech",
                "experience": "Fresher",
                "skills": "Python, SQL"
            })

            assert response.status_code == 302
        else:
            response = visitor.get("/apply?job=DEV-001")
            assert response.status_code == 200


def seed_variant(hireflow, variant, visitors, conversions):
    for number in range(visitors):
        create_visitor(
            hireflow,
            variant,
            number,
            number < conversions
        )


def test_empty_analytics(client, hireflow):
    result = get_stats(client, hireflow)

    assert result["total_visitors"] == 0
    assert result["total_submissions"] == 0
    assert result["overall_rate"] is None
    assert result["uplift"] is None


def test_visitors_without_conversions(client, hireflow):
    seed_variant(hireflow, "control", 3, 0)

    result = get_stats(client, hireflow)

    assert result["stats"]["control"]["visitors"] == 3
    assert result["stats"]["control"]["rate"] == 0


@pytest.mark.parametrize("variant", [
    "control",
    "short_form"
])
def test_variant_conversion_rate(client, hireflow, variant):
    seed_variant(hireflow, variant, 4, 2)

    result = get_stats(client, hireflow)

    assert result["stats"][variant]["visitors"] == 4
    assert result["stats"][variant]["submissions"] == 2
    assert result["stats"][variant]["rate"] == 50.0


def test_positive_uplift(client, hireflow):
    seed_variant(hireflow, "control", 4, 2)
    seed_variant(hireflow, "short_form", 4, 3)

    result = get_stats(client, hireflow)

    assert result["uplift"] == 50.0


def test_negative_uplift(client, hireflow):
    seed_variant(hireflow, "control", 4, 2)
    seed_variant(hireflow, "short_form", 4, 1)

    result = get_stats(client, hireflow)

    assert result["uplift"] == -50.0


def test_zero_control_conversion(client, hireflow):
    seed_variant(hireflow, "control", 2, 0)
    seed_variant(hireflow, "short_form", 2, 1)

    result = get_stats(client, hireflow)

    assert result["uplift"] is None


def test_overall_conversion_rate(client, hireflow):
    seed_variant(hireflow, "control", 4, 2)
    seed_variant(hireflow, "short_form", 4, 3)

    result = get_stats(client, hireflow)

    assert result["total_visitors"] == 8
    assert result["total_submissions"] == 5
    assert result["overall_rate"] == 62.5


def test_unique_conversion_count(client, hireflow, valid_data):
    first = submit_form(client, valid_data)
    assert first.status_code == 302

    second_data = dict(valid_data)
    second_data["job_id"] = "QA-002"

    second = submit_form(client, second_data)
    assert second.status_code == 302

    result = get_stats(client, hireflow)

    assert result["stats"]["short_form"]["submissions"] == 1


def test_repeated_exposure(client, hireflow):
    for _ in range(5):
        response = client.get("/apply")
        assert response.status_code == 200

    result = get_stats(client, hireflow)

    assert result["stats"]["short_form"]["visitors"] == 1
