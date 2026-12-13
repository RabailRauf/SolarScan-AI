# S2-11: Configure AI image readability check and RGB/thermal modality guard
# An image must be readable and match its declared modality before inference.
import os

from PIL import Image

try:
    from config import MODALITY_RGB, MODALITY_THERMAL
except ImportError:
    from ai_models.config import MODALITY_RGB, MODALITY_THERMAL


def check_readable(path):
    """Return True only if PIL can fully open and decode the image."""
    if not path or not os.path.isfile(path):
        return False
    try:
        with Image.open(path) as img:
            img.verify()
        # verify() closes the image, so open it again and load the pixels
        with Image.open(path) as img:
            img.load()
        return True
    except Exception:
        return False


def _image_mode(path):
    try:
        with Image.open(path) as img:
            return img.mode
    except Exception:
        return None


def validate_modality(path, declared):
    """Check a file against the modality the user declared for it.

    Returns a dict: {"ok": bool, "reason": str, "declared": str}.
    RGB and thermal images are never interchangeable in SolarScan.
    """
    declared = (declared or "").strip().upper()
    if declared not in (MODALITY_RGB, MODALITY_THERMAL):
        return {"ok": False, "declared": declared,
                "reason": "Modality must be RGB or THERMAL."}
    if not check_readable(path):
        return {"ok": False, "declared": declared,
                "reason": "Image file is corrupt or unreadable."}

    mode = _image_mode(path)
    # A plain single-channel (grayscale) file cannot be a normal RGB photo.
    if declared == MODALITY_RGB and mode in ("L", "I", "I;16", "La"):
        return {"ok": False, "declared": declared,
                "reason": "Image looks like a grayscale/thermal image, "
                          "not an RGB photo. Please keep modalities separate."}
    # Thermal cameras export both grayscale and colour-mapped images, so any
    # readable image is accepted on the thermal pathway; the thermal model
    # itself decides whether a hotspot is present.
    return {"ok": True, "declared": declared,
            "reason": "Image is readable and matches the declared modality."}
