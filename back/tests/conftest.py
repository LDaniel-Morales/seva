import pytest
from fastapi.testclient import TestClient

from app.main import crear_app


@pytest.fixture
def client() -> TestClient:
    return TestClient(crear_app())
