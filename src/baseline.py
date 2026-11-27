import cv2
import numpy as np


def run_baseline(image_bgr: np.ndarray) -> np.ndarray:
    """
    Pipeline Baseline chuẩn:
    Ảnh màu -> Ảnh xám -> Lọc Gaussian nhẹ -> Phân ngưỡng toàn cục (Otsu).
    """
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return binary
