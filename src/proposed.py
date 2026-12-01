import cv2
import numpy as np


def homomorphic_filter(
    gray: np.ndarray,
    d0: float = 30.0,
    gamma_l: float = 0.5,
    gamma_h: float = 1.5,
    c: float = 1.0,
) -> np.ndarray:
    """
    Lọc đồng hình (Homomorphic Filtering) trong miền tần số:
    Nén thành phần chiếu sáng L(x,y) (tần số thấp) và tăng cường phản xạ R(x,y) (tần số cao).
    """
    img_float = np.float32(gray) + 1.0
    img_log = np.log(img_float)

    rows, cols = gray.shape
    dft = np.fft.fft2(img_log)
    dft_shift = np.fft.fftshift(dft)

    u = np.arange(rows) - rows // 2
    v = np.arange(cols) - cols // 2
    V, U = np.meshgrid(v, u)
    d_sq = U**2 + V**2

    h_filter = (gamma_h - gamma_l) * (1.0 - np.exp(-c * (d_sq / (d0**2 + 1e-8)))) + gamma_l
    filtered_shift = dft_shift * h_filter

    img_ifft = np.fft.ifft2(np.fft.ifftshift(filtered_shift))
    img_exp = np.exp(np.real(img_ifft)) - 1.0
    img_exp = np.clip(img_exp, 0, 255)
    return np.uint8(img_exp)


def run_proposed(
    image_bgr: np.ndarray,
    d0: float = 30.0,
    gamma_l: float = 0.5,
    gamma_h: float = 1.5,
    clip_limit: float = 2.0,
    tile_grid_size: tuple[int, int] = (8, 8),
    block_size: int = 19,
    c_val: int = 9,
    use_homomorphic: bool = True,
    use_clahe: bool = True,
) -> dict[str, np.ndarray]:
    """
    Phương pháp đề xuất P:
    Grayscale -> Homomorphic Filtering -> CLAHE -> Adaptive Thresholding.
    Trả về dict chứa ảnh trung gian và ảnh kết quả để phục vụ E2/E3.
    """
    if image_bgr.ndim == 2:
        gray = image_bgr.copy()
    else:
        gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    step1 = (
        homomorphic_filter(gray, d0=d0, gamma_l=gamma_l, gamma_h=gamma_h)
        if use_homomorphic
        else gray.copy()
    )

    if use_clahe:
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
        step2 = clahe.apply(step1)
    else:
        step2 = step1.copy()

    # block_size của Adaptive Threshold bắt buộc là số lẻ >= 3
    block_size = max(3, int(block_size) | 1)
    binary = cv2.adaptiveThreshold(
        step2,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        block_size,
        c_val,
    )

    return {
        "gray": gray,
        "homomorphic": step1,
        "clahe": step2,
        "binary": binary,
    }
