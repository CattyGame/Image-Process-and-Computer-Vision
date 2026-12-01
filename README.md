# Nhận dạng biển số xe trong tình trạng ánh sáng không đều

**Môn học:** Xử lý ảnh và Thị giác máy tính (121036)

**Trường:** Đại học Giao thông Vận tải TP. Hồ Chí Minh (UTH)

**Nhóm:** 5 thành viên

## 1. Giới thiệu

Đề tài nghiên cứu ảnh hưởng của ánh sáng không đều đến khả năng nhận dạng biển số xe và khảo sát phương pháp tiền xử lý ảnh nhằm hạn chế ảnh hưởng của thách thức này.

Hai phương pháp được sử dụng:

- **Baseline:** Grayscale → Gaussian Blur → Otsu Thresholding.
- **Proposed Method (P):** Grayscale → Homomorphic Filtering → CLAHE → Adaptive Thresholding.

Các phương pháp sử dụng chung Tesseract OCR và hệ thống đánh giá để bảo đảm tính nhất quán giữa các thực nghiệm.

## 2. Dataset

Nguồn dữ liệu: [Vietnamese License Plate OCR – Kaggle](https://www.kaggle.com/datasets/wirqhuy/vietnamese-license-plate-ocr)

Dataset được chia thành tập Dev và Test:

| Mức ánh sáng không đều | Dev | Test |
|---|---:|---:|
| Nhẹ | 72 | 7 |
| Trung bình | 71 | 13 |
| Nặng | 71 | 12 |
| Tổng | 214 | 32 |

Tổng cộng: 246 ảnh biển số xe.

Mức ánh sáng không đều được ước lượng thông qua chênh lệch độ sáng trung bình giữa các vùng ảnh. Đây là chỉ số đại diện, không phải phép đo trực tiếp điều kiện chiếu sáng.

Tập Dev được sử dụng để khảo sát và lựa chọn tham số. Tập Test được sử dụng để đánh giá các phương pháp.

Toàn bộ metadata được quản lý tại `data/metadata.csv`.

Xem thêm `data/README.md` để biết cách chuẩn bị dataset.

## 3. Cấu trúc repository

```text
data/
    images/
        dev/
        test/
    metadata.csv
    illumination_thresholds.txt
    README.md

src/
    baseline.py
    proposed.py
    metrics.py

experiments/
    prepare_dataset.py
    run_experiments.py
    e1.ipynb
    e1_core.py
    run_e1.py
    run_e2.py
    e3_e4.ipynb
    e3_e4_core.py
    run_e3_e4.py
    make_tv4_slides.py

results/
    e1/
    e2/
    e3/
    e4/

docs/
tests/
    test_metrics.py

requirements.txt
.gitignore
README.md
```

## 4. Cài đặt môi trường

Tạo môi trường Python:

```bash
python -m venv .venv
```

Kích hoạt trên Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Cài đặt thư viện:

```bash
pip install -r requirements.txt
```

Cài đặt Tesseract OCR và bảo đảm chương trình có thể được gọi từ terminal:

```bash
tesseract --version
```

Môi trường thực nghiệm tham chiếu trên Windows sử dụng Tesseract 5.4.0.

## 5. Chuẩn bị dữ liệu

Tải dataset từ Kaggle.

Sử dụng `experiments/prepare_dataset.py` để chuẩn bị cấu trúc dữ liệu theo hướng dẫn trong `data/README.md`.

Ảnh dataset được lưu cục bộ, không được phân phối trực tiếp trong repository.

## 6. Thực nghiệm

### E1 – Đánh giá Baseline

Đánh giá ảnh hưởng của ánh sáng không đều đến khả năng nhận dạng biển số trên ba tầng dữ liệu.

```bash
python experiments/run_experiments.py --experiment e1
```

Notebook: `experiments/e1.ipynb`

Kết quả: `results/e1/`

### E2 – Khảo sát tham số

Khảo sát các tham số của phương pháp đề xuất trên 214 ảnh Dev:

- Tần số cắt d0.
- Giới hạn tương phản clip_limit.
- Kích thước cửa sổ block_size.

Bộ tham số được lựa chọn dựa trên chỉ số Eta.

```bash
python experiments/run_experiments.py --experiment e2
```

Kết quả: `results/e2/`

Tham số được lưu tại `results/e2/best_params.json`.

### E3 – Ablation Study

Đánh giá đóng góp của từng thành phần trong phương pháp đề xuất:

- Baseline.
- P Full.
- P No Homomorphic.
- P No CLAHE.
- P Otsu.

```bash
python experiments/run_experiments.py --experiment e3 --confirm-protocol
```

Kết quả: `results/e3/`

### E4 – Phân tích điểm gãy

Đánh giá khả năng chịu đựng của các phương pháp theo ba trục thách thức:

- Chói sáng cục bộ.
- Bóng tối cục bộ.
- Độ sắc nét của biên bóng.

```bash
python experiments/run_experiments.py --experiment e4 --confirm-protocol
```

Notebook E3/E4: `experiments/e3_e4.ipynb`

Kết quả: `results/e4/`

Lưu ý: Chạy lại thực nghiệm có thể ghi đè các file kết quả hiện tại. Cần sao lưu nếu muốn giữ kết quả của lần chạy trước.

## 7. Metrics

| Metric | Ý nghĩa |
|---|---|
| CER | Tỷ lệ lỗi ký tự dựa trên khoảng cách Levenshtein |
| Character Accuracy | Tỷ lệ ký tự đúng theo vị trí |
| Plate Accuracy | Tỷ lệ biển số được nhận dạng chính xác hoàn toàn |
| Eta | Độ tách lớp của ảnh, sử dụng trong E2 |

IoU không được sử dụng để đánh giá dataset hiện tại do không có Ground Truth Mask.

## 8. Kết quả thực nghiệm

### E1 – Baseline

| Mức ánh sáng không đều | CER | Character Accuracy | Plate Accuracy |
|---|---:|---:|---:|
| Nhẹ | 19,64% | 56,55% | 14,29% |
| Trung bình | 38,46% | 47,33% | 7,69% |
| Nặng | 58,33% | 20,72% | 8,33% |

### E3 – Ablation

| Phương pháp | CER toàn Test |
|---|---:|
| Baseline | 41,80% |
| P Full | 87,50% |
| P No Homomorphic | 80,08% |
| P No CLAHE | 86,72% |
| P Otsu | 80,08% |

Kết quả cho thấy hiệu quả nhận dạng của Baseline suy giảm khi chuyển sang các tầng ánh sáng không đều cao hơn.

Phương pháp đề xuất chưa cải thiện được hiệu quả OCR so với Baseline trong điều kiện thực nghiệm hiện tại. Các nguyên nhân và giới hạn được phân tích trong báo cáo.

## 9. Kiểm thử

```bash
python -m unittest discover -s tests
```

Kiểm thử nhanh E3/E4:

```bash
python experiments/run_e3_e4.py --smoke
```

## 10. Nguyên tắc thực nghiệm

- Sử dụng dataset và Metrics thống nhất.
- Không lựa chọn tham số trực tiếp trên tập Test.
- Sử dụng cùng OCR khi so sánh các phương pháp.
- Ghi nhận kết quả thực tế, kể cả khi phương pháp đề xuất không vượt qua Baseline.
- Lưu lại cấu hình và kết quả để hỗ trợ tái lập thực nghiệm.

Các khảo sát bổ sung được tiến hành sau khi xem kết quả Test cần được ghi nhận riêng và không được coi là đánh giá độc lập.

## 11. Tài liệu

Các tài liệu phân công, tuyên bố thách thức, hướng dẫn thực nghiệm, báo cáo và AI Usage Log được lưu trong repository.

Dataset thuộc nguồn dữ liệu bên ngoài. Việc sử dụng và phân phối lại cần tuân thủ điều khoản của nguồn cung cấp.