import os
import uuid

UPLOAD_DIR = "uploads"

def save_mri_file(file) -> str:
    """Save uploaded MRI scan and return file path."""
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)
    filename = f"{uuid.uuid4()}_{file.filename}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(file.file.read())
    return filepath

def analyze_mri(filepath: str) -> dict:
    """Mock MRI scan analysis."""
    # Later replace with actual AI model
    return {
        "file": filepath,
        "findings": "No major abnormalities detected (mock).",
        "confidence": 0.92
    }
