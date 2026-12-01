# Hướng dẫn tích hợp TV5 — E3/E4

## Phạm vi

Bản sửa giữ thuật toán P của TV4, tái sử dụng `experiments/e1_core.py`, `src/baseline.py` và `src/metrics.py` đã chuẩn hóa. Không sửa các file đó. Hai notebook TV5 cũ cần được sao lưu, chỉ loại bỏ khi bản mới chạy thành công. Không thay thế báo cáo TV5 bằng số liệu kiểm thử.

## Điều kiện

- 214 Dev và 32 Test theo `data/metadata.csv`, ảnh có SHA256 khớp.
- `results/e1/details.csv` tương ứng cùng môi trường OCR. Baseline E3 và E4 tại điều kiện không thêm stress phải khớp từng ảnh với E1.
- TV4 xác nhận `results/e2/best_params.json` và `e2_scores.csv` từ 214 Dev. Script kiểm tra đủ 9 cấu hình (3 tham số × 3 giá trị); kiểm tra này không chứng minh nguồn gốc kết quả. Nếu chưa xác nhận được, sao lưu E2, chạy lại E2 trên Dev và thông báo TV4.
- TV1/TV5 thống nhất dải stress và tiêu chí điểm gãy trước khi chạy. Ngưỡng đề xuất là macro CER > 0.50 cho cả ba phương pháp, không phải ngưỡng do giảng viên quy định. Không thay đổi ngưỡng sau khi xem kết quả. Nếu chọn tiêu chí khác, cập nhật `CER_LIMIT` và mô tả trong `breakpoints()`/notebook trước lần chạy chính thức.

## Chạy kiểm thử nhanh

Tại root repository, kích hoạt môi trường Python và Tesseract của E1, chạy:

```powershell
python -m py_compile experiments/e3_e4_core.py experiments/run_e3_e4.py
python experiments/run_e3_e4.py --smoke
```

Smoke chạy 3 ảnh (mỗi tầng 1 ảnh), E3 15 kết quả, E4 54 kết quả ở hai đầu mỗi trục; không ghi kết quả vào thư mục chính thức. Kiểm tra đủ cấu hình E2:

```powershell
python -c "from experiments.e3_e4_core import load_dataset,load_params,validate_e2; d,t=load_dataset(); validate_e2(d); print(load_params())"
```

## Thực nghiệm chính thức

Sao lưu `results/e3`, `results/e4` ra ngoài repo trước khi chạy. Dùng một trong hai cách:

- Notebook `experiments/e3_e4.ipynb`, đổi `CONFIRMED = True` sau khi thống nhất giao thức và Run All.
- CLI: `python experiments/run_e3_e4.py --confirm-protocol --only e3` rồi `python experiments/run_e3_e4.py --confirm-protocol --only e4`.

E3: 160 lượt; E4: 1.632 lượt (32 ảnh × 17 mức × 3 phương pháp). E4 giữ P bỏ Homomorphic để đối chiếu vai trò lọc đồng hình, như notebook cũ. P_otsu lấy CLAHE output của P_full rồi dùng ngưỡng toàn cục Otsu; không giả định `use_adaptive` tồn tại. 

## Thiết kế E4 (đề xuất trước lần chạy mới)

- Chói cục bộ: G = 0,1,2,4,8,16. Mặt nạ Gaussian vị trí phải-giữa ảnh, nhân với 1+G*M và clip [0,255]. Theo dõi tỷ lệ pixel xám bão hòa 255; không phải GT segmentation.
- Bóng tối: d = 1,0.5,0.15,0.06,0.04,0.02. Giữ độ rộng biên 40px, nhân với 1-(1-d)*M, M biến đổi từ trái tối sang phải sáng.
- Biên bóng: w = 40,10,5,2,1px, giữ d=0.2. Đây là trục độ sắc nét của biên bóng, không phải trục tăng độ sâu bóng.
- Giữ nguyên nội dung, kích thước, ảnh đầu vào stress cho mọi phương pháp. Đây là mô hình chẩn đoán, không mô phỏng camera vật lý đầy đủ. Độ rộng biên tuyệt đối có ý nghĩa khác nhau với ảnh kích thước khác nhau; ghi nhận giới hạn.
- Điểm gãy là lần đầu tiên macro CER vượt ngưỡng ở các mức lấy mẫu, không suy diễn thất bại liên tục. Nếu mức đầu đã vượt ngưỡng, báo `fails_at_first_level`. Nếu không vượt, `not_observed`.
- Dải G được lấy thưa hơn notebook cũ (0–16 từng đơn vị); thêm d=1 làm mốc. Dự đoán định tính ban đầu về bão hòa và biên bóng sắc cần giữ nguyên để đối chiếu, không sửa hậu nghiệm.

## Kết quả

`results/e3`: details.csv, summary.csv, ablation.png, comparison_example.png, run_info.json.
`results/e4`: details.csv, summary.csv, summary_by_level.csv, stress_curves.png, stress_example.png, breakpoint.json, run_info.json.

Tổng hợp theo ảnh, không lấy trung bình không trọng số của ba tầng. CER theo Levenshtein, CA theo vị trí, PA exact match. Không tính IoU vì không có mask GT. Trước khi công bố, đọc kết quả thật, đối chiếu dự đoán, cập nhật báo cáo/slide, xác minh quyền phân phối ảnh. Không đưa ảnh minh họa hoặc notebook chứa output ảnh lên GitHub nếu chưa xác minh giấy phép.

## Ghi nhận hỗ trợ AI

AI đã hỗ trợ review hai notebook TV5, chuẩn hóa tích hợp, đề xuất mô hình stress và viết code thay đổi. Sinh viên cần review, hiểu từng hàm, thống nhất giao thức với nhóm, chạy trên máy cá nhân và ghi nhận kết quả thực tế cùng commit. Không gán tác giả mới cho phần nghiên cứu TV5 hoặc thay kết quả cũ khi chưa có dữ liệu mới.

## Kiểm thử của bản vá

Kiểm tra cú pháp Python và notebook 13 cell; chạy E3 160 lượt và đối chiếu Baseline từng ảnh với E1 chạy lại độc lập; chạy E4 153 lượt (3 ảnh, 17 mức, 3 phương pháp), xuất bảng/biểu đồ. Môi trường kiểm thử Linux Tesseract 5.5.0, source `proposed.py` snapshot cũ, tham số tương thích dùng để smoke-test, không phải best_params mới nhất của nhóm. Chưa chạy notebook Run All hoặc toàn bộ E4 trên branch Windows hiện tại; không có số liệu chính thức trong gói này.
