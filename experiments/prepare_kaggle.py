# Chuẩn bị ảnh crop từ ZIP Kaggle, không thay đổi dữ liệu cũ.
import argparse
import hashlib
import zipfile
from pathlib import Path
import cv2
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'https://www.kaggle.com/datasets/wirqhuy/vietnamese-license-plate-ocr'
PREFIX = 'lp_ocr_dataset_vi/'


def collect(z, split):
    rows = []
    for line in z.read(PREFIX + 'labels/' + split + '.txt').decode().splitlines():
        path, label = line.split('\t')
        if not Path(path).name.startswith('car_'):
            continue
        data = z.read(PREFIX + path)
        gray = cv2.imdecode(np.frombuffer(data, np.uint8), 0)
        if gray is None:
            continue
        h, w = gray.shape
        if h < 25 or not 2.3 <= w / h <= 6:
            continue
        if not all(c in ' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789' for c in label):
            continue
        label = label.replace(' ', '')
        means = [tile.mean() for row in np.array_split(gray, 3, axis=0)
                 for tile in np.array_split(row, 3, axis=1)]
        rows.append(dict(path=path, ground_truth=label, width=w, height=h,
                         gap=float(max(means)-min(means)), sha256=hashlib.sha256(data).hexdigest()))
    return pd.DataFrame(rows)


def prepare(archive):
    with zipfile.ZipFile(archive) as z:
        dev = collect(z, 'train').drop_duplicates('sha256')
        test = collect(z, 'val').drop_duplicates('sha256')
        # Loại trùng nội dung hoặc nhãn biển giữa hai tập.
        test = test[~test.sha256.isin(dev.sha256) & ~test.ground_truth.isin(dev.ground_truth)]
        low, high = dev.gap.quantile([1/3, 2/3])
        rows = []
        for split, frame in [('dev', dev), ('test', test)]:
            for r in frame.itertuples():
                level = 'nhẹ' if r.gap <= low else 'trung bình' if r.gap <= high else 'nặng'
                folder = {'nhẹ':'nhe','trung bình':'trung_binh','nặng':'nang'}[level]
                name = 'kaggle_' + split + '_' + Path(r.path).name
                dest = ROOT / 'data/kaggle_e1' / split / folder / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(z.read(PREFIX + r.path))
                rows.append(dict(filename=name, split=split, illumination_level=level,
                                 ground_truth=r.ground_truth, source=SOURCE, original_path=r.path,
                                 brightness_gap=r.gap, width=r.width, height=r.height,
                                 sha256=r.sha256, image_path=str(dest.relative_to(ROOT))))
        metadata = pd.DataFrame(rows)
        metadata.to_csv(ROOT/'data/kaggle_e1_metadata.csv', index=False, encoding='utf-8-sig')
        metadata[['filename']].assign(plate=1,x1=0,y1=0,x2=1,y2=1,lines=1).to_csv(ROOT/'experiments/e1_samples_kaggle.csv',index=False)
        (ROOT/'data/kaggle_e1_thresholds.txt').write_text(f'Dev tertiles: {low:.6f}, {high:.6f}\n',encoding='utf-8')
        print(metadata.groupby(['split','illumination_level']).size())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('archive')
    prepare(parser.parse_args().archive)
