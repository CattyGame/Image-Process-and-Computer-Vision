
import cv2
import os
import csv
import numpy as np

# Thu muc chua anh
IMAGE_FOLDER = os.path.join("dataset", "raw_images")

# File ket qua
OUTPUT_FILE = os.path.join("dataset", "brightness_report.csv")

# Cac dinh dang anh duoc ho tro
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".jfif", ".bmp")

results = []

if not os.path.isdir(IMAGE_FOLDER):
    print("Khong tim thay thu muc:", IMAGE_FOLDER)
else:
    for filename in sorted(os.listdir(IMAGE_FOLDER)):
        if filename.lower().endswith(IMAGE_EXTENSIONS):
            path = os.path.join(IMAGE_FOLDER, filename)

            image = cv2.imread(path)

            if image is None:
                print("Khong doc duoc anh:", filename)
                continue

            # Chuyen anh sang muc xam
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

            # Do sang trung binh
            brightness_mean = float(np.mean(gray))

            # Do lech chuan do sang
            brightness_std = float(np.std(gray))

            # Chia anh thanh cac o de so sanh sang toi
            h, w = gray.shape
            tile_means = []

            for y in range(0, h, max(1, h // 4)):
                for x in range(0, w, max(1, w // 4)):
                    tile = gray[y:min(y + max(1, h // 4), h),
                                x:min(x + max(1, w // 4), w)]
                    if tile.size > 0:
                        tile_means.append(float(np.mean(tile)))

            bright_dark_diff = (
                max(tile_means) - min(tile_means)
                if tile_means else 0
            )

            results.append([
                filename,
                round(brightness_mean, 2),
                round(brightness_std, 2),
                round(bright_dark_diff, 2)
            ])

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow([
            "filename",
            "brightness_mean",
            "brightness_std",
            "bright_dark_difference"
        ])
        writer.writerows(results)

    print("Da phan tich", len(results), "anh.")
    print("Ket qua duoc luu tai:", OUTPUT_FILE)
