from fastapi.testclient import TestClient
from app.main import app

def test_birth_profiles_require_bearer_auth():
    response = TestClient(app).get("/api/v1/birth-profiles")
    assert response.status_code == 401
