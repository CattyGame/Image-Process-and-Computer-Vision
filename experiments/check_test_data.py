"""Kiểm tra dữ liệu trước khi chạy E1 chính thức, không chạy OCR."""
import hashlib
from pathlib import Path
import pandas as pd
from run_e1 import ROOT, LEVELS, load_data, get_label, crop_plate


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    metadata, samples = load_data()
    old = {fingerprint(p) for folder in ['raw_images', 'dev']
           for p in (ROOT / 'data' / folder).rglob('*') if p.is_file() and p.suffix.lower() in ['.jpg', '.jpeg', '.jfif', '.png', '.bmp', '.webp']}
    issues = []
    counts = dict.fromkeys(LEVELS, 0)
    seen = set()
    if metadata.filename.duplicated().any():
        issues.append(('metadata', 'Trùng tên ảnh'))
    if samples.duplicated(['filename', 'plate']).any():
        issues.append(('crop', 'Trùng mã vùng biển'))
    for _, meta in metadata[metadata.split == 'test'].iterrows():
        name, level = meta.filename, meta.illumination_level
        if level not in LEVELS:
            issues.append((name, 'Tầng không hợp lệ'))
            continue
        before = len(issues)
        path = ROOT / 'data' / 'test' / LEVELS[level] / name
        if not path.is_file():
            issues.append((name, 'Thiếu ảnh Test'))
        else:
            digest = fingerprint(path)
            if digest in old or digest in seen:
                issues.append((name, 'Trùng byte với Pilot/Dev hoặc Test khác'))
            seen.add(digest)
        if not meta.source.strip().startswith(('https://', 'http://')) and not meta.source.strip().lower().startswith('tự chụp:'):
            issues.append((name, 'Cần URL nguồn hoặc thông tin tự chụp'))
        selected = samples[samples.filename == name]
        if selected.empty:
            issues.append((name, 'Thiếu crop'))
        for _, sample in selected.iterrows():
            if not get_label(meta, int(sample.plate)):
                issues.append((name, 'Thiếu nhãn vùng biển'))
            if path.is_file():
                try:
                    crop_plate(path, sample)
                except Exception as err:
                    issues.append((name, str(err)))
        if before == len(issues):
            counts[level] += 1
    for level, count in counts.items():
        if not count:
            issues.append((level, 'Chưa có ảnh đủ kiểm tra tự động'))
    out = ROOT / 'results' / 'data_check'
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(issues, columns=['item', 'issue']).to_csv(out / 'issues.csv', index=False, encoding='utf-8-sig')
    print(counts)
    print(pd.DataFrame(issues, columns=['item', 'issue']).to_string(index=False))
    print('Cần xác nhận thủ công: nhãn, giấy phép, crop, ảnh gần trùng, tiêu chí tầng và lịch sử sử dụng ảnh.')
    return int(bool(issues))


if __name__ == '__main__':
    raise SystemExit(main())
