import os
from pathlib import Path
from unittest.mock import MagicMock, patch

# Isolated testing configuration
os.environ["HIREFLOW_DATABASE"] = str(
    Path(__file__).resolve().parent / "hireflow_test.db"
)

os.environ["FLASK_SECRET_KEY"] = "local-test-only-secret"
os.environ["FLAGSMITH_ENVIRONMENT_KEY"] = "mock-test-key"
os.environ["COOKIE_SECURE"] = "false"

# Mock Flagsmith to prevent external experiment events
mock_flagsmith = MagicMock()

mock_flagsmith.get_experiment_flag.return_value.enabled = True
mock_flagsmith.get_experiment_flag.return_value.value = "control"

with patch("flagsmith.Flagsmith", return_value=mock_flagsmith):
    from app import app, DATABASE, flagsmith

    assert flagsmith is mock_flagsmith
    assert Path(DATABASE).name == "hireflow_test.db"

    app.config.update(
        SESSION_COOKIE_NAME="hireflow_test_session"
    )

    print("=" * 50)
    print("HireFlow Isolated Test Server")
    print("Database:", DATABASE)
    print("Flagsmith: MOCK MODE")
    print("Variant: control")
    print("URL: http://127.0.0.1:5000")
    print("=" * 50)

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )
