# Nhận Dạng Biển Số Xe Trong Tình Trạng Ánh Sáng Không Đều

**Môn học:** Xử Lý Ảnh và Thị Giác Máy Tính (121036) — Trường ĐH GTVT TP. Hồ Chí Minh (UTH)  
**Nhóm:** 5 thành viên | **Deadline:** 02/12/2026

## 1. Cấu trúc thư mục
```text
├── data/
│   ├── dev/                 # Tập phát triển (chọn & tinh chỉnh tham số)
│   └── test/                # Tập đánh giá (tách biệt hoàn toàn với dev)
│       ├── nhe/             # Tầng 1: Ánh sáng không đều mức Nhẹ
│       ├── trung_binh/      # Tầng 2: Ánh sáng không đều mức Trung bình
│       └── nang/            # Tầng 3: Ánh sáng không đều mức Nặng
├── src/
│   ├── baseline.py          # Pipeline chuẩn (Grayscale -> Gaussian -> Otsu)
│   ├── proposed.py          # Phương pháp đề xuất (Homomorphic + CLAHE + Adaptive)
│   └── metrics.py           # Thước đo định lượng (Accuracy, CER, IoU)
├── experiments/
│   └── run_experiments.py   # Script chạy 4 thí nghiệm bắt buộc (E1-E4)
├── Tuyen_Bo_Thach_Thuc.md   # Tuyên bố thách thức (A, B, C) & Dự đoán điểm gãy
├── Phan_Cong_Nhiem_Vu_Project_CV.pdf
└── requirements.txt
```

## 2. Cài đặt môi trường
```bash
pip install -r requirements.txt
```

## 3. Chạy thử nghiệm
```bash
python experiments/run_experiments.py
```
