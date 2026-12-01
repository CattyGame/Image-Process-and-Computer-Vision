"""Dựng tập Dev/Test biển Việt từ archive Kaggle + metadata của nhóm.

Đọc data/kaggle_e1_metadata.csv (đã phân tầng sáng, có GT) và chép ảnh
từ archive lp_ocr_dataset_vi sang:
  data/dev/                    <- các dòng split=dev (dùng cho E2)
  data/test/{nhe,trung_binh,nang}/ <- các dòng split=test (E1/E4, TV2/TV3)
  data/dev_labels.csv          <- filename,ground_truth,illumination_level
"""
import csv
import os
import shutil

BASE = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
ARCH = "/home/toi/Downloads/archive/lp_ocr_dataset_vi"
META = os.path.join(BASE, "data", "kaggle_e1_metadata.csv")
DEV_DIR = os.path.join(BASE, "data", "dev")
TEST_DIR = os.path.join(BASE, "data", "test")
LABEL_CSV = os.path.join(BASE, "data", "dev_labels.csv")

LEVEL_DIR = {"nhẹ": "nhe", "trung bình": "trung_binh", "nặng": "nang"}


def main():
    # Dọn Dev cũ (8 ảnh biển ngoại) để chốt chỉ dùng biển Việt.
    for d in [DEV_DIR]:
        for f in os.listdir(d):
            p = os.path.join(d, f)
            if os.path.isfile(p) and not f.startswith(".gitkeep"):
                os.remove(p)
    for lvl in LEVEL_DIR.values():
        os.makedirs(os.path.join(TEST_DIR, lvl), exist_ok=True)

    n_dev, n_test, missing = 0, 0, []
    labels = []
    with open(META, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            src = os.path.join(ARCH, row["original_path"].replace("\\", "/"))
            if not os.path.isfile(src):
                missing.append(row["original_path"])
                continue
            gt = "".join(c for c in row["ground_truth"].upper() if c.isalnum())
            lvl = LEVEL_DIR[row["illumination_level"].strip()]
            if row["split"].strip() == "dev":
                dst = os.path.join(DEV_DIR, row["filename"])
                shutil.copyfile(src, dst)
                labels.append([row["filename"], gt,
                               row["illumination_level"].strip()])
                n_dev += 1
            else:
                dst = os.path.join(TEST_DIR, lvl, row["filename"])
                shutil.copyfile(src, dst)
                n_test += 1

    with open(LABEL_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["filename", "ground_truth", "illumination_level"])
        w.writerows(labels)

    print(f"Dev: {n_dev} anh | Test: {n_test} anh | Thieu file: {len(missing)}")
    for m in missing[:10]:
        print("  thieu:", m)


if __name__ == "__main__":
    main()
