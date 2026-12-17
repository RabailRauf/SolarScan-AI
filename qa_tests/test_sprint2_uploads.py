# S2-14: Test dual-modality uploads, consent gate, file rules, corrupt files
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from conftest import (
    INSPECTIONS_URL,
    create_inspection,
    give_consent,
    make_image_bytes,
    patch_detectors,
    upload_image,
)

pytestmark = pytest.mark.django_db


def detail(client, reference):
    response = client.get(INSPECTIONS_URL + reference + "/")
    assert response.status_code == 200
    return response.json()


def test_inspection_reference_is_unique_and_linked_to_owner(owner):
    first = create_inspection(owner["client"], "RGB")
    second = create_inspection(owner["client"], "RGB")
    assert first["reference"] != second["reference"]
    assert first["reference"].startswith("SS-")
    listing = owner["client"].get(INSPECTIONS_URL).json()
    refs = [item["reference"] for item in listing]
    assert first["reference"] in refs and second["reference"] in refs

@pytest.mark.xfail(reason="Sprint 3: /analyze/ endpoint abhi nahi bana", strict=False)
def test_analyze_without_consent_is_forbidden(owner, image_file_factory):
    inspection = create_inspection(owner["client"], "RGB")
    upload = upload_image(owner["client"], inspection["reference"], image_file_factory(), "RGB")
    assert upload.status_code in (200, 201)
    response = owner["client"].post(INSPECTIONS_URL + inspection["reference"] + "/analyze/")
    assert response.status_code == 403

@pytest.mark.xfail(reason="Sprint 3: /analyze/ endpoint abhi nahi bana", strict=False)
def test_analyze_allowed_after_consent(owner, image_file_factory, monkeypatch):
    patch_detectors(monkeypatch, rgb=[])
    inspection = create_inspection(owner["client"], "RGB")
    give_consent(owner["client"], inspection["reference"])
    upload_image(owner["client"], inspection["reference"], image_file_factory(), "RGB")
    response = owner["client"].post(INSPECTIONS_URL + inspection["reference"] + "/analyze/")
    assert response.status_code == 200
    assert detail(owner["client"], inspection["reference"])["status"] == "COMPLETED"


def test_rgb_upload_accepted_and_labelled_rgb(owner, image_file_factory):
    inspection = create_inspection(owner["client"], "RGB")
    response = upload_image(owner["client"], inspection["reference"], image_file_factory(), "RGB")
    assert response.status_code in (200, 201)
    record = response.json()
    assert record["modality"] == "RGB"
    images = detail(owner["client"], inspection["reference"])["images"]
    assert len(images) == 1
    assert images[0]["modality"] == "RGB"


def test_thermal_upload_labelled_thermal(owner, image_file_factory):
    inspection = create_inspection(owner["client"], "THERMAL")
    response = upload_image(
        owner["client"], inspection["reference"], image_file_factory("thermal.jpg"), "THERMAL"
    )
    assert response.status_code in (200, 201)
    assert response.json()["modality"] == "THERMAL"


@pytest.mark.parametrize("name", ["panel.gif", "panel.bmp", "panel.txt", "panel.webp"])
def test_unsupported_extension_rejected(owner, name):
    inspection = create_inspection(owner["client"], "RGB")
    bad = SimpleUploadedFile(name, make_image_bytes(), content_type="image/jpeg")
    response = upload_image(owner["client"], inspection["reference"], bad, "RGB")
    assert response.status_code == 400
    assert detail(owner["client"], inspection["reference"])["images"] == []


def test_file_over_10mb_rejected(owner):
    inspection = create_inspection(owner["client"], "RGB")
    big = SimpleUploadedFile(
        "big.jpg", b"x" * (10 * 1024 * 1024 + 1), content_type="image/jpeg"
    )
    response = upload_image(owner["client"], inspection["reference"], big, "RGB")
    assert response.status_code == 400
    assert detail(owner["client"], inspection["reference"])["images"] == []


def test_corrupt_file_rejected_and_never_analysed(owner, corrupt_file, monkeypatch):
    called = []

    def spy_route(image_record):
        called.append(image_record)
        return []

    import ai_models.pipeline as pipeline

    monkeypatch.setattr(pipeline, "route_image", spy_route)
    inspection = create_inspection(owner["client"], "RGB")
    give_consent(owner["client"], inspection["reference"])
    response = upload_image(owner["client"], inspection["reference"], corrupt_file, "RGB")
    assert response.status_code == 400
    assert detail(owner["client"], inspection["reference"])["images"] == []
    owner["client"].post(INSPECTIONS_URL + inspection["reference"] + "/analyze/")
    assert called == [], "corrupt file must never reach the analysis pipeline"


def test_failed_upload_does_not_create_completed_inspection(owner, corrupt_file):
    inspection = create_inspection(owner["client"], "RGB")
    upload_image(owner["client"], inspection["reference"], corrupt_file, "RGB")
    data = detail(owner["client"], inspection["reference"])
    assert data["status"] == "RECEIVED"
    assert data["status"] != "COMPLETED"
