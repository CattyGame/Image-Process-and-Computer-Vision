import numpy as np


def compute_iou(pred_mask: np.ndarray, gt_mask: np.ndarray) -> float:
    """Tính Intersection over Union (IoU) giữa mask dự đoán và ground truth."""
    pred = pred_mask > 0
    gt = gt_mask > 0
    intersection = np.logical_and(pred, gt).sum()
    union = np.logical_or(pred, gt).sum()
    if union == 0:
        return 1.0 if intersection == 0 else 0.0
    return float(intersection / union)


def compute_character_accuracy(pred_text: str, gt_text: str) -> float:
    """Tính độ chính xác ký tự đơn giản theo vị trí."""
    if not gt_text:
        return 1.0 if not pred_text else 0.0
    matches = sum(p == g for p, g in zip(pred_text, gt_text))
    return matches / max(len(pred_text), len(gt_text))
