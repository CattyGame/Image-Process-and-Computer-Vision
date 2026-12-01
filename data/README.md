# Dataset

## Nguồn dữ liệu

Vietnamese License Plate OCR

https://www.kaggle.com/datasets/wirqhuy/vietnamese-license-plate-ocr

Dataset được sử dụng chung cho toàn bộ thực nghiệm E1, E2, E3 và E4.

## Cấu trúc dữ liệu

| Tầng ánh sáng | Development | Test |
|---|---:|---:|
| Nhẹ | 72 | 7 |
| Trung bình | 71 | 13 |
| Nặng | 71 | 12 |
| Tổng | 214 | 32 |

Tổng cộng: 246 ảnh biển số.

## Quy trình chuẩn bị

1. Tải dataset từ Kaggle.
2. Giữ nguyên file archive.zip.
3. Chạy lệnh từ thư mục gốc repository:

   `python experiments/prepare_dataset.py <archive_path>`

## Các file dữ liệu

- `images/dev/`: Dữ liệu phát triển và lựa chọn tham số.
- `images/test/`: Dữ liệu đánh giá.
- `metadata.csv`: Metadata và Ground Truth dùng chung.
- `illumination_thresholds.txt`: Ngưỡng phân tầng ánh sáng.

## Phân tầng ánh sáng

Ảnh xám được chia thành lưới 3 × 3. Mức độ không đồng đều được ước lượng bằng chênh lệch giữa giá trị trung bình mức xám lớn nhất và nhỏ nhất của chín vùng.

Hai ngưỡng được xác định trên Development Set:

- Nhẹ: D ≤ 66.003795 (xấp xỉ).
- Trung bình: 66.003795 < D ≤ 90.802648 (xấp xỉ).
- Nặng: D > 90.802648 (xấp xỉ).

Script sử dụng ngưỡng đầy đủ khi phân tầng. Chỉ số D là đại lượng ước lượng, không phải phép đo trực tiếp trường chiếu sáng.

## Quy định sử dụng

- E1: Đánh giá Baseline trên Test Set.
- E2: Lựa chọn tham số trên Development Set.
- E3: Đánh giá đóng góp từng thành phần trên Test Set.
- E4: Đánh giá giới hạn hoạt động theo thiết kế thực nghiệm của nhóm.
- Không sử dụng Test Set để tối ưu tham số.
- Không tự ý thay đổi Ground Truth hoặc phân tầng.
- Tất cả thực nghiệm sử dụng chung metadata.csv.

## Tính toàn vẹn

Metadata chứa SHA256 của từng ảnh để kiểm tra tính toàn vẹn. Ảnh trùng nội dung hoặc trùng nhãn giữa Development Set và Test Set đã được loại bỏ theo quy trình chuẩn bị dữ liệu.

## Giấy phép và phân phối

Ảnh được tái tạo từ dataset Kaggle trên máy của từng thành viên. Không đưa toàn bộ ảnh lên GitHub khi chưa xác minh quyền phân phối và giấy phép của nguồn dữ liệu.