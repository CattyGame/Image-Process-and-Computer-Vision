# Tuyên Bố Thách Thức (Challenge Statement)

**Đề tài:** Đọc biển số xe trong tình trạng ánh sáng không đều  
**Môn học:** Xử lý ảnh và Thị giác máy tính (121036) &mdash; UTH  
**Nhóm:** 5 thành viên | **Người phụ trách:** Leader (Thành viên 1)

---

## A. Bối cảnh và Thách thức

* **Tác vụ:** Phân đoạn và nhận dạng ký tự trên biển số xe (từ vùng ảnh biển số đã xác định) phục vụ bài toán giám sát giao thông và quản lý bãi giữ xe tự động.
* **Dữ liệu:** Ảnh biển số xe thực tế (tự chụp tại hiện trường hoặc trích từ bộ dữ liệu công khai có ghi rõ nguồn), được tách riêng thành 2 tập: **Tập phát triển (Dev)** và **Tập đánh giá (Test)**. Tập Test được phân tầng thành 3 mức cường độ: *Nhẹ, Trung bình, Nặng* dựa trên độ chênh lệch/độ lệch chuẩn độ sáng.
* **Thách thức $C$:** **Ánh sáng không đều** (bóng đổ một phần lên biển số, chói sáng cục bộ do đèn pha/nắng gắt, ngược sáng).
* **Kiểu hạn chế $F$:** Các phương pháp ngưỡng toàn cục (như Otsu) hoặc lọc cạnh thông thường bị sụp đổ khi độ sáng biến thiên mạnh trên cùng một biển số: vùng tối bị mất nét ký tự (hòa vào nền), còn vùng chói bị lóa trắng làm đứt gãy hoặc dính liền các ký tự.
* **Giả định thu hẹp:** Cố định chiều khó về góc nhìn và tỷ lệ bằng cách giả định camera đặt tương đối chính diện với khoảng cách ổn định (hoặc vùng biển số đã được crop/chuẩn hóa kích thước sơ bộ trước khi đưa vào bước xử lý ánh sáng).

---

## B. Lý thuyết của giải pháp

* **Kỹ thuật đề xuất $P$:** Kết hợp **Lọc đồng hình (Homomorphic Filtering)** trong miền tần số với **Cân bằng lược đồ xám thích nghi giới hạn tương phản (CLAHE)** và **Phân ngưỡng thích nghi cục bộ (Adaptive Thresholding)**.
* **Cơ chế hoạt động (Nối về nền tảng môn học &mdash; Chương 2 &amp; Chương 4):**
  * Theo mô hình tạo ảnh chiếu sáng &ndash; phản xạ:
    $$I(x,y) = L(x,y) \cdot R(x,y)$$
    trong đó thành phần chiếu sáng $L(x,y)$ biến thiên chậm (tần số thấp), còn thành phần phản xạ $R(x,y)$ chứa chi tiết ký tự biển số biến thiên nhanh (tần số cao).
  * **Bước 1 &ndash; Homomorphic Filtering (Chương 2):** Lấy $\ln I(x,y) = \ln L(x,y) + \ln R(x,y)$ để tách phép nhân thành phép cộng, sau đó áp dụng biến đổi Fourier và bộ lọc thông cao nhằm nén dải động của $L(x,y)$ (giảm chênh lệch sáng tối) và khuếch đại $R(x,y)$ (làm rõ cạnh ký tự).
  * **Bước 2 &ndash; CLAHE (Chương 2):** Cân bằng độ tương phản cục bộ trên từng ô nhỏ (tile) kèm giới hạn khuếch đại nhiễu, giúp ký tự ở vùng bóng tối nổi bật lên mà không làm cháy sáng vùng đã đủ sáng.
  * **Bước 3 &ndash; Adaptive Thresholding (Chương 4):** Tính ngưỡng nhị phân riêng cho từng vùng lân cận thay vì một ngưỡng toàn cục duy nhất, giải quyết triệt để phần chênh sáng còn sót lại trước khi tách ký tự.
* **Vị trí trên thang tính mới (Mục 5.1):** Đạt **Mức 2 &ndash; Kết hợp &amp; thích nghi** (ghép lọc miền tần số + toán tử điểm cục bộ + phân đoạn thích nghi để bù khuyết điểm cho nhau). Khi bổ sung lập luận định lượng ngưỡng gãy bên dưới và kiểm chứng ở E4 sẽ đạt **Mức 3**.
* **Dự đoán điểm thất bại (Viết trước khi chạy thí nghiệm):** Phương pháp $P$ sẽ bắt đầu hoạt động kém / ngừng hoạt động khi:
  1. Vùng chói sáng bị **bão hòa pixel** (giá trị chạm ngưỡng $255$ trên diện rộng): thông tin phản xạ $R(x,y)$ đã bị mất hoàn toàn nên lọc tần số hay CLAHE đều không thể khôi phục ký tự.
  2. Bóng đổ quá gắt tạo ra **biên bóng sắc nét** (tần số cao): bộ lọc thông cao của Homomorphic có thể nhầm biên bóng là cạnh ký tự, gây nhiễu ở bước phân ngưỡng.

---

## C. Tiêu chí kiểm chứng

* **Thước đo định lượng:** Độ chính xác nhận dạng ký tự (Character Accuracy / Character Error Rate &ndash; CER) và IoU vùng ký tự phân đoạn được.
* **Baseline:** Pipeline chuẩn thông thường: Chuyển ảnh xám $\rightarrow$ Lọc Gaussian nhẹ $\rightarrow$ Phân ngưỡng toàn cục (Otsu) $\rightarrow$ Tách và đọc ký tự.
