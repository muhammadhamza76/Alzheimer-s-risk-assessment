import io
import numpy as np
from PIL import Image

ALLOWED = (".png", ".jpg", ".jpeg")

def allowed_image(filename: str) -> bool:
    name = filename.lower()
    return any(name.endswith(ext) for ext in ALLOWED)

def load_image_to_np(content_bytes: bytes, target_size: int = 224) -> np.ndarray:
    """Load bytes -> RGB ndarray [H,W,3] float32 [0..1]."""
    img = Image.open(io.BytesIO(content_bytes)).convert("RGB")
    img = img.resize((target_size, target_size))
    arr = np.asarray(img, dtype=np.float32) / 255.0
    return arr
