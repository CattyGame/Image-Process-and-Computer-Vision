"""Thí nghiệm E2 — Khảo sát tham số của phương pháp P (TV4).

Quét từng tham số chính (mỗi tham số >= 3 giá trị) trên tập Dev,
ghi chỉ số + ảnh trung gian. Tham số chốt trên Dev -> best_params.json
(TV5/TV1 dùng cho E3/E4, TUYỆT ĐỐI không tune trên Test).

Chỉ số (không cần OCR, tính trực tiếp trên ảnh Dev):
  - eta: độ tách lớp Otsu của ảnh sau CLAHE dưới mặt nạ adaptive
         (= phuong sai lien-lop / phuong sai tong, cang cao cang tot).
  - n_cc: số thành phần liên thông có kích thước/tỷ lệ giống ký tự,
          so với số ký tự kỳ vọng len(ground_truth).
  - fg_ratio: tỷ lệ pixel foreground (sanity check).
"""
import csv
import json
import os
import sys

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from proposed import run_proposed

BASE = os.path.join(os.path.dirname(__file__), "..")
META_CSV = os.path.join(BASE, "data", "metadata.csv")
OUT_DIR = os.path.join(BASE, "results", "e2")

# Cấu hình gốc (baseline của P) — các tham số không quét giữ nguyên.
DEFAULTS = dict(
    d0=30.0, gamma_l=0.5, gamma_h=1.5,
    clip_limit=2.0, tile_grid_size=(8, 8),
    block_size=19, c_val=9,
)

# Ba lần quét, mỗi lần 1 tham số x 3 giá trị.
SWEEPS = [
    ("d0", [10.0, 30.0, 60.0]),
    ("clip_limit", [1.0, 2.0, 4.0]),
    ("block_size", [11, 19, 31]),
]


def otsu_eta(gray: np.ndarray, mask: np.ndarray) -> float:
    """Độ tách lớp Otsu: var_lien_lop / var_tong (0..1)."""
    g = gray.astype(np.float64).ravel()
    m = (mask > 0).ravel()
    if m.sum() == 0 or m.sum() == len(m):
        return 0.0
    total_var = g.var()
    if total_var <= 0:
        return 0.0
    w1 = m.mean()
    w0 = 1.0 - w1
    between = w0 * w1 * (g[m].mean() - g[~m].mean()) ** 2
    return float(between / total_var)


def count_char_like(binary: np.ndarray) -> tuple[int, float]:
    """Đếm thành phần liên thông giống ký tự + tỷ lệ foreground."""
    fg = (binary == 0)  # chữ tối trên nền sáng
    if fg.mean() > 0.5:  # nền tối -> đảo lại
        fg = ~fg
    fg_ratio = float(fg.mean())
    num, _, stats, _ = cv2.connectedComponentsWithStats(
        fg.astype(np.uint8), connectivity=8
    )
    h, w = binary.shape
    area = h * w
    n_cc = 0
    for i in range(1, num):
        x, y, bw, bh, sz = stats[i]
        if not (0.0005 * area <= sz <= 0.05 * area):
            continue
        if bh == 0 or not (0.15 <= bw / bh <= 1.2):
            continue
        n_cc += 1
    return n_cc, fg_ratio


def load_dev():
    items, levels = [], {}

    with open(META_CSV, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["split"].strip() != "dev":
                continue

            filename = row["filename"].strip()
            path = os.path.join(BASE, row["image_path"].strip())

            img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)

            if img is None:
                raise RuntimeError(f"Cannot read image: {path}")

            gt = "".join(
                c for c in row["ground_truth"].upper()
                if c.isalnum()
            )

            if not gt:
                raise ValueError(f"Missing ground truth: {filename}")

            items.append((filename, img, gt))
            levels[filename] = row["illumination_level"].strip()

    if len(items) != 214 or len(levels) != 214:
        raise ValueError("Expected 214 unique Dev images")

    return items, levels

def pick_figure_items(items, levels, per_level=2):
    """Chọn tối đa per_level ảnh mỗi tầng sáng để vẽ hình minh họa."""
    seen = {}
    picked = []
    for name, img, gt in items:
        lvl = levels.get(name, "")
        if seen.get(lvl, 0) < per_level:
            picked.append((name, img, gt))
            seen[lvl] = seen.get(lvl, 0) + 1
    return picked


