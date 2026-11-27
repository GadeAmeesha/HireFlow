import importlib
import sys
from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def hireflow(tmp_path, monkeypatch):
    database = tmp_path / "test_hireflow.db"

    monkeypatch.setenv("HIREFLOW_DATABASE", str(database))
    monkeypatch.setenv("FLASK_SECRET_KEY", "hireflow-test-secret")
    monkeypatch.setenv("FLAGSMITH_ENVIRONMENT_KEY", "test-key")
    monkeypatch.setenv("COOKIE_SECURE", "false")

    mock_flagsmith = MagicMock()
    mock_flagsmith.get_experiment_flag.return_value.enabled = True
    mock_flagsmith.get_experiment_flag.return_value.value = "short_form"

    sys.modules.pop("app", None)

    with patch("flagsmith.Flagsmith", return_value=mock_flagsmith):
        module = importlib.import_module("app")

        module.app.config.update(
            TESTING=True,
            WTF_CSRF_ENABLED=True
        )

        assert module.DATABASE == str(database)

        yield module

    sys.modules.pop("app", None)


@pytest.fixture
def client(hireflow):
    return hireflow.app.test_client()


@pytest.fixture
def valid_data():
    return {
        "job_id": "DEV-001",
        "full_name": "Test Candidate",
        "email": "candidate@example.com",
        "phone": "9876543210",
        "qualification": "B.Tech",
        "experience": "Fresher",
        "skills": "Python, SQL, Testing"
    }
