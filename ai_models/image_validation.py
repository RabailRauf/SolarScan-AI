# S2-11: Configure AI image readability check and RGB/thermal modality guard
# Upload policy for inspection images: extension, size and readability.
import os

try:
    from config import ALLOWED_EXTENSIONS, MAX_IMAGE_SIZE_MB
    from modality_guard import check_readable
except ImportError:
    from ai_models.config import ALLOWED_EXTENSIONS, MAX_IMAGE_SIZE_MB
    from ai_models.modality_guard import check_readable


def validate_upload_metadata(filename, size_bytes):
    """Check the file name and size before the file is even saved."""
    ext = os.path.splitext(filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return {"ok": False,
                "reason": "Only JPG and PNG images are allowed."}
    max_bytes = MAX_IMAGE_SIZE_MB * 1024 * 1024
    if size_bytes is None or size_bytes <= 0:
        return {"ok": False, "reason": "Uploaded file is empty."}
    if size_bytes > max_bytes:
        return {"ok": False,
                "reason": f"Image is larger than {MAX_IMAGE_SIZE_MB} MB."}
    return {"ok": True, "reason": "File name and size are acceptable."}


def validate_image_file(path):
    """Full check for a saved upload: policy + real readability by PIL."""
    if not path or not os.path.isfile(path):
        return {"ok": False, "reason": "Image file was not found."}
    meta = validate_upload_metadata(path, os.path.getsize(path))
    if not meta["ok"]:
        return meta
    if not check_readable(path):
        return {"ok": False,
                "reason": "Image file is corrupt or unreadable."}
    return {"ok": True, "reason": "Image passed all upload checks."}
