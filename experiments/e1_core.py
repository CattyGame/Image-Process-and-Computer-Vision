"""Hàm dùng chung cho notebook và CLI E1."""
from pathlib import Path
import hashlib
import platform
import subprocess
import json
import sys

import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.baseline import baseline_steps, clean_text, read_plate
from src.metrics import compute_character_accuracy
from src.metrics import compute_cer, edit_distance

LEVELS = ['nhẹ', 'trung bình', 'nặng']
METHODS = ['gray', 'gaussian', 'baseline']
ALPHAS = [0., .2, .4, .6]
OUT = ROOT / 'results/e1'


def load_dataset():
    meta = pd.read_csv(ROOT / 'data/metadata.csv', dtype=str,
                       keep_default_na=False)
    meta['ground_truth'] = meta.ground_truth.map(clean_text)
    meta['brightness_gap'] = pd.to_numeric(meta.brightness_gap)
    dev = meta[meta.split == 'dev'].copy()
    test = meta[meta.split == 'test'].copy()
    if len(dev) != 214 or len(test) != 32 or meta.filename.duplicated().any():
        raise ValueError('Manifest khác cấu hình 214 Dev / 32 Test hoặc trùng tên')
    if test.illumination_level.value_counts().reindex(LEVELS, fill_value=0).tolist() != [7,13,12]:
        raise ValueError('Phân tầng Test khác cấu hình đã chốt')
    if not meta.ground_truth.str.len().gt(0).all():
        raise ValueError('Có Ground Truth rỗng')
    if set(dev.sha256) & set(test.sha256) or set(dev.ground_truth) & set(test.ground_truth):
        raise ValueError('Trùng hash hoặc nhãn giữa Dev/Test')
    return dev, test


def load_image(row):
    path = ROOT / str(row.image_path).replace('\\', '/')
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != row.sha256:
        raise ValueError(f'Ảnh không khớp manifest: {row.filename}')
    image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f'Không đọc được ảnh: {row.filename}')
    return image


def score(pred, gt):
    return {'prediction': pred, 'ground_truth': gt,
            'edit_distance': edit_distance(pred, gt), 'gt_length': len(gt),
            'cer': compute_cer(pred, gt),
            'character_accuracy': compute_character_accuracy(pred, gt),
            'exact_match': int(pred == gt)}


def evaluate(row, image, methods=METHODS):
    gray, blurred, binary, threshold = baseline_steps(image)
    variants = {'gray': gray, 'gaussian': blurred, 'baseline': binary}
    rows = []
    for method in methods:
        pred = read_plate(variants[method], lines=1)
        rows.append({'filename': row.filename, 'level': row.illumination_level,
                     'brightness_gap': row.brightness_gap, 'method': method,
                     'threshold': threshold if method == 'baseline' else None,
                     'width': image.shape[1], 'height': image.shape[0],
                     **score(pred, row.ground_truth)})
    return rows


def summarize(frame, keys):
    s = frame.groupby(keys, sort=False).agg(n=('cer', 'size'), macro_cer=('cer', 'mean'),
        total_errors=('edit_distance', 'sum'), total_chars=('gt_length', 'sum'),
        character_accuracy=('character_accuracy', 'mean'), plate_accuracy=('exact_match', 'mean')).reset_index()
    s['micro_cer'] = s.total_errors / s.total_chars
    return s


def add_shadow(image, alpha):
    # Tối nhất bên trái, không đổi ở mép phải; không giảm sáng đồng đều.
    mask = np.linspace(1, 0, image.shape[1], dtype=np.float32)[None, :, None]
    return np.rint(image.astype(np.float32) * (1 - alpha * mask)).astype(np.uint8)


def select_control_dev(dev):
    # Chọn theo tên, trước khi xem OCR: 4 ảnh mỗi tầng.
    return pd.concat([dev[dev.illumination_level == level].sort_values('filename').head(4)
                      for level in LEVELS], ignore_index=True)


def plot_case(row, prediction):
    image = load_image(row)
    gray, blur, binary, t = baseline_steps(image)
    fig, ax = plt.subplots(2, 3, figsize=(12, 5), layout='constrained')
    for a, im, title in zip(ax.flat, [cv2.cvtColor(image, cv2.COLOR_BGR2RGB), gray, blur, binary],
                            ['Original ROI', 'Grayscale', 'Gaussian 5×5', f'Otsu T={t:.0f}']):
        a.imshow(im, cmap='gray', vmin=0, vmax=255)
        a.set_title(title); a.axis('off')
    ax[1, 1].hist(blur.ravel(), bins=256, range=(0, 256), color='gray')
    ax[1, 1].axvline(t, color='red', label=f'T={t:.0f}')
    ax[1, 1].set(xlabel='Gray level', ylabel='Pixel count'); ax[1, 1].legend()
    ax[1, 2].axis('off')
    ax[1, 2].text(0, .8, f'GT: {row.ground_truth}\nOCR: {prediction or "(empty)"}\nCER: {compute_cer(prediction, row.ground_truth):.1%}\nD: {row.brightness_gap:.2f}', va='top')
    fig.suptitle(row.filename)
    return fig


def save_results(comparison, control, test):
    if len(comparison) != 96 or comparison.duplicated(['filename','method']).any():
        raise ValueError('Thiếu hoặc trùng kết quả đối chứng')
    if set(comparison.filename) != set(test.filename) or set(comparison.method) != set(METHODS):
        raise ValueError('Kết quả không khớp Test hoặc phương pháp')
    if len(control) != 48 or control.duplicated(['filename','alpha']).any():
        raise ValueError('Thiếu hoặc trùng kết quả kiểm chứng Dev')
    OUT.mkdir(parents=True, exist_ok=True)
    baseline = comparison[comparison.method == 'baseline'].copy()
    summary = summarize(baseline, ['level']).set_index('level').loc[LEVELS].reset_index()
    comp = summarize(comparison, ['level', 'method'])
    ctrl = summarize(control, ['alpha']).sort_values('alpha')
    for name, df in [('details', baseline), ('summary', summary), ('comparison', comparison),
                     ('comparison_summary', comp), ('controlled_lighting', control), ('controlled_summary', ctrl)]:
        df.to_csv(OUT / f'{name}.csv', index=False, encoding='utf-8-sig')
    tesseract = subprocess.check_output(['tesseract','--version'], text=True).splitlines()[0]
    git = subprocess.run(['git','rev-parse','HEAD'], cwd=ROOT, capture_output=True, text=True)
    info = {'python': platform.python_version(), 'platform': platform.platform(),
            'opencv': cv2.__version__, 'numpy': np.__version__, 'pandas': pd.__version__,
            'tesseract': tesseract, 'git_commit': git.stdout.strip() if git.returncode == 0 else None,
            'manifest_sha256': hashlib.sha256((ROOT/'data/metadata.csv').read_bytes()).hexdigest(),
            'ocr_language': 'eng', 'psm': 7, 'primary_metric': 'macro_cer',
            'control_selection': 'first 4 sorted filenames per Dev stratum',
            'shadow': 'left-to-right linear ramp, alpha 0/0.2/0.4/0.6'}
    (OUT/'run_info.json').write_text(json.dumps(info, indent=2), encoding='utf-8')
    return summary, comp, ctrl
