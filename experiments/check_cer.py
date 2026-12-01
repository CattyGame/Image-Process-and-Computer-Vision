"""CER bổ sung cho E1 draft; không thay đổi metrics.py của nhóm."""
from pathlib import Path
import pandas as pd


def edit_distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        next_row = [i]
        for j, y in enumerate(b, 1):
            next_row.append(min(next_row[-1] + 1, row[j] + 1,
                                row[j - 1] + int(x != y)))
        row = next_row
    return row[-1]


def main():
    folder = Path(__file__).resolve().parents[1] / 'results/e1_draft'
    df = pd.read_csv(folder / 'details.csv', keep_default_na=False, dtype=str)
    rows = []
    for _, r in df.iterrows():
        if r.ground_truth:
            errors = edit_distance(r.prediction, r.ground_truth)
            rows.append([r.filename, r.level, errors, len(r.ground_truth),
                         errors / len(r.ground_truth)])
    out = pd.DataFrame(rows, columns=['filename', 'level', 'edit_distance', 'gt_length', 'cer'])
    out.to_csv(folder / 'cer_diagnostic.csv', index=False, encoding='utf-8-sig')
    print(out.groupby('level').cer.mean())


if __name__ == '__main__':
    main()
