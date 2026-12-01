# AI Usage Log – Thành viên 3

## 1. Thông tin chung

- Công cụ sử dụng: ChatGPT.
- Thời gian: 01/12/2026.
- Mục đích: Tham khảo thuật toán, phương pháp thực nghiệm và phân tích kết quả nhận dạng biển số xe trong điều kiện ánh sáng không đều.

## 2. Nội dung trao đổi với AI (tóm tắt chủ đề, không phải trích nguyên văn prompt)

### 2.1. Phương pháp Baseline

**Câu hỏi nghiên cứu:**

Với bài toán nhận dạng biển số xe trong điều kiện ánh sáng không đều, sử dụng Grayscale, Gaussian Blur và Otsu Thresholding làm Baseline có phù hợp không? Ưu điểm và hạn chế của phương pháp này là gì?

**Kết quả tham khảo:**

- Grayscale giúp đơn giản hóa quá trình xử lý ảnh.
- Gaussian Blur giúp giảm nhiễu trước khi phân ngưỡng.
- Otsu sử dụng một ngưỡng chung cho toàn ảnh nên có thể gặp hạn chế khi ánh sáng phân bố không đồng đều.

**Phương án áp dụng:** Giữ nguyên Gaussian Blur với kernel 5×5 và Otsu theo phương pháp Baseline của nhóm.

### 2.2. Thiết kế thực nghiệm E1

**Câu hỏi nghiên cứu:**

Nên tổ chức thực nghiệm như thế nào để đánh giá ảnh hưởng của ánh sáng không đều đến khả năng nhận dạng biển số của phương pháp Baseline?

**Kết quả tham khảo:**

- Phân chia dữ liệu thành ba tầng ánh sáng: nhẹ, trung bình và nặng.
- Sử dụng cùng phương pháp xử lý ảnh và nhận dạng cho cả ba tầng.
- Hạn chế sự khác biệt về góc chụp, kích thước và độ phân giải.
- Tách riêng tập phát triển và tập đánh giá.

### 2.3. Phân tầng dữ liệu

**Câu hỏi nghiên cứu:**

Có thể sử dụng những đặc trưng nào của ảnh xám để đánh giá mức độ không đồng đều của ánh sáng trên vùng biển số?

**Kết quả tham khảo:**

Có thể chia ảnh thành nhiều vùng nhỏ, tính cường độ sáng trung bình của từng vùng và sử dụng độ chênh lệch giữa vùng sáng nhất và tối nhất để phân tầng.

**Phương án áp dụng:** Chia ảnh biển số thành lưới 3×3 và xác định ngưỡng phân tầng dựa trên tập phát triển.

### 2.4. Thước đo đánh giá

**Câu hỏi nghiên cứu:**

Character Accuracy và Plate Accuracy có phù hợp để đánh giá kết quả nhận dạng biển số không? Nếu OCR nhận dạng thừa hoặc thiếu một ký tự thì nên phân tích kết quả như thế nào?

**Kết quả tham khảo:**

- Character Accuracy đánh giá mức độ chính xác của các ký tự.
- Plate Accuracy đánh giá khả năng nhận dạng chính xác toàn bộ biển số.
- CER có thể được sử dụng làm chỉ số bổ sung khi cần phân tích lỗi thêm, xóa hoặc thay thế ký tự.

**Phương án áp dụng:** Giữ nguyên các thước đo chính của nhóm và sử dụng CER để hỗ trợ phân tích những trường hợp cần thiết.

### 2.5. Phân tích trường hợp thất bại

**Câu hỏi nghiên cứu:**

Tại sao thuật toán Otsu có thể làm mất nét ký tự khi biển số xuất hiện bóng đổ hoặc phản sáng? Có thể kiểm tra nguyên nhân thông qua ảnh trung gian như thế nào?

**Kết quả tham khảo:**

Do Otsu sử dụng một ngưỡng toàn cục, sự chênh lệch ánh sáng lớn có thể khiến một phần ký tự bị phân loại nhầm thành nền.

**Phương án áp dụng:** Quan sát ảnh gốc, ảnh xám, ảnh sau Gaussian Blur và ảnh nhị phân để xác định những hiện tượng mất nét hoặc dính ký tự.

### 2.6. Phân tích kết quả thực nghiệm

**Câu hỏi nghiên cứu:**

Khi độ chính xác nhận dạng giảm theo mức độ ánh sáng không đều, cần kiểm tra thêm những yếu tố nào trước khi đưa ra kết luận?

**Kết quả tham khảo:**

Cần xem xét số lượng mẫu, chất lượng ảnh, góc chụp, độ phân giải và khả năng nhận dạng của OCR. Không nên kết luận mọi lỗi nhận dạng đều xuất phát từ ánh sáng.

## 3. Phạm vi hỗ trợ của AI

AI hỗ trợ tham khảo phương pháp, rà soát dữ liệu, triển khai và kiểm tra source code Baseline, thiết kế thực nghiệm E1, chuẩn bị dữ liệu Kaggle và phân tích kết quả.

Các phương pháp xử lý ảnh và thước đo chính được giữ theo định hướng của nhóm.

## 4. Kiểm chứng kết quả

Thực nghiệm được thực hiện trên tập dữ liệu gồm 214 ảnh phát triển và 32 ảnh đánh giá.

| Tầng ánh sáng | Số ảnh Test | Character Accuracy | Plate Accuracy |
|---|---:|---:|---:|
| Nhẹ | 7 | 56,55% | 14,29% |
| Trung bình | 13 | 47,33% | 7,69% |
| Nặng | 12 | 20,72% | 8,33% |

