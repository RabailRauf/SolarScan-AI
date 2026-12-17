# S1-14: QA testing on registration, auth, RBAC, ownership
# Shared fixtures and helpers for all SolarScan QA test suites.
import io

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APIClient

PASSWORD = "TestPass123!"
REGISTER_URL = "/api/auth/register/"
LOGIN_URL = "/api/auth/login/"
LOGOUT_URL = "/api/auth/logout/"
ME_URL = "/api/auth/me/"
INSPECTIONS_URL = "/api/inspections/"


def make_image_bytes(colour=(200, 180, 60), size=(64, 64), fmt="JPEG"):
    buffer = io.BytesIO()
    Image.new("RGB", size, colour).save(buffer, format=fmt)
    return buffer.getvalue()


def register_payload(email, role="OWNER", name="Test User"):
    return {"name": name, "email": email, "password": PASSWORD, "role": role}


def register_user(client, email, role="OWNER", name="Test User"):
    response = client.post(REGISTER_URL, register_payload(email, role, name), format="json")
    assert response.status_code == 201, response.content
    return response.json()


def login_client(email, password=PASSWORD):
    client = APIClient()
    response = client.post(LOGIN_URL, {"email": email, "password": password}, format="json")
    assert response.status_code == 200, response.content
    return client


def make_account(email, role="OWNER", name="Test User"):
    register_user(APIClient(), email, role, name)
    return {"email": email, "password": PASSWORD, "client": login_client(email)}


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def owner(db):
    return make_account("owner@example.com", "OWNER", "Olivia Owner")


@pytest.fixture
def second_user(db):
    return make_account("second@example.com", "OWNER", "Sam Second")


@pytest.fixture
def technician(db):
    return make_account("tech@example.com", "TECHNICIAN", "Tariq Technician")


@pytest.fixture
def admin(db):
    account = make_account("admin@example.com", "OWNER", "Adam Admin")
    user = get_user_model().objects.get(email="admin@example.com")
    user.role = "ADMIN"
    user.is_staff = True
    user.is_superuser = True
    user.save()
    account["client"] = login_client("admin@example.com")
    return account


@pytest.fixture
def image_file_factory():
    def make(name="panel.jpg", colour=(200, 180, 60), fmt="JPEG", content_type="image/jpeg"):
        return SimpleUploadedFile(name, make_image_bytes(colour, fmt=fmt), content_type=content_type)

    return make


@pytest.fixture
def corrupt_file():
    return SimpleUploadedFile("fake.jpg", b"this is not really a jpeg file", content_type="image/jpeg")


def create_inspection(client, pathway="RGB"):
    response = client.post(INSPECTIONS_URL, {"pathway": pathway}, format="json")
    assert response.status_code == 201, response.content
    return response.json()


def give_consent(client, reference):
    response = client.post(
        INSPECTIONS_URL + reference + "/consent/", {"agreed": True}, format="json"
    )
    assert response.status_code == 200, response.content
    return response


def upload_image(client, reference, uploaded, modality):
    return client.post(
        INSPECTIONS_URL + reference + "/images/",
        {"file": uploaded, "modality": modality},
        format="multipart",
    )


def patch_detectors(monkeypatch, rgb=None, thermal=None, raises=None):
    """Replace the AI pipeline routing so tests run without model weights."""
    import ai_models.pipeline as pipeline

    def fake_route(image_record):
        if raises is not None:
            raise raises
        if isinstance(image_record, dict):
            modality = image_record.get("modality", "RGB")
        else:
            modality = getattr(image_record, "modality", "RGB")
        if modality == "THERMAL":
            return [dict(d) for d in (thermal or [])]
        return [dict(d) for d in (rgb or [])]

    monkeypatch.setattr(pipeline, "route_image", fake_route)
