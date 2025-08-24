# utils/allowed_image.py
from PIL import Image
import io
import numpy as np

def allowed_image(filename: str) -> bool:
    return filename.lower().endswith(('.png', '.jpg', '.jpeg'))

def load_image_to_np(file_bytes: bytes) -> np.ndarray:
    """
    Convert uploaded image bytes to numpy array.
    """
    image = Image.open(io.BytesIO(file_bytes)).convert('RGB')
    return np.array(image)
