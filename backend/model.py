import numpy as np
from skimage import filters, color, exposure

class MRIModel:
    """
    Lightweight heuristic 'model' for MVP demo.
    It extracts edge density, contrast and brightness, then maps to a risk score.
    Replace the `predict` method with a real ONNX/PyTorch model later.
    """

    def __init__(self):
        self._ready = True

    def predict(self, img_rgb: np.ndarray):
        # img_rgb: [H,W,3], float32 0..1
        gray = color.rgb2gray(img_rgb)  # [H,W], 0..1

        # features
        edges = filters.sobel(gray)             # edge magnitude
        edge_density = float(np.mean(edges > 0.1))

        contrast = float(exposure.is_low_contrast(gray, fraction_threshold=0.25))
        # `is_low_contrast` returns True/False; we invert to make it numeric:
        # low contrast -> 1.0 (potentially concerning in MRI), high contrast -> 0.0
        low_contrast_score = 1.0 if contrast else 0.0

        brightness = float(np.mean(gray))       # 0..1
        bright_penalty = max(0.0, (0.5 - brightness))  # darker than 0.5 increases score

        # simple weighted fusion -> 0..1
        score = (
            0.45 * edge_density +
            0.35 * low_contrast_score +
            0.20 * bright_penalty
        )
        score = max(0.0, min(1.0, score))

        if score < 0.33:
            label = "Low"
        elif score < 0.66:
            label = "Possible Early"
        else:
            label = "Concerning"

        summary = {
            "edge_density": round(edge_density, 3),
            "low_contrast": float(low_contrast_score),
            "brightness": round(brightness, 3),
        }
        return {"risk_score": round(score, 3), "risk_label": label, "summary": summary}
