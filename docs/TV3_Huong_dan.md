# TV3 – Baseline và E1

Giải nén các file vào thư mục gốc branch Project-bien-so-xe. Chỉ thay src/baseline.py; thêm các file experiments, docs, results. Không sửa metrics.py, proposed.py, metadata.xlsx, README của leader hoặc E2–E4.

## Chạy

Cài `pip install -r requirements.txt` và `pip install openpyxl`. Cài Tesseract OCR (có ngôn ngữ eng), thêm vào PATH, kiểm tra `tesseract --version` và `tesseract --list-langs`.

Từ thư mục gốc:

```bash
python experiments/run_e1.py --pilot
python experiments/check_lighting.py
python experiments/run_e1.py
```

Lệnh cuối trả mã 1 nếu dữ liệu chưa đủ điều kiện. Xem results/e1_test/issues.csv. Không sửa split để tạo kết quả đẹp.

- Pilot đọc raw_images, gồm cả ảnh được đánh dấu Test; chỉ dùng để kiểm tra kỹ thuật, không dùng để chọn tham số hoặc báo cáo kết quả chính thức. Nếu nhóm đã dùng các ảnh này để chọn tham số, cần tập Test mới độc lập.
- Kiểm tra bổ sung ánh sáng chỉ dùng Dev/train/validation có nhãn, không thay E1 chính thức.
- E1 đọc data/test/nhe, trung_binh, nang và metadata có split=test. TV2 phải bổ sung ảnh, nhãn, nguồn cụ thể, xác nhận phân tầng và crop. Các ảnh cùng xe/cùng nguồn gần trùng không nên nằm cả Dev lẫn Test.
- e1_samples.csv: mỗi dòng là một vùng biển số, x1,y1,x2,y2 là tọa độ tương đối 0..1, lines là số dòng chữ, plate là thứ tự nhãn phân cách bằng dấu chấm phẩy trong metadata. Các crop hiện tại là đề xuất thủ công, chưa được TV2 xác nhận. Thêm dòng khi có ảnh mới, xác định crop trước OCR.
- Dùng chung crop, read_plate và hàm accuracy cho so sánh với P nếu nhóm/giảng viên chấp nhận OCR là tiện ích đánh giá, không phải kỹ thuật xử lý C. Nếu không, nhóm cần bộ nhận dạng chung khác.
- Kết quả lưu CSV và ảnh 4 bước. Accuracy là trung bình theo từng vùng có nhãn; không phải CER. Không có nhãn thì bỏ trống, không coi là 0. Không tính IoU khi thiếu mask; TV5 chịu trách nhiệm metric bổ sung.

## Kiểm tra trước commit

Đọc baseline_steps, read_plate, run trong run_e1.py. Tự giải thích Gaussian giảm nhiễu, Otsu dùng một ngưỡng toàn ảnh, lý do giữ nguyên OCR. Kiểm tra crop và nhãn với TV2, chạy lại trên máy, thống nhất cấu hình trước khi dùng Test. Không tuyên bố E1 hoàn thành nếu thiếu dữ liệu. Xem bản nháp báo cáo và cập nhật số liệu thực tế sau khi chạy lại.

## Bàn giao đợt 1

Gói này không kèm results/e1_test vì chưa có kết quả chính thức. Notebook sẽ hiển thị thông báo nếu chưa có file Test. Sau khi TV2 cập nhật, xác nhận metadata, crop (bổ sung e1_samples.csv), ảnh trong data/test theo ba tầng, nhãn và nguồn. Nếu các ảnh Test cũ đã được dùng để phát triển hoặc chọn tham số, cần tập Test mới độc lập. Chốt OCR/metrics cùng nhóm, chạy E1, kiểm tra issues.csv, cập nhật báo cáo và notebook, rồi commit kết quả thật. Không đưa kết quả Pilot thành Test.

## Chạy ngay với bộ dữ liệu bổ sung

`python experiments/run_e1.py --draft`

Đọc `data/metadata_e1_draft.csv`, `experiments/e1_samples_draft.csv` và ảnh gốc `data/raw_images/`. Kết quả nằm ở `results/e1_draft/`. Không ghi đè metadata.xlsx, không cần di chuyển ảnh. Cần Tesseract, các thư viện requirements và openpyxl khi chạy chế độ chính thức. Chế độ mặc định và --pilot vẫn giữ nguyên. Bộ draft không thay thế Test độc lập.

## Kiểm tra trước E1 chính thức
Chạy `python experiments/check_test_data.py`. Nếu mã thoát khác 0, đọc `results/data_check/issues.csv` trước khi chạy Test. Kiểm tra tự động gồm đường dẫn ảnh, nhãn trống, nguồn chưa ghi, crop, ảnh trùng byte với Dev/Pilot hoặc trong Test, và số mẫu đủ kiểm tra mỗi tầng. Kiểm tra này không xác nhận được quyền sử dụng ảnh, nhãn sai, ảnh gần trùng hay tính đúng đắn của phân tầng; nhóm phải review thủ công.

Chạy lại draft: `python experiments/run_e1.py --draft`, sau đó `python experiments/check_cer.py`. Mở Notebook và Run All. Notebook đã được chạy thành công trong môi trường Linux của AI; chưa kiểm tra Windows.

## Dataset Kaggle mới
Giữ archive.zip ở máy cá nhân. Từ thư mục gốc repo chạy:

```bash
python experiments/prepare_kaggle.py /duong/dan/archive.zip
python experiments/run_e1.py --kaggle
```

Kết quả tại results/e1_kaggle. Không đưa ảnh nguồn hoặc ảnh trung gian lên repo công khai cho tới khi xác nhận giấy phép. Metadata mới không ghi đè metadata TV2. Cả nhóm cần sử dụng cùng tập Test cho các phương pháp so sánh.
