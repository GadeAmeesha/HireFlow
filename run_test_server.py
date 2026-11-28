import os
from pathlib import Path
from unittest.mock import MagicMock, patch

variant = os.environ.get(
    "HIREFLOW_TEST_VARIANT", "control"
)

if variant not in ("control", "short_form"):
    raise ValueError("Invalid test variant")

root = Path(__file__).resolve().parent

database = root / f"hireflow_test_{variant}.db"

os.environ["HIREFLOW_DATABASE"] = str(database)
os.environ["FLASK_SECRET_KEY"] = "local-test-only-secret"
os.environ["FLAGSMITH_ENVIRONMENT_KEY"] = "mock-test-key"
os.environ["COOKIE_SECURE"] = "false"

mock_flagsmith = MagicMock()
mock_flagsmith.get_experiment_flag.return_value.enabled = True
mock_flagsmith.get_experiment_flag.return_value.value = variant

with patch("flagsmith.Flagsmith", return_value=mock_flagsmith):
    from app import app, DATABASE, flagsmith

    assert flagsmith is mock_flagsmith
    assert Path(DATABASE).resolve() == database.resolve()

    app.config.update(
        SESSION_COOKIE_NAME=f"hireflow_test_{variant}_session"
    )

    print("=" * 50)
    print("HireFlow Isolated Test Server")
    print("Database:", DATABASE)
    print("Flagsmith: MOCK MODE")
    print("Variant:", variant)
    print("URL: http://127.0.0.1:5000")
    print("=" * 50)

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )
