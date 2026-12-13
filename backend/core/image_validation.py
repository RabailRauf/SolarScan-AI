# S2-10: Upload validation - file type, size (10 MB) and corrupt-image check (PB-025/026/027)
import os

from PIL import Image

ALLOWED_EXTENSIONS = ['.jpg', '.jpeg', '.png']
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


def validate_image_file(uploaded_file):
    # Returns an error message string, or None when the file is acceptable.
    name = uploaded_file.name or ''
    ext = os.path.splitext(name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return 'Only JPG and PNG images are allowed.'
    if uploaded_file.size > MAX_FILE_SIZE:
        return 'Image is too large. Maximum size is 10 MB.'
    try:
        uploaded_file.seek(0)
        image = Image.open(uploaded_file)
        image.verify()
    except Exception:
        return 'This image file looks corrupted and cannot be read.'
    finally:
        uploaded_file.seek(0)
    return None
