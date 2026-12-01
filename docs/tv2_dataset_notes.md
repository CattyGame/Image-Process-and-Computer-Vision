# Dataset dùng chung E1–E4 — ghi chú tích hợp

Nguồn: [Vietnamese License Plate OCR](https://www.kaggle.com/datasets/wirqhuy/vietnamese-license-plate-ocr). Bộ dữ liệu Kaggle được dùng để thay thế dữ liệu thử ban đầu; không coi dữ liệu pilot/draft cũ là Test độc lập. Ghi chú này mô tả trạng thái tích hợp, không thay thế phần xác nhận nguồn/giấy phép của TV2.

## Manifest và điều kiện lọc

Ảnh crop `car_`, chiều cao ≥25 px, tỷ lệ w/h từ 2,3 đến 6, nhãn ký tự ASCII tương thích OCR. Dev lấy từ train, Test từ val; loại trùng hash trong từng tập và loại Test trùng hash hoặc GT với Dev. Chưa loại hết ảnh gần trùng; hai ảnh Test cùng GT. Không tạo ảnh nhân tạo để chia tầng E1 chính thức.

`D = max(mu_i) - min(mu_i)`, với mu_i là cường độ trung bình vùng i trong lưới 3×3 của ảnh xám. Ngưỡng tertile từ Dev: 66,003795 và 90,802648. D là chỉ số đại diện cho biến thiên sáng, không phải phép đo trường chiếu sáng; chịu ảnh hưởng chữ, nền và viền.

| Tầng | Dev | Test |
|---|---:|---:|
| nhẹ | 72 | 7 |
| trung bình | 71 | 13 |
| nặng | 71 | 12 |
| Tổng | 214 | 32 |

## Đường dẫn chuẩn

- `data/metadata.csv`: filename, split, illumination_level, ground_truth, source, original_path, brightness_gap, width, height, sha256, image_path.
- `data/illumination_thresholds.txt`: ngưỡng phân tầng từ Dev.
- `data/images/{dev,test}/{nhe,trung_binh,nang}/`: ảnh cục bộ, không commit.
- `experiments/prepare_dataset.py`: chuẩn bị dữ liệu từ archive. Xem `data/README.md`.

Migration đã được kiểm tra 246 dòng, SHA-256 từng ảnh, giữ nguyên ngưỡng và metadata ngoài cột image_path; commit `a1159cb`. Việc tái tạo từ archive bằng script sau refactor chưa được xác nhận trên máy Windows hiện tại, cần kiểm tra ở thư mục tạm trước khi công bố khả năng tái lập đầy đủ.

## Phạm vi và hạn chế

Dev dùng khảo sát tham số E2, kiểm chứng bổ sung E1; Test dùng E1/E3 và ảnh nguồn của stress E4. Chỉ có GT chuỗi, không có GT mask. Chưa xác minh giấy phép phân phối và điều kiện chụp; không commit ảnh. TV2 cần xác nhận nguồn/nhãn, kiểm tra ảnh gần trùng, bổ sung hạn chế vào báo cáo. Không khẳng định ảnh một dòng đại diện mọi biển số Việt Nam.
