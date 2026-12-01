# Kiểm tra bổ sung: cùng ảnh Dev, chỉ thay đổi độ chiếu sáng.
# Không dùng các ảnh biến đổi này thay cho tập Test thực tế.
from run_e1 import ROOT, load_data, get_label, crop_plate, brightness_gap
from src.baseline import baseline_steps, read_plate
from src.metrics import compute_character_accuracy
import cv2
import numpy as np
import pandas as pd


def main():
    metadata, samples = load_data()
    out = ROOT / 'results' / 'lighting_check'
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for _, sample in samples.iterrows():
        found = metadata[metadata['filename'] == sample.filename]
        if len(found) != 1:
            continue
        meta = found.iloc[0]
        if meta['split'] not in ['train', 'validation', 'dev']:
            continue
        gt = get_label(meta, int(sample.plate))
        if not gt:
            continue
        crop = crop_plate(ROOT / 'data/raw_images' / sample.filename, sample)
        # Hệ số sáng giảm dần từ trái sang phải, không đổi kích thước/góc nhìn.
        for strength in [0.0, 0.3, 0.6, 0.8]:
            light = np.linspace(1, 1-strength, crop.shape[1])
            changed = (crop.astype(float) * light[None, :, None]).astype(np.uint8)
            gray, blur, binary, threshold = baseline_steps(changed)
            pred = read_plate(binary, int(sample.lines))
            rows.append([sample.filename, int(sample.plate), strength, gt, pred,
                         compute_character_accuracy(pred, gt), brightness_gap(gray)])
    df = pd.DataFrame(rows, columns=['filename', 'plate', 'strength', 'ground_truth',
                                     'prediction', 'accuracy', 'brightness_gap'])
    df.to_csv(out / 'details.csv', index=False, encoding='utf-8-sig')
    summary = df.groupby('strength')['accuracy'].agg(['count', 'mean'])
    summary.to_csv(out / 'summary.csv', encoding='utf-8-sig')
    print(summary)


if __name__ == '__main__':
    main()
