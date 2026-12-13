# S1-14: QA testing on registration, auth, RBAC, ownership
import pytest
from django.contrib.auth import get_user_model

from conftest import (
    INSPECTIONS_URL,
    LOGIN_URL,
    LOGOUT_URL,
    ME_URL,
    PASSWORD,
    REGISTER_URL,
    create_inspection,
    register_payload,
)

pytestmark = pytest.mark.django_db

ADMIN_URLS = ["/api/admin/verifications/", "/api/admin/users/", "/api/admin/inspections/"]


def test_valid_registration_creates_one_account(api_client):
    before = get_user_model().objects.count()
    response = api_client.post(
        REGISTER_URL, register_payload("new@example.com", name="New User"), format="json"
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new@example.com"
    assert data["name"] == "New User"
    assert data["role"] == "OWNER"
    assert get_user_model().objects.count() == before + 1


def test_registration_missing_fields_returns_per_field_errors(api_client):
    before = get_user_model().objects.count()
    response = api_client.post(REGISTER_URL, {}, format="json")
    assert response.status_code == 400
    errors = response.json()
    for field in ("name", "email", "password"):
        assert field in errors, "expected a per-field error for " + field
    assert get_user_model().objects.count() == before


def test_registration_invalid_email_returns_field_error(api_client):
    payload = register_payload("not-an-email")
    response = api_client.post(REGISTER_URL, payload, format="json")
    assert response.status_code == 400
    assert "email" in response.json()
    assert not get_user_model().objects.filter(email="not-an-email").exists()


def test_duplicate_email_rejected_with_clear_message(api_client):
    api_client.post(REGISTER_URL, register_payload("dup@example.com"), format="json")
    response = api_client.post(REGISTER_URL, register_payload("dup@example.com"), format="json")
    assert response.status_code == 400
    message = str(response.json()).lower()
    assert "already" in message or "exists" in message or "registered" in message
    assert get_user_model().objects.filter(email="dup@example.com").count() == 1


def test_login_success_creates_session(api_client):
    api_client.post(REGISTER_URL, register_payload("login@example.com"), format="json")
    response = api_client.post(
        LOGIN_URL, {"email": "login@example.com", "password": PASSWORD}, format="json"
    )
    assert response.status_code == 200
    assert response.json()["email"] == "login@example.com"
    me = api_client.get(ME_URL)
    assert me.status_code == 200
    assert me.json()["email"] == "login@example.com"


def test_login_wrong_password_gives_generic_error(api_client):
    api_client.post(REGISTER_URL, register_payload("wp@example.com"), format="json")
    response = api_client.post(
        LOGIN_URL, {"email": "wp@example.com", "password": "WrongPass999"}, format="json"
    )
    assert response.status_code == 400
    body = str(response.json())
    assert "Invalid email or password." in body
    # the message must not reveal which field was wrong
    assert "no account" not in body.lower()
    assert "incorrect password" not in body.lower()


def test_login_unknown_email_gives_same_generic_error(api_client):
    response = api_client.post(
        LOGIN_URL, {"email": "ghost@example.com", "password": PASSWORD}, format="json"
    )
    assert response.status_code == 400
    assert "Invalid email or password." in str(response.json())


def test_logout_blocks_protected_pages(owner):
    client = owner["client"]
    assert client.get(ME_URL).status_code == 200
    response = client.post(LOGOUT_URL)
    assert response.status_code == 200
    assert client.get(ME_URL).status_code in (401, 403)
    assert client.get(INSPECTIONS_URL).status_code in (401, 403)

@pytest.mark.xfail(reason="Admin endpoints will be added in Sprint 7")
@pytest.mark.parametrize("url", ADMIN_URLS)
def test_non_admin_cannot_access_admin_endpoints(owner, url):
    assert owner["client"].get(url).status_code == 403

@pytest.mark.xfail(reason="Admin endpoints will be added in Sprint 7")
def test_anonymous_cannot_access_admin_endpoints(api_client):
    for url in ADMIN_URLS:
        assert api_client.get(url).status_code in (401, 403)


def test_user_cannot_view_another_users_inspection(owner, second_user):
    inspection = create_inspection(owner["client"], "RGB")
    response = second_user["client"].get(INSPECTIONS_URL + inspection["reference"] + "/")
    assert response.status_code in (403, 404)


def test_me_requires_authentication(api_client):
    assert api_client.get(ME_URL).status_code in (401, 403)