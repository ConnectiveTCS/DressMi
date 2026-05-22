"""Image validation for body images using Pillow and OpenCV (BR9)."""
import io
import cv2
import numpy as np
from PIL import Image


def validate_body_image(image_file) -> tuple[bool, str]:
    """
    Validate a body image file.
    Returns (is_valid: bool, message: str).
    Checks: size, blurriness, brightness.
    """
    image_file.seek(0)
    raw = image_file.read()
    image_file.seek(0)

    # Load with Pillow first to verify it's a valid image
    try:
        pil_image = Image.open(io.BytesIO(raw))
        pil_image.verify()
    except Exception:
        return False, "File is not a valid image."

    # Re-open for processing (verify() closes the file)
    pil_image = Image.open(io.BytesIO(raw)).convert('RGB')
    width, height = pil_image.size

    if width < 300 or height < 400:
        return False, "Image is too small. Please use a full-body photo."

    # Convert to OpenCV for blur and brightness detection
    cv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)

    # Blur detection via Laplacian variance
    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    if laplacian_var < 50:
        return False, "Image appears blurry. Please upload a clear, well-lit photo."

    # Brightness check (mean pixel value 0-255)
    brightness = gray.mean()
    if brightness < 30:
        return False, "Image is too dark. Please upload a well-lit photo."
    if brightness > 240:
        return False, "Image is overexposed. Please upload a well-lit photo."

    return True, ""