Kết quả cho thấy Character Accuracy giảm khi mức độ ánh sáng không đều tăng lên. Điều này phù hợp với hạn chế của Otsu khi sử dụng một ngưỡng chung cho toàn bộ ảnh.

Plate Accuracy không giảm liên tục giữa các tầng. Kết quả có thể chịu ảnh hưởng của số lượng mẫu, chất lượng ảnh và khả năng nhận dạng của OCR.

## 5. Kiểm tra và xác nhận của sinh viên

- Môi trường thực nghiệm: Windows, Python, OpenCV và Tesseract OCR.
- Đã kiểm tra sự khác biệt giữa source code Baseline ban đầu và phiên bản bổ sung.
- Giữ nguyên Gaussian Blur 5×5, Otsu và các thước đo của nhóm.
- Đã chạy chương trình chuẩn bị dataset.
- Đã chạy thực nghiệm E1 trên máy cá nhân.
- Toàn bộ 32 ảnh Test được xử lý và có Ground Truth.
- Sử dụng số liệu thực tế trên máy cá nhân thay cho số liệu chạy trước đó trong môi trường AI.
- Kiểm tra issues.csv: không phát hiện lỗi được ghi nhận trong quá trình thực nghiệm.
- Đối chiếu Ground Truth, kết quả OCR, ngưỡng Otsu và Character Accuracy của ba ảnh car_8, car_570 và car_84 thông qua details.csv.
- Xác nhận cả ba trường hợp đều thuộc tầng ánh sáng nặng và không nhận dạng chính xác toàn bộ biển số.

### Hạn chế

- Số lượng ảnh giữa các tầng chưa đồng đều.
- Chưa loại trừ hoàn toàn các yếu tố gây nhiễu như góc chụp và chất lượng ảnh.
- Cần xác nhận giấy phép sử dụng dataset.

## 6. Bổ sung nhật ký chuẩn hóa và tích hợp (01–02/12/2026)

Các mục dưới đây tóm tắt yêu cầu đã trao đổi, không giả lập prompt nguyên văn hoặc commit chưa thực hiện. TV3 tích hợp thay TV5 vì thay đổi dataset sát hạn nộp; giữ ghi nhận đóng góp gốc của TV4/TV5.

| Yêu cầu / chủ đề trao đổi | AI hỗ trợ | Thay đổi hoặc quyết định của sinh viên | Bằng chứng kiểm tra thực tế |
|---|---|---|---|
| Chuẩn hóa dataset và tên file | Đề xuất layout, script kiểm tra metadata/hash và thao tác Git | Chuyển sang data/images, metadata.csv, illumination_thresholds.txt; lưu backup ngoài repo | 246 ảnh, SHA-256 khớp; commit a1159cb |
| Viết lại E1 | Tạo CLI/notebook/core, CER, đối chứng và kiểm chứng bóng | Dùng bộ Test cố định, giữ Baseline/OCR | CLI Windows chạy; CER 19,64/38,46/58,33% |
| Hợp nhất Metrics | Gợi ý giữ API cũ và chuyển Levenshtein/CER | Hợp nhất src/metrics.py, đổi import, xóa module E1 riêng | 2 unit test PASS; Baseline E3 khớp E1 từng ảnh |
| Chuyển nguồn dữ liệu E2 | Đề xuất sửa load_dev, không đổi P | Dùng metadata, lọc Dev | 214 ảnh (72/71/71); smoke P một ảnh PASS; E2 scores phủ 9 cấu hình |
| Sửa E3/E4 thay TV5 | Tạo gói TV5_E3_E4_Standardized, dùng chung OCR/metrics và 3 trục ánh sáng | Chạy thực tế trên Windows, giữ source P; sao lưu kết quả cũ | 160 lượt E3, 1632 lượt E4; E3 Baseline khớp E1; E4 tại mức không stress cũng khớp E1 |
| Debug P kém Baseline | Đề xuất OCR từng bước trên 6 Dev, khảo sát normalization/block/C trên 12 Dev | Chạy script, không áp dụng normalization; giữ nguyên P và báo cáo kết quả âm | P Full OCR rỗng 25/32 Test; thử 108 lượt Dev: Baseline 29,91%, P gốc 87,50%, tốt nhất 84,38% |
| Dọn repository | Hướng dẫn backup, kiểm tra Git, xử lý lỗi Move-Item và terminal | Sao lưu repo lồng nhau và ảnh debug | git fsck backup PASS; thư mục nguồn không còn |
| Cập nhật tài liệu | AI soạn bản Markdown dựa trên tài liệu gốc và log chạy | Cần đọc, đối chiếu CSV, kiểm tra hình và chốt với nhóm trước commit | Bản tài liệu cập nhật; kiểm tra cuối chưa xác nhận |

### Trạng thái kiểm chứng và giới hạn

- Số liệu chính thức là log Windows của sinh viên, không phải số tham chiếu Linux. E3/E4 dùng Tesseract cùng E1; P Full CER 87,50% so với Baseline 41,80%. Không sửa Test hay chọn tham số theo Test.
- Khảo sát debug được thực hiện sau khi xem Test nhưng chỉ trên Dev; không coi đó là đánh giá độc lập, không thay cấu hình P đã chốt. Cần kiểm chứng trên holdout mới nếu phát triển tiếp.
- Chưa xác nhận notebook Run All trên Windows, khả năng tái tạo manifest từ archive sau refactor, quyền phân phối ảnh và trạng thái commit/push cuối. E2 coverage PASS không tự chứng minh provenance của best_params.json; đối chiếu TV4 và CSV.
- Các mục cũ mô tả các giai đoạn trước refactor, ví dụ issues.csv và các mode pilot/draft; không phải hướng dẫn chạy hiện tại.
