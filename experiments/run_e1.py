import argparse
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.baseline import baseline_steps, read_plate, clean_text
from src.metrics import compute_character_accuracy

LEVELS = {'nhẹ': 'nhe', 'trung bình': 'trung_binh', 'nặng': 'nang'}


def load_data(draft=False, kaggle=False):
    if kaggle:
        metadata = pd.read_csv(ROOT / 'data/kaggle_e1_metadata.csv', dtype=str).fillna('')
    elif draft:
        metadata = pd.read_csv(ROOT / 'data/metadata_e1_draft.csv', dtype=str).fillna('')
    else:
        metadata = pd.read_excel(ROOT / 'data/metadata.xlsx', dtype=str).fillna('')
    metadata['filename'] = metadata['filename'].str.strip().str.rstrip(',').str.strip()
    metadata['split'] = metadata['split'].str.strip().str.lower()
    metadata['illumination_level'] = metadata['illumination_level'].str.strip().str.lower()
    samples = pd.read_csv(ROOT / 'experiments' / ('e1_samples_kaggle.csv' if kaggle else 'e1_samples_draft.csv' if draft else 'e1_samples.csv'))
    return metadata, samples


def get_label(meta, plate):
    labels = meta['ground_truth'].split(';')
    if plate > len(labels):
        return ''
    label = labels[plate - 1].strip()
    if not label or 'CẦN KIỂM TRA' in label.upper():
        return ''
    return clean_text(label)


def crop_plate(path, sample):
    # Tọa độ tương đối 0..1, cố định trước khi chạy OCR
    image = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError('Không đọc được ảnh')
    h, w = image.shape[:2]
    x1, y1, x2, y2 = sample.x1, sample.y1, sample.x2, sample.y2
    if not (0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1):
        raise ValueError('Tọa độ crop không hợp lệ')
    crop = image[int(y1*h):int(y2*h), int(x1*w):int(x2*w)]
    if min(crop.shape[:2]) < 5:
        raise ValueError('Crop quá nhỏ')
    return crop


def brightness_gap(gray):
    # Chênh lệch trung bình sáng giữa 9 vùng: chỉ số mô tả bổ sung
    means = []
    for row in np.array_split(gray, 3, axis=0):
        for tile in np.array_split(row, 3, axis=1):
            means.append(tile.mean())
    return round(float(max(means) - min(means)), 2)


def save_image(crop, gray, blur, binary, threshold, path):
    fig, axes = plt.subplots(1, 4, figsize=(11, 3))
    images = [cv2.cvtColor(crop, cv2.COLOR_BGR2RGB), gray, blur, binary]
    titles = ['Original crop', 'Grayscale', 'Gaussian 5x5', f'Otsu T={threshold:.0f}']
    for ax, image, title in zip(axes, images, titles):
        ax.imshow(image, cmap='gray', vmin=0, vmax=255)
        ax.set_title(title)
        ax.axis('off')
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def run(pilot, draft=False, kaggle=False):
    metadata, samples = load_data(draft, kaggle)
    out = ROOT / 'results' / ('e1_kaggle' if kaggle else 'e1_draft' if draft else 'e1_pilot' if pilot else 'e1_test')
    out.mkdir(parents=True, exist_ok=True)
    rows, issues = [], []
    if not pilot:
        metadata = metadata[metadata['split'] == 'test']
    if metadata['filename'].duplicated().any():
        raise ValueError('Metadata trùng filename, cần TV2 xác nhận')
    if samples.duplicated(['filename', 'plate']).any():
        raise ValueError('CSV trùng vùng biển số')

    for _, meta in metadata.iterrows():
        name = meta['filename']
        level = meta['illumination_level']
        if level not in LEVELS:
            issues.append([name, 'Tầng ánh sáng không hợp lệ'])
            continue
        selected = samples[samples['filename'] == name]
        if selected.empty:
            issues.append([name, 'Thiếu tọa độ crop'])
            continue
        path = ROOT / meta['image_path'] if kaggle else ROOT / 'data' / ('raw_images' if pilot or draft else 'test/' + LEVELS[level]) / name
        if not path.exists():
            issues.append([name, 'Thiếu file ảnh: ' + str(path.relative_to(ROOT))])
        if meta['source'].strip().lower() in ['', 'internet']:
            issues.append([name, 'Nguồn ảnh chưa cụ thể'])
        for _, sample in selected.iterrows():
            plate = int(sample.plate)
            gt = get_label(meta, plate)
            if not gt:
                issues.append([name, f'Biển {plate}: thiếu ground truth'])
            if not path.exists():
                continue
            crop = crop_plate(path, sample)
            gray, blur, binary, threshold = baseline_steps(crop)
            pred = read_plate(binary, int(sample.lines))
            acc = compute_character_accuracy(pred, gt) if gt else None
            filename = f'{Path(name).stem}_{plate}.png'
            save_image(crop, gray, blur, binary, threshold, out / filename)
            rows.append([name, plate, meta['split'], level, gt, pred, acc,
                         int(pred == gt) if gt else None, threshold,
                         brightness_gap(gray), crop.shape[1], crop.shape[0], filename])

    columns = ['filename', 'plate', 'split', 'level', 'ground_truth', 'prediction',
               'accuracy', 'exact_match', 'threshold', 'brightness_gap', 'width', 'height', 'image']
    df = pd.DataFrame(rows, columns=columns)
    df.to_csv(out / 'details.csv', index=False, encoding='utf-8-sig')
    summary = []
    for level in LEVELS:
        group = df[df['level'] == level]
        labeled = group.dropna(subset=['accuracy'])
        expected = metadata[metadata['illumination_level'] == level]['filename'].nunique()
        summary.append([level, expected, group['filename'].nunique(), len(group), len(labeled),
                        labeled['accuracy'].mean() if len(labeled) else None,
                        labeled['exact_match'].mean() if len(labeled) else None])
        if not len(labeled):
            issues.append([level, 'Không có vùng biển số đủ nhãn để tính chỉ số'])
    summary = pd.DataFrame(summary, columns=['level', 'expected_images', 'processed_images',
                           'processed_plates', 'labeled_plates', 'character_accuracy', 'plate_accuracy'])
    summary.to_csv(out / 'summary.csv', index=False, encoding='utf-8-sig')
    pd.DataFrame(issues, columns=['item', 'issue']).to_csv(out / 'issues.csv', index=False, encoding='utf-8-sig')
    print(summary.to_string(index=False))
    if kaggle:
        print('KAGGLE: tập val riêng, cần xác nhận nguồn gốc ảnh thực và giấy phép.')
    elif draft:
        print('DRAFT: ảnh đã dùng trong Pilot, nhãn chưa được nhóm xác nhận; không phải Test độc lập.')
    elif pilot:
        print('PILOT: nhãn và tầng sơ bộ, không dùng thay Test.')
    elif issues:
        print('E1 CHƯA SẴN SÀNG: xem issues.csv, không kết luận chính thức.')
        return 1
    else:
        print('Đủ kiểm tra tự động; cần nhóm xác nhận crop, nhãn và yếu tố gây nhiễu.')
    return 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--draft', action='store_true')
    parser.add_argument('--kaggle', action='store_true')
    args = parser.parse_args()
    if sum([args.pilot, args.draft, args.kaggle]) > 1:
        parser.error('Chỉ chọn một chế độ')
    sys.exit(run(args.pilot, args.draft, args.kaggle))
