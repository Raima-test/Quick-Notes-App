import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.auth import router, FAKE_USERS_DB

app = FastAPI()
app.include_router(router)
client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_db():
    FAKE_USERS_DB.clear()


def test_signup_success():
    res = client.post(
        "/api/auth/signup",
        json={
            "email": "Student@Example.com",
            "confirm_email": "student@example.com",
            "password": "StrongPassword123",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert data["email"] == "student@example.com"
    assert "id" in data
    assert "cannot be recovered" in data["warning"].lower()


def test_signup_mismatched_email():
    res = client.post(
        "/api/auth/signup",
        json={
            "email": "a@example.com",
            "confirm_email": "b@example.com",
            "password": "StrongPassword123",
        },
    )
    assert res.status_code == 422


def test_signup_duplicate_email_case_insensitive():
    payload = {
        "email": "User@Test.com",
        "confirm_email": "user@test.com",
        "password": "StrongPassword123",
    }
    assert client.post("/api/auth/signup", json=payload).status_code == 201
    dup = client.post(
        "/api/auth/signup",
        json={
            "email": "USER@test.com",
            "confirm_email": "user@test.com",
            "password": "AnotherPassword123",
        },
    )
    assert dup.status_code == 409


def test_signup_password_too_short():
    res = client.post(
        "/api/auth/signup",
        json={
            "email": "short@example.com",
            "confirm_email": "short@example.com",
            "password": "123",
        },
    )
    assert res.status_code == 422
