def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200


def test_application_page(client):
    response = client.get("/apply")
    assert response.status_code == 200


def test_valid_job(client):
    response = client.get("/apply?job=DEV-001")
    assert response.status_code == 200
    assert b"Software Developer" in response.data


def test_invalid_job(client):
    response = client.get("/apply?job=INVALID")
    assert response.status_code == 404


def test_tracking_page(client):
    response = client.get("/track")
    assert response.status_code == 200


def test_analytics_page(client):
    response = client.get("/analytics")
    assert response.status_code == 200


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["application"] == "HireFlow"
    assert response.json["status"] == "running"


def test_unknown_route(client):
    response = client.get("/unknown-page")
    assert response.status_code == 404
