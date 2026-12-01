import cv2
import numpy as np
import subprocess


def baseline_steps(image_bgr):
    # Chuyển ảnh xám, giảm nhiễu rồi tìm ngưỡng Otsu
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    threshold, binary = cv2.threshold(
        blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    return gray, blurred, binary, threshold


def run_baseline(image_bgr):
    # Giữ kiểu output như code gốc của nhóm
    return baseline_steps(image_bgr)[2]


def clean_text(text):
    return ''.join(c for c in str(text).upper()
                   if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')


def read_plate(binary, lines=1):
    # OCR cần chữ tối, nền sáng; dùng viền để ước lượng nền
    border = np.concatenate([binary[0], binary[-1], binary[:, 0], binary[:, -1]])
    if border.mean() < 127:
        binary = cv2.bitwise_not(binary)

    scale = max(1, 100 / binary.shape[0])
    binary = cv2.resize(binary, None, fx=scale, fy=scale,
                        interpolation=cv2.INTER_NEAREST)
    binary = cv2.copyMakeBorder(binary, 10, 10, 10, 10,
                                cv2.BORDER_CONSTANT, value=255)
    ok, buffer = cv2.imencode('.png', binary)
    if not ok:
        raise ValueError('Không mã hóa được ảnh')

    # PSM 7: một dòng; PSM 6: một khối nhiều dòng
    mode = '7' if lines == 1 else '6'
    result = subprocess.run(
        ['tesseract', 'stdin', 'stdout', '-l', 'eng', '--psm', mode,
         '-c', 'tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'],
        input=buffer.tobytes(), capture_output=True, check=True
    )
    return clean_text(result.stdout.decode('utf-8'))