def run_all(items, params):
    """Chạy P trên mọi ảnh Dev với 1 bộ tham số -> dict filename -> (out, eta, n_cc, fg)."""
    res = {}
    for name, img, gt in items:
        out = run_proposed(img, **params)
        eta = otsu_eta(out["clahe"], out["binary"])
        n_cc, fg = count_char_like(out["binary"])
        res[name] = (out, eta, n_cc, fg, len(gt))
    return res


def save_sweep_fig(name, sweep, values, outs, etas, path):
    n = len(values)
    fig, axes = plt.subplots(1, n, figsize=(4 * n, 4))
    for ax, v, o, e in zip(axes, values, outs, etas):
        ax.imshow(o["binary"], cmap="gray")
        ax.set_title(f"{sweep}={v}\neta={e:.3f}")
        ax.axis("off")
    fig.suptitle(f"E2: {name} — quet {sweep}")
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def save_strip_fig(name, out, path):
    fig, axes = plt.subplots(1, 4, figsize=(12, 4))
    for ax, (k, img) in zip(axes, out.items()):
        ax.imshow(img, cmap="gray")
        ax.set_title(k)
        ax.axis("off")
    fig.suptitle(f"Pipeline P (best): {name}")
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    items, levels = load_dev()
    print(f"Dev: {len(items)} anh")
    fig_items = pick_figure_items(items, levels)
    fig_names = {n for n, _, _ in fig_items}
    print(f"Minh hoa: {len(fig_items)} anh "
          f"({', '.join(n for n, _, _ in fig_items)})")

    rows = []
    best_by_sweep = {}
    for sweep, values in SWEEPS:
        outs_each, etas_each = [], []
        for v in values:
            params = dict(DEFAULTS)
            params[sweep] = v
            res = run_all(items, params)
            mean_eta = float(np.mean([r[1] for r in res.values()]))
            outs_each.append(res)
            etas_each.append(mean_eta)
            for name, (_, eta, n_cc, fg, n_exp) in res.items():
                rows.append([sweep, v, name, round(eta, 4), n_cc, n_exp,
                             round(fg, 4)])
            print(f"  {sweep}={v}: mean_eta={mean_eta:.4f}")
        best_v = values[int(np.argmax(etas_each))]
        best_by_sweep[sweep] = best_v
        # Ảnh so sánh cho ảnh minh họa trong lần quét này
        for name, _, _ in fig_items:
            per_img_outs = [outs_each[i][name][0] for i in range(len(values))]
            per_img_etas = [outs_each[i][name][1] for i in range(len(values))]
            safe = "".join(c if c.isalnum() else "_" for c in name)
            save_sweep_fig(name, sweep, values, per_img_outs, per_img_etas,
                           os.path.join(OUT_DIR, f"sweep_{sweep}_{safe}.png"))

    with open(os.path.join(OUT_DIR, "e2_scores.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sweep", "value", "image", "eta", "n_cc",
                    "n_expected", "fg_ratio"])
        w.writerows(rows)

    # Bộ tham số chốt = giá trị tốt nhất mỗi lần quét (trên Dev).
    best = dict(DEFAULTS)
    for sweep, values in SWEEPS:
        best[sweep] = best_by_sweep[sweep]
        if sweep == "tile_grid_size":
            best[sweep] = list(best[sweep])
    with open(os.path.join(OUT_DIR, "best_params.json"), "w",
              encoding="utf-8") as f:
        json.dump(best, f, indent=2, ensure_ascii=False)
    print("best_params:", best)

    # Dải ảnh trung gian 4 bước với cấu hình chốt (cho Báo cáo/Notebook).
    res_best = run_all(items, {k: v for k, v in best.items()
                               if k != "tile_grid_size"}
                       | {"tile_grid_size": tuple(DEFAULTS["tile_grid_size"])})
    for name, (out, eta, n_cc, fg, n_exp) in res_best.items():
        if name not in fig_names:
            continue
        safe = "".join(c if c.isalnum() else "_" for c in name)
        save_strip_fig(name, out,
                       os.path.join(OUT_DIR, f"strip_best_{safe}.png"))
    print(f"Xong. Ket qua trong {OUT_DIR}")


if __name__ == "__main__":
    main()
